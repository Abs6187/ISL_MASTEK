"""Real-time ISL number recognition using MediaPipe Tasks and WebRTC."""
import logging
import os
import time
import warnings

import av
import cv2
import mediapipe as mp
import numpy as np
import streamlit as st
from streamlit_webrtc import VideoProcessorBase, webrtc_streamer

import utils.event_loop_manager  # noqa: F401
from utils.browser_tts import speak_text_browser
from utils.recognition import advanced_classifier, classifier, create_tracker, extract_features
from utils.ui import page_header
from utils.webrtc_utils import MEDIA_STREAM_CONSTRAINTS, RTC_CONFIGURATION

warnings.filterwarnings("ignore", category=UserWarning)
try:
    from sklearn.exceptions import InconsistentVersionWarning
    warnings.filterwarnings("ignore", category=InconsistentVersionWarning)
except ImportError:
    pass

logger = logging.getLogger(__name__)

CONFIDENCE_THRESHOLD = 0.5
_selected_model = "standard"

st.session_state.setdefault("selected_model", "standard")
st.session_state.setdefault("last_spoken_number", None)

page_header(
    "Recognize numbers",
    "Show one hand to recognize an ISL digit from 0 to 9.",
)

# Load pre-trained model
num_model = None
try:
    num_model = classifier("mlp_model_num.p")
    logger.info("Loaded num_model: %s", type(num_model).__name__)
except Exception as exc:
    logger.error("Failed to load mlp_model_num.p: %s", exc)
    st.error(f"Failed to load number model: {exc}", icon=":material/error:")

# Optional advanced H5 model
model_h5 = None
model_h5_available = False
h5_input_features = None
h5_num_classes = None
h5_labels_dict = None
try:
    h5_model_path = os.path.join(os.path.dirname(__file__), "..", "assets", "models", "sign_language_recognition.h5")
    if st.session_state.get("selected_model") == "advanced" and os.path.exists(h5_model_path):
        model_h5 = advanced_classifier()
        h5_input_shape = model_h5.input_shape
        h5_output_shape = model_h5.output_shape
        if len(h5_input_shape) == 2 and h5_input_shape[1] is not None:
            h5_input_features = h5_input_shape[1]
            h5_num_classes = h5_output_shape[1] if len(h5_output_shape) == 2 else None
            if h5_num_classes == 10:
                h5_labels_dict = {i: str(i) for i in range(10)}
            elif h5_num_classes == 36:
                h5_labels_dict = {26 + i: str(i) for i in range(10)}
            if h5_labels_dict and h5_input_features == 42:
                model_h5_available = True
except Exception as exc:
    logger.debug("H5 model not available: %s", exc)
    model_h5_available = False

labels_dict = {0: "1", 1: "2", 2: "3", 3: "4", 4: "5", 5: "6", 6: "7", 7: "8", 8: "9", 9: "0"}


