"""Browser camera and WebRTC connectivity check."""
import time

import av
import cv2
import streamlit as st
from streamlit_webrtc import VideoProcessorBase, webrtc_streamer

import utils.event_loop_manager  # noqa: F401
from utils.ui import page_header
from utils.webrtc_utils import MEDIA_STREAM_CONSTRAINTS, RTC_CONFIGURATION

page_header(
    "Camera test",
    "Verify your browser camera and WebRTC connection before starting recognition.",
)


class SimpleProcessor(VideoProcessorBase):
    """Pass-through processor that overlays the current timestamp."""

    def recv(self, frame: av.VideoFrame) -> av.VideoFrame:
        img = frame.to_ndarray(format="bgr24")
        ts = time.strftime("%H:%M:%S")
        cv2.putText(img, f"Camera Test - {ts}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        return av.VideoFrame.from_ndarray(img, format="bgr24")


stream_col, status_col = st.columns([1.65, 1], gap="large")

with stream_col:
    webrtc_ctx = webrtc_streamer(
        key="camera-test",
        video_processor_factory=SimpleProcessor,
        rtc_configuration=RTC_CONFIGURATION,
        media_stream_constraints=MEDIA_STREAM_CONSTRAINTS,
        async_processing=True,
    )
    st.caption("Select Start and grant browser camera permission. Stop this test before switching to a recognition page.")

with status_col:
    with st.container(border=True):
        st.subheader("Connection status")
        with st.container(horizontal=True):
            if webrtc_ctx.state.playing:
                st.badge("Camera active", icon=":material/videocam:", color="green")
            else:
                st.badge("Camera inactive", icon=":material/videocam_off:", color="gray")
            if webrtc_ctx.video_processor:
                st.badge("Processor running", icon=":material/check_circle:", color="green")
            else:
                st.badge("Processor stopped", icon=":material/pause_circle:", color="gray")

        st.caption(
            f"ICE servers configured: {len(RTC_CONFIGURATION['iceServers'])}  \n"
            "Resolution: 640×480 ideal (max 1280×720)  \n"
            "Frame rate: 15 FPS ideal (max 30 FPS)  \n"
            "Audio stream: disabled"
        )

with st.expander("Troubleshooting and browser support", icon=":material/help:"):
    st.markdown(
        """
- **Camera won't start or shows a black screen:** allow camera access in your browser, ensure you are on HTTPS or `localhost`, and close other apps using the webcam.
- **Behind a firewall:** WebRTC may require a TURN relay on restrictive corporate or campus networks.
- **Browser console:** press `F12` and check the Console tab for permission or ICE errors.

| Browser | Support |
| --- | --- |
| Chrome / Edge | Fully supported |
| Firefox | May have occasional issues |
| Safari / mobile | May have occasional issues |
"""
    )

with st.expander("WebRTC configuration", icon=":material/settings_ethernet:"):
    st.write("Configured ICE servers:", len(RTC_CONFIGURATION["iceServers"]))
    st.json(MEDIA_STREAM_CONSTRAINTS)
