"""Speech-to-sign lookup using browser Web Speech API with manual fallback."""
import re

import streamlit as st

from utils.browser_tts import (
    get_indian_languages,
    get_letter_pronunciation,
    is_gtts_available,
    speak_text_gtts_visible,
)
from utils.sign_images import sign_image
from utils.ui import page_header, theme_tokens

try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False

st.session_state.setdefault("detected_letter", None)
st.session_state.setdefault("speech_audio_key", 0)
st.session_state.setdefault("last_spoken_letter", None)
st.session_state.setdefault("speech_tts_language", "en")

page_header(
    "Speech to sign",
    "Speak a single English letter or type it directly to view the matching ISL gesture.",
)


def clear_speech_state() -> None:
    st.session_state.detected_letter = None
    st.session_state.last_spoken_letter = None
    st.session_state.speech_audio_key += 1
    st.session_state.speech_manual_input = ""


def set_letter(value: str) -> None:
    cleaned = value.strip().upper()
    if len(cleaned) == 1 and cleaned.isascii() and cleaned.isalpha():
        if st.session_state.detected_letter != cleaned:
            st.session_state.detected_letter = cleaned
            st.session_state.speech_audio_key += 1
            st.session_state.last_spoken_letter = None
    else:
        st.warning("Enter a single English letter (A–Z).", icon=":material/warning:")


def listen_for_alphabets() -> str:
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        audio = recognizer.listen(source, timeout=5)
        text = recognizer.recognize_google(audio)
        return re.sub(r"[^a-zA-Z]", "", text)


tokens = theme_tokens()
left_col, right_col = st.columns([1.15, 1], gap="large")

with left_col:
    if SPEECH_RECOGNITION_AVAILABLE:
        st.caption("Use your microphone locally or enter a letter manually below.")
        if st.button("Listen from microphone", type="primary", icon=":material/mic:", width="content"):
            try:
                raw_text = listen_for_alphabets().lower()
                match = re.search(r"letter([a-z])", raw_text)
                if match:
                    set_letter(match.group(1))
                elif len(raw_text) == 1 and raw_text.isalpha():
                    set_letter(raw_text)
                else:
                    st.warning("No single letter detected. Say 'letter A' clearly and try again.", icon=":material/warning:")
            except Exception as exc:
                st.error(f"Could not capture speech: {exc}", icon=":material/error:")
    else:
        speech_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    padding: 0;
    font-family: 'IBM Plex Sans', system-ui, -apple-system, sans-serif;
    background: transparent;
    color: {tokens['text']};
  }}
  .panel {{
    background: {tokens['bg']};
    border: 1px solid {tokens['border']};
    border-radius: 8px;
    padding: 16px;
  }}
  .status {{
    font-size: 13px;
    padding: 8px 12px;
    border-radius: 6px;
    background: {tokens['info_bg']};
    color: {tokens['info_text']};
    margin-bottom: 12px;
  }}
  .status.listening {{
    background: {tokens['success_bg']};
    color: {tokens['success_text']};
  }}
  .status.error {{
    background: {tokens['error_bg']};
    color: {tokens['error_text']};
  }}
  .actions {{
    display: flex;
    gap: 8px;
    align-items: center;
  }}
  button {{
    font-family: inherit;
    font-size: 14px;
    font-weight: 500;
    border-radius: 6px;
    padding: 8px 14px;
    cursor: pointer;
    border: 1px solid {tokens['border']};
    background: {tokens['surface']};
    color: {tokens['text']};
  }}
  button.primary {{
    background: {tokens['accent']};
    border-color: {tokens['accent']};
    color: {tokens['accent_text']};
  }}
  button.primary:hover:not(:disabled) {{
    background: {tokens['accent_hover']};
  }}
  button:disabled {{
    opacity: 0.5;
    cursor: not-allowed;
  }}
  .result {{
    margin-top: 12px;
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    font-size: 13px;
    color: {tokens['muted']};
    min-height: 28px;
  }}
  .letter {{
    font-size: 26px;
    font-weight: 700;
    color: {tokens['accent']};
    letter-spacing: 0.04em;
  }}
