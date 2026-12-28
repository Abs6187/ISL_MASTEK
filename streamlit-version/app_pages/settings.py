"""App settings: recognition model, text-to-speech testing, and feedback."""
from importlib.util import find_spec
import os

import streamlit as st

from utils.browser_tts import get_indian_languages, is_gtts_available, speak_text_gtts_visible
from utils.ui import page_header, theme_tokens

st.session_state.setdefault("selected_model", "standard")
st.session_state.setdefault("sample_text_loaded", None)

page_header(
    "Settings",
    "Choose a recognition model, test text-to-speech playback, or inspect API details.",
)

SAMPLE_TEXTS = {
    "en": "Hello! This is a test of Google Text-to-Speech.",
    "hi": "नमस्ते! यह गूगल टेक्स्ट-टू-स्पीच का परीक्षण है।",
    "bn": "হ্যালো! এটি গুগল টেক্সট-টু-স্পিচের একটি পরীক্ষা।",
    "ta": "வணக்கம்! இது கூகுள் உரை-இருந்து-பேச்சு சோதனை.",
    "te": "హలో! ఇది గూగుల్ టెక్స్ట్-టు-స్పీచ్ పరీక్ష.",
    "kn": "ಹಲೋ! ಇದು ಗೂಗಲ್ ಟೆക്ಸ್ಟ್-ಟು-ಸ್ಪೀಚ್ ಪರೀಕ್ಷೆ.",
    "ml": "ഹലോ! ഇത് ഗൂഗിൾ ടെക്സ്റ്റ്-ടു-സ്പീച്ച് പരീക്ഷണമാണ്.",
    "mr": "नमस्कार! हे गूगल टेक्स्ट-टू-स्पीच चाचणी आहे.",
    "gu": "હેલો! આ ગૂગલ ટેક્સ્ટ-ટુ-સ્પીચ ટેસ્ટ છે.",
    "pa": "ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਇਹ ਗੂਗਲ ਟੈਕਸਟ-ਟੂ-ਸਪੀਚ ਦੀ ਜਾਂਚ ਹੈ।",
}

tab_model, tab_tts, tab_feedback = st.tabs(["Recognition", "Text-to-speech", "Feedback and API"])

with tab_model:
    with st.container(border=True):
        st.subheader("Recognition model")
        h5_path = os.path.join(os.path.dirname(__file__), "..", "assets", "models", "sign_language_recognition.h5")
        options = ["standard"]
        if os.path.isfile(h5_path) and find_spec("tensorflow") is not None:
            options.append("advanced")

        labels = {"standard": "Standard MLP", "advanced": "Experimental H5"}
        current = st.session_state.get("selected_model", "standard")
        if current not in options:
            current = "standard"

        if len(options) > 1:
            chosen = st.segmented_control(
                "Active model",
                options,
                default=current,
                format_func=lambda key: labels[key],
                key="model_choice",
            )
            st.session_state.selected_model = chosen or "standard"
            st.caption("Recognition falls back to Standard MLP when the H5 input shape does not match the detected hands.")
        else:
            st.session_state.selected_model = "standard"
            st.badge("Standard MLP active", icon=":material/check_circle:", color="green")
            st.caption("The bundled scikit-learn MLP models are active. Experimental H5 recognition requires TensorFlow and a compatible model.")

