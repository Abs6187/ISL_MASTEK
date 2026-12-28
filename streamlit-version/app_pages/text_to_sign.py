"""Look up an ISL gesture from a single letter or digit."""
import streamlit as st

from utils.browser_tts import get_indian_languages, get_letter_pronunciation, is_gtts_available, speak_text_gtts_visible
from utils.sign_images import sign_image
from utils.ui import page_header

page_header(
    "Text to sign",
    "Look up an ISL gesture for any letter (A–Z) or digit (0–9) and hear its pronunciation.",
)

QUICK_PICKS = ["A", "B", "C", "H", "I", "5", "9"]


def clear_sign() -> None:
    st.session_state.sign_input = ""
    st.session_state.pop("sign_result", None)
    st.session_state.pop("text_quick_pick", None)


def apply_quick_pick() -> None:
    picked = st.session_state.get("text_quick_pick")
    if picked:
        st.session_state.sign_result = picked
        st.session_state.sign_input = picked


left_col, right_col = st.columns([1.1, 1], gap="large")

with left_col:
    with st.form("sign_lookup", border=False):
        raw_text = st.text_input(
            "Letter or digit",
            max_chars=1,
            placeholder="Enter A–Z or 0–9",
            key="sign_input",
        )
        with st.container(horizontal=True):
            submitted = st.form_submit_button(
                "Show sign",
                type="primary",
                icon=":material/search:",
                width="content",
            )

    if st.button("Clear", icon=":material/refresh:", on_click=clear_sign, width="content"):
        pass

    st.caption("Quick try")
    st.pills(
        "Quick try",
        QUICK_PICKS,
        key="text_quick_pick",
        on_change=apply_quick_pick,
        label_visibility="collapsed",
    )

    if is_gtts_available():
        languages = get_indian_languages()
        current_lang_code = st.session_state.get("tts_language", "en")
        lang_names = list(languages.keys())
        default_index = next(
            (i for i, name in enumerate(lang_names) if languages[name] == current_lang_code),
            0,
        )
        selected_lang_name = st.selectbox(
            "Pronunciation language",
            lang_names,
            index=default_index,
            key="lang_selector",
        )
        st.session_state.tts_language = languages[selected_lang_name]
    else:
        st.caption("Audio pronunciation requires gTTS, which is not installed.")

    if submitted:
        cleaned = raw_text.strip()
        if len(cleaned) == 1 and cleaned.isascii() and cleaned.isalnum():
            st.session_state.sign_result = cleaned.upper()
        else:
            st.warning("Enter one English letter (A–Z) or one digit (0–9).", icon=":material/warning:")

with right_col:
    with st.container(border=True):
        letter = st.session_state.get("sign_result")
        if letter:
            image = sign_image(letter)
            if image:
                kind = "Digit" if letter.isdigit() else "Letter"
                with st.container(horizontal=True, vertical_alignment="center"):
                    st.subheader(f"Sign for {letter}")
                    st.badge(kind, color="blue")
                st.image(image, caption=f"ISL sign for {letter}", width=300)
                if is_gtts_available() and st.button(
                    "Play pronunciation",
                    icon=":material/volume_up:",
                    key="text_play_audio",
                    width="content",
                ):
                    lang = st.session_state.get("tts_language", "en")
                    if not speak_text_gtts_visible(get_letter_pronunciation(letter, lang), lang=lang):
                        st.caption("Audio unavailable. Check your internet connection and try again.")
            else:
                st.error("The sign image for this character is missing.", icon=":material/error:")
        else:
            st.subheader("Sign preview")
            st.caption("Enter a single letter or digit on the left, or choose one from Quick try.")