</style>
</head>
<body>
  <div class="panel">
    <div id="status" class="status">Ready to listen. Select Start and say "letter A".</div>
    <div class="actions">
      <button class="primary" id="start-btn" onclick="startListening()">Start listening</button>
      <button id="stop-btn" onclick="stopListening()" disabled>Stop</button>
    </div>
    <div class="result">
      <span id="transcript">Transcript will appear here.</span>
      <span id="detected" class="letter"></span>
    </div>
  </div>
  <script>
    let recognition = null;
    let isListening = false;
    const statusEl = document.getElementById('status');
    const startBtn = document.getElementById('start-btn');
    const stopBtn = document.getElementById('stop-btn');
    const transcriptEl = document.getElementById('transcript');
    const detectedEl = document.getElementById('detected');

    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {{
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognition = new SpeechRecognition();
      recognition.continuous = false;
      recognition.interimResults = false;
      recognition.lang = 'en-US';

      recognition.onstart = function () {{
        isListening = true;
        statusEl.className = 'status listening';
        statusEl.textContent = 'Listening... Say "letter A" or any single letter (A-Z).';
        startBtn.disabled = true;
        stopBtn.disabled = false;
      }};

      recognition.onresult = function (event) {{
        const transcript = event.results[0][0].transcript;
        transcriptEl.textContent = 'Heard: "' + transcript + '"';
        let letter = null;
        const match = transcript.toLowerCase().match(/letter\\s*([a-z])/i);
        if (match) {{
          letter = match[1].toUpperCase();
        }} else {{
          const single = transcript.trim().match(/^([a-z])$/i);
          if (single) letter = single[1].toUpperCase();
        }}
        if (letter) {{
          statusEl.className = 'status';
          statusEl.textContent = 'Detected ' + letter + '. Enter it below and select Show sign.';
          detectedEl.textContent = letter;
        }} else {{
          statusEl.className = 'status error';
          statusEl.textContent = 'No single letter detected. Say "letter" followed by A-Z.';
          detectedEl.textContent = '';
        }}
      }};

      recognition.onerror = function (event) {{
        statusEl.className = 'status error';
        statusEl.textContent = 'Speech error: ' + event.error;
        resetButtons();
      }};

      recognition.onend = resetButtons;
    }} else {{
      statusEl.className = 'status error';
      statusEl.textContent = 'Speech recognition is unavailable in this browser. Use Chrome or Edge, or type below.';
      startBtn.disabled = true;
    }}

    function startListening() {{
      if (recognition && !isListening) recognition.start();
    }}
    function stopListening() {{
      if (recognition && isListening) recognition.stop();
    }}
    function resetButtons() {{
      isListening = false;
      startBtn.disabled = false;
      stopBtn.disabled = true;
      if (statusEl.className === 'status listening') {{
        statusEl.className = 'status';
        statusEl.textContent = 'Ready to listen.';
      }}
    }}
  </script>
</body>
</html>"""
        st.iframe(speech_html, height=190)

    with st.form("speech_letter_form", border=False):
        manual_letter = st.text_input(
            "Letter (A–Z)",
            max_chars=1,
            placeholder="Type or enter the detected letter",
            key="speech_manual_input",
        )
        submitted = st.form_submit_button("Show sign", type="primary", icon=":material/search:", width="content")

    if submitted:
        set_letter(manual_letter)

    if is_gtts_available():
        languages = get_indian_languages()
        lang_names = list(languages.keys())
        current_lang_code = st.session_state.get("speech_tts_language", "en")
        default_index = next(
            (i for i, name in enumerate(lang_names) if languages[name] == current_lang_code),
            0,
        )
        selected_lang_name = st.selectbox(
            "Pronunciation language",
            lang_names,
            index=default_index,
            key="speech_lang_selector",
        )
        st.session_state.speech_tts_language = languages[selected_lang_name]
    else:
        st.caption("Audio pronunciation requires gTTS, which is not installed.")

with right_col:
    with st.container(border=True):
        current_letter = st.session_state.get("detected_letter")
        if current_letter:
            image_path = sign_image(current_letter)
            if image_path:
                with st.container(horizontal=True, vertical_alignment="center"):
                    st.subheader(f"Sign for {current_letter}")
                    st.badge("Letter", color="blue")
                st.image(image_path, caption=f'ISL sign for "{current_letter}"', width=300)

                lang = st.session_state.get("speech_tts_language", "en")
                if is_gtts_available():
                    should_autoplay = st.session_state.last_spoken_letter != current_letter
                    pronunciation_text = get_letter_pronunciation(current_letter, lang)
                    st.caption(f"Audio pronunciation ({lang.upper()})")
                    speak_text_gtts_visible(pronunciation_text, lang=lang, autoplay=should_autoplay)
                    st.session_state.last_spoken_letter = current_letter
            else:
                st.error(f'Image for letter "{current_letter}" not found.', icon=":material/error:")

            if st.button("Clear", icon=":material/refresh:", on_click=clear_speech_state, width="content"):
                pass
        else:
            st.subheader("Sign preview")
            st.caption("Speak a letter using the microphone widget or type one (A–Z) and select Show sign.")

with st.expander("How speech recognition works", icon=":material/help:"):
    st.markdown(
        """
- In cloud deployment, voice capture runs in your browser through the Web Speech API (best supported in Chrome and Edge).
- Say **"letter A"** (or any single letter A–Z), then enter the detected letter into the field and select **Show sign**.
- Audio pronunciation is generated online with Google Text-to-Speech (gTTS) in your chosen language.
- Only single English letters (A–Z) are supported at a time.
"""
    )
