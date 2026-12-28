import streamlit as st
import os
import sys

# Add parent directory to path for utils
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

st.set_page_config(page_title="Text to Sign Language", page_icon="📝", layout="wide")

from utils.sign_images import sign_image

# Material UI Color Schema
from utils.ui import header
header("Text to sign", "Enter a letter (A–Z) or digit (0–9) to see its gesture.")


# Language selection for audio pronunciation

try:
    from utils.browser_tts import get_indian_languages, is_gtts_available
    if is_gtts_available():
        languages = get_indian_languages()
        selected_lang_name = st.selectbox(
            "Pronunciation language",
            list(languages.keys()),
            index=0,
            key="lang_selector"
        )
        st.session_state.tts_language = languages[selected_lang_name]
    else:
        st.info("gTTS not available - audio will use English")
except ImportError:
    st.info("Language module not available")



def clear_sign():
    st.session_state.sign_input = ""
    st.session_state.pop("sign_result", None)


text = st.text_input("Enter one letter or digit", key="sign_input", placeholder="Try A or 5").strip()
col1, col2 = st.columns(2)
generate = col1.button("Generate Sign", width="stretch")
col2.button("Clear All", on_click=clear_sign, width="stretch")

if text.upper() != st.session_state.get("sign_result"):
    st.session_state.pop("sign_result", None)
if generate:
    if len(text) == 1 and text.isascii() and text.isalnum():
        st.session_state.sign_result = text.upper()
    else:
        st.warning("Enter one letter (A–Z) or one digit (0–9).")

letter = st.session_state.get("sign_result")
if letter:
    image = sign_image(letter)
    if image:
        st.image(image, caption=f"ISL sign for {letter}", width=220)
        if st.button("Play pronunciation"):
            from utils.browser_tts import get_letter_pronunciation, speak_text_gtts_visible
            lang = st.session_state.get("tts_language", "en")
            if not speak_text_gtts_visible(get_letter_pronunciation(letter, lang), lang=lang):
                st.info("Audio unavailable. Check your connection and try again.")
    else:
        st.error("The sign image is missing.")