with tab_tts:
    with st.container(border=True):
        st.subheader("Google Text-to-Speech (gTTS)")
        st.caption("Audio is generated online. Use the browser fallback below for offline device voices.")

        if is_gtts_available():
            indian_langs = get_indian_languages()
            col_lang, col_opts = st.columns([1.4, 1], vertical_alignment="bottom")
            with col_lang:
                selected_lang_name = st.selectbox(
                    "Language",
                    list(indian_langs.keys()),
                    index=0,
                    key="gtts_lang_selector",
                )
                gtts_lang = indian_langs[selected_lang_name]
            with col_opts:
                with st.container(horizontal=True):
                    gtts_slow = st.toggle("Slow speech", value=False, key="gtts_slow")
                    gtts_autoplay = st.toggle("Autoplay", value=True, key="gtts_autoplay")

            loaded_lang = st.session_state.get("sample_text_loaded")
            default_text = SAMPLE_TEXTS.get(loaded_lang, SAMPLE_TEXTS["en"]) if loaded_lang else SAMPLE_TEXTS["en"]
            gtts_text = st.text_area("Sample text", value=default_text, height=90, key="gtts_text_area")

            with st.container(horizontal=True):
                if st.button(f"Load {selected_lang_name} sample", key="load_sample", icon=":material/translate:"):
                    st.session_state.sample_text_loaded = gtts_lang
                    st.rerun()
                if st.button("Speak", type="primary", key="speak_gtts", icon=":material/volume_up:"):
                    if gtts_text.strip():
                        st.session_state.sample_text_loaded = None
                        speak_text_gtts_visible(gtts_text, lang=gtts_lang, slow=gtts_slow, autoplay=gtts_autoplay)
                    else:
                        st.warning("Enter some text to speak.", icon=":material/warning:")

            with st.expander("Supported Indian languages", icon=":material/language:"):
                st.markdown(
                    """
| Language | Code | Script |
| --- | --- | --- |
| English | `en` | Latin |
| Hindi | `hi` | देवनागरी |
| Bengali | `bn` | বাংলা |
| Tamil | `ta` | தமிழ் |
| Telugu | `te` | తెలుగు |
| Kannada | `kn` | ಕನ್ನಡ |
| Malayalam | `ml` | മലയാളം |
| Marathi | `mr` | मराठी |
| Gujarati | `gu` | ગુજરાતી |
| Punjabi | `pa` | ਪੰਜਾਬੀ |
"""
                )
        else:
            st.warning("gTTS is not installed. Run `pip install gTTS` to enable online audio playback.", icon=":material/warning:")

    tokens = theme_tokens()
    with st.expander("Browser text-to-speech (fallback)", icon=":material/record_voice_over:"):
        browser_tts_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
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
  .status.ok {{ background: {tokens['success_bg']}; color: {tokens['success_text']}; }}
  .status.err {{ background: {tokens['error_bg']}; color: {tokens['error_text']}; }}
  label {{
    display: block;
    font-size: 13px;
    font-weight: 500;
    margin: 10px 0 4px;
    color: {tokens['text']};
  }}
  textarea, select {{
    width: 100%;
    font-family: inherit;
    font-size: 14px;
    padding: 8px 10px;
    border-radius: 6px;
    border: 1px solid {tokens['border']};
    background: {tokens['surface']};
    color: {tokens['text']};
  }}
  .sliders {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-top: 8px;
  }}
  input[type="range"] {{
    width: 100%;
    accent-color: {tokens['accent']};
  }}
  .val {{
    color: {tokens['muted']};
    font-weight: 400;
  }}
  .actions {{
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-top: 14px;
  }}
  button {{
    font-family: inherit;
    font-size: 13px;
    font-weight: 500;
    border-radius: 6px;
    padding: 7px 14px;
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
  button.primary:hover:not(:disabled) {{ background: {tokens['accent_hover']}; }}
  button:disabled {{ opacity: 0.5; cursor: not-allowed; }}
</style>
</head>
<body>
  <div class="panel">
    <div id="status" class="status">Enter text and select Speak to test your device voice.</div>
    <label for="text-input">Text</label>
    <textarea id="text-input" rows="2">Hello! This is a test of the browser text-to-speech system.</textarea>
    <label for="voice-select">Voice</label>
    <select id="voice-select"></select>
    <div class="sliders">
      <div>
        <label for="rate-slider">Rate <span class="val" id="rate-val">1.0</span></label>
        <input type="range" id="rate-slider" min="0.5" max="2.0" step="0.1" value="1.0" />
      </div>
      <div>
        <label for="pitch-slider">Pitch <span class="val" id="pitch-val">1.0</span></label>
        <input type="range" id="pitch-slider" min="0.5" max="2.0" step="0.1" value="1.0" />
      </div>
      <div>
        <label for="volume-slider">Volume <span class="val" id="volume-val">1.0</span></label>
        <input type="range" id="volume-slider" min="0.0" max="1.0" step="0.1" value="1.0" />
      </div>
    </div>
    <div class="actions">
      <button class="primary" id="speak-btn" onclick="speakText()">Speak</button>
      <button id="stop-btn" onclick="stopSpeaking()" disabled>Stop</button>
      <button onclick="applyPreset(0.7, 1.0, 1.0)">Slow</button>
      <button onclick="applyPreset(1.0, 1.0, 1.0)">Normal</button>
      <button onclick="applyPreset(1.4, 1.0, 1.0)">Fast</button>
    </div>
  </div>
  <script>
    const synth = window.speechSynthesis;
    let voices = [];
    const statusEl = document.getElementById('status');
    const speakBtn = document.getElementById('speak-btn');
    const stopBtn = document.getElementById('stop-btn');

    function setStatus(msg, cls) {{
      statusEl.textContent = msg;
      statusEl.className = 'status' + (cls ? ' ' + cls : '');
    }}
    function loadVoices() {{
      voices = synth ? synth.getVoices() : [];
      const select = document.getElementById('voice-select');
      select.innerHTML = '';
      voices.forEach((v, idx) => {{
        const opt = document.createElement('option');
        opt.value = idx;
        opt.textContent = v.name + ' (' + v.lang + ')' + (v.default ? ' - default' : '');
        select.appendChild(opt);
      }});
    }}
    loadVoices();
    if (synth && synth.onvoiceschanged !== undefined) synth.onvoiceschanged = loadVoices;

    ['rate', 'pitch', 'volume'].forEach((k) => {{
      const el = document.getElementById(k + '-slider');
      el.oninput = () => {{ document.getElementById(k + '-val').textContent = el.value; }};
    }});

    function applyPreset(rate, pitch, vol) {{
      document.getElementById('rate-slider').value = rate;
      document.getElementById('pitch-slider').value = pitch;
      document.getElementById('volume-slider').value = vol;
      document.getElementById('rate-val').textContent = rate.toFixed(1);
      document.getElementById('pitch-val').textContent = pitch.toFixed(1);
      document.getElementById('volume-val').textContent = vol.toFixed(1);
    }}

    function speakText() {{
      const text = document.getElementById('text-input').value.trim();
      if (!text) {{ setStatus('Enter some text first.', 'err'); return; }}
      synth.cancel();
      const u = new SpeechSynthesisUtterance(text);
      const vIdx = document.getElementById('voice-select').value;
      if (voices[vIdx]) u.voice = voices[vIdx];
      u.rate = parseFloat(document.getElementById('rate-slider').value);
      u.pitch = parseFloat(document.getElementById('pitch-slider').value);
      u.volume = parseFloat(document.getElementById('volume-slider').value);
      u.onstart = () => {{ setStatus('Speaking...', 'ok'); speakBtn.disabled = true; stopBtn.disabled = false; }};
      u.onend = () => {{ setStatus('Finished speaking.', ''); speakBtn.disabled = false; stopBtn.disabled = true; }};
      u.onerror = (e) => {{ setStatus('Error: ' + e.error, 'err'); speakBtn.disabled = false; stopBtn.disabled = true; }};
      synth.speak(u);
    }}

    function stopSpeaking() {{
      if (synth) synth.cancel();
      setStatus('Stopped.', '');
      speakBtn.disabled = false;
      stopBtn.disabled = true;
    }}

    if (!('speechSynthesis' in window)) {{
      setStatus('Browser text-to-speech is not supported in this browser.', 'err');
      speakBtn.disabled = true;
    }}
  </script>
</body>
</html>"""
        st.iframe(browser_tts_html, height=340)

with tab_feedback:
    col_fb, col_api = st.columns(2, gap="large")
    with col_fb:
        with st.form("feedback_form"):
            st.subheader("Send feedback")
            st.selectbox(
                "Feedback type",
                ["Bug report", "Feature request", "General feedback", "Question"],
                key="feedback_type",
            )
            feedback_text = st.text_area(
                "Message",
                placeholder="Describe what worked well or what should be improved...",
                height=130,
                key="feedback_text",
            )
            st.text_input("Email (optional)", placeholder="you@example.com", key="feedback_email")
            submitted = st.form_submit_button("Submit feedback", type="primary", icon=":material/send:")
            if submitted:
                if feedback_text.strip():
                    st.toast("Thanks for your feedback.", icon=":material/check_circle:")
                    st.success("Thank you for your feedback. We appreciate your input.")
                else:
                    st.warning("Enter a message before submitting.", icon=":material/warning:")

    with col_api:
        with st.container(border=True):
            st.subheader("Web game API")
            st.caption("The Streamlit app runs recognition directly without this server. The companion Flask game exposes:")
            st.markdown(
                """
- `GET /healthz` — health check
- `POST /predict` — classify a single frame (`category`: `general` or `math`)
"""
            )
            st.code(
                """curl -X POST https://isl-mastek.onrender.com/predict \\
  -H "Content-Type: application/json" \\
  -d '{"image": "data:image/jpeg;base64,...", "category": "general"}'""",
                language="bash",
            )
