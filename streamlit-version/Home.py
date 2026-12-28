"""ISL Studio multipage entrypoint using st.navigation."""
from pathlib import Path
import sys

import streamlit as st

ROOT = Path(__file__).resolve().parent
APP_PAGES = ROOT / "app_pages"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

st.set_page_config(
    page_title="ISL Studio",
    page_icon=":material/sign_language:",
    layout="wide",
)

# Shared session defaults
st.session_state.setdefault("selected_model", "standard")
st.session_state.setdefault("tts_language", "en")
st.session_state.setdefault("speech_tts_language", "en")

pages = {
    "": [
        st.Page(str(APP_PAGES / "home.py"), title="Home", icon=":material/home:", default=True),
    ],
    "Translate": [
        st.Page(
            str(APP_PAGES / "text_to_sign.py"),
            title="Text to sign",
            icon=":material/keyboard:",
            url_path="Text_to_Sign_Translation",
        ),
        st.Page(
            str(APP_PAGES / "speech_to_sign.py"),
            title="Speech to sign",
            icon=":material/mic:",
            url_path="Speech_to_Sign_Translation",
        ),
    ],
    "Recognize": [
        st.Page(
            str(APP_PAGES / "sign_alphabet.py"),
            title="Recognize letters",
            icon=":material/sign_language:",
            url_path="Sign_Alphabet_Recognition",
        ),
        st.Page(
            str(APP_PAGES / "sign_number.py"),
            title="Recognize numbers",
            icon=":material/pin:",
            url_path="Sign_Number_Recognition",
        ),
    ],
    "Tools": [
        st.Page(
            str(APP_PAGES / "camera_check.py"),
            title="Camera test",
            icon=":material/videocam:",
            url_path="Camera_Test",
        ),
        st.Page(
            str(APP_PAGES / "settings.py"),
            title="Settings",
            icon=":material/tune:",
            url_path="Settings",
        ),
        st.Page(
            str(APP_PAGES / "about.py"),
            title="About",
            icon=":material/info:",
            url_path="About",
        ),
    ],
}

page = st.navigation(pages, position="sidebar")

with st.sidebar:
    st.link_button(
        "Practice game",
        "https://isl-mastek.onrender.com/",
        icon=":material/sports_esports:",
        width="stretch",
    )
    st.link_button(
        "Project demo",
        "https://youtu.be/TAf5Z4fR3uI",
        icon=":material/play_circle:",
        width="stretch",
    )
    st.caption("Mastek DeepBlue · Season 11")

page.run()