class SignNumberProcessor(VideoProcessorBase):
    """WebRTC video processor for real-time ISL number recognition."""

    def __init__(self):
        self.hands = create_tracker()
        self.timestamp_ms = -1
        self.predicted_number = ""
        self.confidence = 0.0
        self.last_spoken = None
        self.last_speech_time = 0
        self.speech_cooldown = 1.5

    def __del__(self):
        try:
            if hasattr(self, "hands") and self.hands:
                self.hands.close()
        except Exception:
            pass

    def recv(self, frame: av.VideoFrame) -> av.VideoFrame:
        img = frame.to_ndarray(format="bgr24")
        img = cv2.flip(img, 1)

        height, width, _ = img.shape
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        predicted_character = ""
        confidence = 0.0

        try:
            self.timestamp_ms = max(self.timestamp_ms + 1, time.monotonic_ns() // 1_000_000)
            frame_rgb = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
            detection_results = self.hands.detect_for_video(frame_rgb, self.timestamp_ms)
        except Exception as exc:
            self.predicted_number = ""
            self.confidence = 0.0
            logger.warning("Hand detection error: %s", exc)
            return av.VideoFrame.from_ndarray(img, format="bgr24")

        hands = detection_results.hand_landmarks
        if hands:
            data_aux = extract_features(img, hands)
            x_ = [point.x for hand in hands for point in hand]
            y_ = [point.y for hand in hands for point in hand]

            if (
                _selected_model == "advanced"
                and model_h5_available
                and model_h5 is not None
                and h5_input_features == len(data_aux)
            ):
                try:
                    features = np.asarray(data_aux).reshape(1, -1)
                    h5_proba = model_h5.predict(features, verbose=0)
                    max_idx = int(np.argmax(h5_proba[0]))
                    confidence = float(h5_proba[0][max_idx])
                    if confidence >= CONFIDENCE_THRESHOLD and h5_labels_dict:
                        predicted_character = h5_labels_dict.get(max_idx, "")
                except Exception as exc:
                    logger.warning("H5 prediction failed, falling back to MLP: %s", exc)
                    predicted_character = ""
                    confidence = 0.0

            if not predicted_character and len(data_aux) == 42 and num_model is not None:
                try:
                    features_array = [np.asarray(data_aux)]
                    if hasattr(num_model, "predict_proba"):
                        proba = num_model.predict_proba(features_array)
                        max_idx = int(np.argmax(proba[0]))
                        confidence = float(proba[0][max_idx])
                        if confidence >= CONFIDENCE_THRESHOLD:
                            predicted_class = num_model.classes_[max_idx]
                            predicted_character = labels_dict.get(int(predicted_class), "")
                    else:
                        prediction = num_model.predict(features_array)
                        predicted_character = labels_dict.get(prediction[0], "")
                        confidence = 1.0
                except Exception as exc:
                    logger.warning("Number MLP prediction error: %s", exc)
                    predicted_character = ""

            if predicted_character:
                self.predicted_number = predicted_character
                self.confidence = confidence
                x1 = int(min(x_) * width) - 10
                y1 = int(min(y_) * height) - 10
                x2 = int(max(x_) * width) - 10
                y2 = int(max(y_) * height) - 10
                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 4)
                cv2.putText(
                    img,
                    f"{predicted_character} ({confidence:.0%})",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.3,
                    (0, 255, 0),
                    3,
                    cv2.LINE_AA,
                )
                current_time = time.time()
                if predicted_character != self.last_spoken and current_time - self.last_speech_time > self.speech_cooldown:
                    self.last_spoken = predicted_character
                    self.last_speech_time = current_time
            elif 0 < confidence < CONFIDENCE_THRESHOLD:
                x1 = int(min(x_) * width) - 10
                y1 = int(min(y_) * height) - 10
                cv2.putText(
                    img,
                    f"? ({confidence:.0%})",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.0,
                    (0, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

        if not predicted_character:
            self.predicted_number = ""
            self.confidence = 0.0

        return av.VideoFrame.from_ndarray(img, format="bgr24")


current_model = st.session_state.get("selected_model", "standard")
_selected_model = current_model

stream_col, panel_col = st.columns([1.65, 1], gap="large")

with stream_col:
    webrtc_ctx = webrtc_streamer(
        key="sign-number-recognition",
        video_processor_factory=SignNumberProcessor,
        rtc_configuration=RTC_CONFIGURATION,
        media_stream_constraints=MEDIA_STREAM_CONSTRAINTS,
        async_processing=True,
    )
    st.caption("Select Start and allow camera access. Works best in Chrome or Edge with clear lighting.")

with panel_col:
    with st.container(border=True):
        with st.container(horizontal=True):
            if webrtc_ctx.state.playing:
                st.badge("Camera active", icon=":material/videocam:", color="green")
            else:
                st.badge("Camera inactive", icon=":material/videocam_off:", color="gray")

            if current_model == "advanced" and model_h5_available:
                st.badge("Advanced H5", icon=":material/memory:", color="blue")
            elif current_model == "advanced" and not model_h5_available:
                st.badge("MLP fallback", icon=":material/warning:", color="orange")
            else:
                st.badge("Standard MLP", icon=":material/memory:", color="blue")

        speak_enabled = st.toggle("Spoken feedback", value=True, key="number_spoken_feedback")

        @st.fragment(run_every=0.4 if webrtc_ctx.state.playing else None)
        def show_prediction():
            processor = webrtc_ctx.video_processor
            value = processor.predicted_number if processor else ""
            conf = processor.confidence if processor else 0.0
            st.metric(
                "Detected number",
                value or "—",
                delta=f"{conf:.0%} confidence" if value else "Waiting for hand",
                delta_color="normal" if value else "off",
                border=True,
            )
            if speak_enabled and value and value != st.session_state.get("last_spoken_number"):
                speak_text_browser(value)
                st.session_state.last_spoken_number = value

        show_prediction()

        if st.button("Clear state", key="clear_number", icon=":material/refresh:", width="stretch"):
            st.session_state.pop("last_spoken_number", None)
            st.rerun()

with st.expander("Usage guide and troubleshooting", icon=":material/help:"):
    st.markdown(
        f"""
- Select **Start** and grant browser camera permission when prompted.
- Show one hand clearly in frame to recognize digits `0` through `9`.
- Hold each pose steady against a plain background with good front lighting.
- Predictions above **{CONFIDENCE_THRESHOLD:.0%}** confidence are displayed and optionally spoken aloud.
- If the camera shows a black screen, confirm you are on HTTPS or `localhost` and close other apps using the camera.
"""
    )
