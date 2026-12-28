"""Indian Sign Language practice hub."""
from pathlib import Path
import string

import streamlit as st

from utils.browser_tts import get_letter_pronunciation, is_gtts_available, speak_text_gtts_visible
from utils.sign_images import sign_image
from utils.ui import page_header

APP_PAGES = Path(__file__).resolve().parent

page_header(
    "Indian Sign Language practice",
    "Learn and test individual fingerspelling letters (A–Z) and digits (0–9) with lookup, speech, or live camera recognition.",
)

modes = [
    ("Text to sign", "Look up any letter or digit and hear it pronounced.", "text_to_sign.py", "keyboard"),
    ("Speech to sign", "Say one letter or type it to view the gesture.", "speech_to_sign.py", "mic"),
    ("Recognize letters", "Use your camera for one- or two-hand signs (A–Z).", "sign_alphabet.py", "sign_language"),
    ("Recognize numbers", "Show a hand sign for any digit from 0 to 9.", "sign_number.py", "pin"),
]

for col, (title, description, filename, icon) in zip(st.columns(4), modes):
    with col.container(border=True, height="stretch"):
        st.markdown(f":material/{icon}: **{title}**")
        st.caption(description)
        if st.button("Open", key=f"open_{filename}", icon=":material/arrow_forward:", width="stretch"):
            st.switch_page(str(APP_PAGES / filename))

st.subheader("Quick sign reference")
char_set = st.segmented_control(
    "Character set",
    ["Letters (A–Z)", "Numbers (0–9)"],
    default="Letters (A–Z)",
    label_visibility="collapsed",
    key="home_char_set",
)

if char_set == "Numbers (0–9)":
    options = list(string.digits)
    default_char = "5"
else:
    options = list(string.ascii_uppercase)
    default_char = "A"

selected_char = st.pills(
    "Choose a sign",
    options,
    default=default_char,
    label_visibility="collapsed",
    key=f"home_pick_{'num' if char_set == 'Numbers (0–9)' else 'alpha'}",
)
active_char = selected_char or default_char

preview_col, sample_col = st.columns([1, 1.8], gap="large")
with preview_col:
    with st.container(border=True):
        img_path = sign_image(active_char)
        if img_path:
            st.image(img_path, caption=f"ISL sign for {active_char}", width=240)
        kind = "Digit" if active_char.isdigit() else "Letter"
        with st.container(horizontal=True, vertical_alignment="center"):
            st.badge(kind, color="blue")
            if is_gtts_available() and st.button(
                "Pronounce",
                key="home_pronounce",
                icon=":material/volume_up:",
                width="content",
            ):
                lang = st.session_state.get("tts_language", "en")
                if not speak_text_gtts_visible(get_letter_pronunciation(active_char, lang), lang=lang):
                    st.caption("Audio unavailable. Check your internet connection and try again.")

with sample_col:
    st.caption("Common starting signs")
    for col, sample in zip(st.columns(4), ["A", "B", "5", "9"]):
        sample_path = sign_image(sample)
        if sample_path:
            col.image(sample_path, caption=sample, width="stretch")
    if st.button("Check your camera", icon=":material/videocam:", width="content"):
        st.switch_page(str(APP_PAGES / "camera_check.py"))
