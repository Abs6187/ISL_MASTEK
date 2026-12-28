"""Real-time ISL alphabet recognition using MediaPipe Tasks and WebRTC."""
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
st.session_state.setdefault("last_spoken_char", None)

page_header(
    "Recognize letters",
    "Keep both hands in view for two-hand signs (A–Z). Hold each pose steady.",
)

# Load pre-trained models
model_42 = None
model_84 = None
try:
    model_42 = classifier("mlp_model_1.p")
    logger.info("Loaded model_42: %s", type(model_42).__name__)
except Exception as exc:
    logger.error("Failed to load mlp_model_1.p: %s", exc)
    st.error(f"Failed to load alphabet model 1: {exc}", icon=":material/error:")

try:
    model_84 = classifier("mlp_model_2.p")
    logger.info("Loaded model_84: %s", type(model_84).__name__)
except Exception as exc:
    logger.error("Failed to load mlp_model_2.p: %s", exc)
    st.error(f"Failed to load alphabet model 2: {exc}", icon=":material/error:")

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
            if h5_num_classes == 26:
                h5_labels_dict = {i: chr(65 + i) for i in range(26)}
            elif h5_num_classes == 36:
                h5_labels_dict = {i: chr(65 + i) for i in range(26)}
                h5_labels_dict.update({26 + i: str(i) for i in range(10)})
            if h5_labels_dict and h5_input_features in (42, 84):
                model_h5_available = True
except Exception as exc:
    logger.debug("H5 model not available: %s", exc)
    model_h5_available = False

labels_dict_42 = {0: "C", 1: "I", 2: "L", 3: "O", 4: "U", 5: "V"}
labels_dict_84 = {
    0: "A", 1: "B", 2: "D", 3: "E", 4: "F", 5: "G", 6: "H", 7: "J", 8: "K", 9: "M",
    10: "N", 11: "P", 12: "Q", 13: "R", 14: "S", 15: "T", 16: "W", 17: "X", 18: "Y", 19: "Z",
}


class SignAlphabetProcessor(VideoProcessorBase):
    """WebRTC video processor for real-time ISL alphabet recognition."""

    def __init__(self):
        self.hands = create_tracker()
        self.timestamp_ms = -1
        self.predicted_character = ""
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
            self.predicted_character = ""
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

            if not predicted_character:
                target_model = None
                target_labels = None
                if len(data_aux) == 42 and model_42 is not None:
                    target_model = model_42
                    target_labels = labels_dict_42
                elif len(data_aux) == 84 and model_84 is not None:
                    target_model = model_84
                    target_labels = labels_dict_84

                if target_model is not None and target_labels is not None:
                    try:
                        features_array = [np.asarray(data_aux)]
                        if hasattr(target_model, "predict_proba"):
                            proba = target_model.predict_proba(features_array)
                            max_idx = int(np.argmax(proba[0]))
                            confidence = float(proba[0][max_idx])
                            if confidence >= CONFIDENCE_THRESHOLD:
                                predicted_class = target_model.classes_[max_idx]
                                predicted_character = target_labels.get(int(predicted_class), "")
                        else:
                            prediction = target_model.predict(features_array)
                            predicted_character = target_labels.get(prediction[0], "")
                            confidence = 1.0
                    except Exception as exc:
                        logger.warning("MLP prediction error: %s", exc)
                        predicted_character = ""

            if predicted_character and predicted_character != "Unknown":
                self.predicted_character = predicted_character
                self.confidence = confidence
                x1, y1 = int(min(x_) * width) - 10, int(min(y_) * height) - 10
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
                x1, y1 = int(min(x_) * width) - 10, int(min(y_) * height) - 10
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
            self.predicted_character = ""
            self.confidence = 0.0

        return av.VideoFrame.from_ndarray(img, format="bgr24")


current_model = st.session_state.get("selected_model", "standard")
_selected_model = current_model

stream_col, panel_col = st.columns([1.65, 1], gap="large")

with stream_col:
    webrtc_ctx = webrtc_streamer(
        key="sign-alphabet-recognition",
        video_processor_factory=SignAlphabetProcessor,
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

        speak_enabled = st.toggle("Spoken feedback", value=True, key="alphabet_spoken_feedback")

        @st.fragment(run_every=0.4 if webrtc_ctx.state.playing else None)
        def show_prediction():
            processor = webrtc_ctx.video_processor
            value = processor.predicted_character if processor else ""
            conf = processor.confidence if processor else 0.0
            st.metric(
                "Detected letter",
                value or "—",
                delta=f"{conf:.0%} confidence" if value else "Waiting for hand",
                delta_color="normal" if value else "off",
                border=True,
            )
            if speak_enabled and value and value != st.session_state.get("last_spoken_char"):
                speak_text_browser(value)
                st.session_state.last_spoken_char = value

        show_prediction()

        if st.button("Clear state", key="clear_alphabet", icon=":material/refresh:", width="stretch"):
            st.session_state.pop("last_spoken_char", None)
            st.rerun()

with st.expander("Usage guide and troubleshooting", icon=":material/help:"):
    st.markdown(
        f"""
- Select **Start** and grant browser camera permission when prompted.
- Keep one hand in frame for single-hand signs (`C`, `I`, `L`, `O`, `U`, `V`) or both hands for two-hand signs.
- Hold each pose steady against a plain background with good front lighting.
- Predictions above **{CONFIDENCE_THRESHOLD:.0%}** confidence are displayed and optionally spoken aloud.
- If the camera shows a black screen, confirm you are on HTTPS or `localhost` and close other apps using the camera.
"""
    )
