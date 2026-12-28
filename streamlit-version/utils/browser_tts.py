"""Pronunciation audio and browser speech synthesis."""
import io
import json

import streamlit as st
import streamlit.components.v1 as components

# Try to import gTTS
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

# Supported Indian Languages for gTTS
INDIAN_LANGUAGES = {
    "English": "en",
    "Hindi (हिन्दी)": "hi",
    "Bengali (বাংলা)": "bn",
    "Tamil (தமிழ்)": "ta",
    "Telugu (తెలుగు)": "te",
    "Kannada (ಕನ್ನಡ)": "kn",
    "Malayalam (മലയാളം)": "ml",
    "Marathi (मराठी)": "mr",
    "Gujarati (ગુજરાતી)": "gu",
    "Punjabi (ਪੰਜਾਬੀ)": "pa",
}

# Letter pronunciations in different Indian languages
LETTER_PRONUNCIATIONS = {
    "en": lambda letter: f"The letter {letter}",
    "hi": lambda letter: f"अक्षर {letter}",
    "bn": lambda letter: f"অক্ষর {letter}",
    "ta": lambda letter: f"எழுத்து {letter}",
    "te": lambda letter: f"అక్షరం {letter}",
    "kn": lambda letter: f"ಅಕ್ಷರ {letter}",
    "ml": lambda letter: f"അക്ഷരം {letter}",
    "mr": lambda letter: f"अक्षर {letter}",
    "gu": lambda letter: f"અક્ષર {letter}",
    "pa": lambda letter: f"ਅੱਖਰ {letter}",
}

def get_letter_pronunciation(letter: str, lang: str = "en") -> str:
    """
    Get the pronunciation text for a letter in the specified language.
    
    Args:
        letter: The letter to pronounce (A-Z)
        lang: Language code (default 'en')
    
    Returns:
        str: The pronunciation text in the specified language
    """
    if lang in LETTER_PRONUNCIATIONS:
        return LETTER_PRONUNCIATIONS[lang](letter)
    return LETTER_PRONUNCIATIONS["en"](letter)


def get_indian_languages() -> dict:
    """Return the dictionary of supported Indian languages."""
    return INDIAN_LANGUAGES.copy()


@st.cache_data(max_entries=128, ttl=3600, show_spinner=False)
def _pronunciation(text, lang, slow):
    buffer = io.BytesIO()
    gTTS(text=text, lang=lang, slow=slow, timeout=4).write_to_fp(buffer)
    return buffer.getvalue()


def speak_text_gtts(text: str, lang: str = 'en', slow: bool = False, autoplay: bool = True):
    """Render a native player with optional autoplay."""
    if not text or not GTTS_AVAILABLE:
        return False
    
    try:
        audio_bytes = _pronunciation(text, lang, slow)
        st.audio(audio_bytes, format="audio/mp3", autoplay=autoplay)
        return True
        
    except Exception as e:
        st.warning(f"gTTS error: {str(e)}")
        return False


def speak_text_gtts_visible(text: str, lang: str = 'en', slow: bool = False, autoplay: bool = True):
    return speak_text_gtts(text, lang, slow, autoplay)


def speak_text_browser(text: str, rate: float = 1.0, pitch: float = 1.0, volume: float = 1.0):
    """
    Speak text using browser's native Text-to-Speech API (Web Speech API).
    This is a fallback option that may not work in all environments.
    
    Args:
        text: Text to speak
        rate: Speech rate (0.1 to 10, default 1.0)
        pitch: Voice pitch (0 to 2, default 1.0)
        volume: Volume (0 to 1, default 1.0)
    """
    if not text:
        return
    
    text = json.dumps(text).replace("<", "\\u003c")
    rate, pitch, volume = float(rate), float(pitch), float(volume)

    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
    </head>
    <body>
    <script>
        (function() {{
            // Check if speech synthesis is supported
            if ('speechSynthesis' in window) {{
                const utterance = new SpeechSynthesisUtterance({text});
                utterance.lang = 'en-US';
                utterance.rate = {rate};
                utterance.pitch = {pitch};
                utterance.volume = {volume};
                
                // Speak the text
                window.speechSynthesis.cancel(); // Cancel any ongoing speech
                window.speechSynthesis.speak(utterance);
            }} else {{
                console.warn('Speech synthesis not supported');
            }}
        }})();
    </script>
    </body>
    </html>
    """
    
    # Run in an isolated component.
    components.html(html_code, height=0)


def speak_text(text: str, rate: float = 1.0, pitch: float = 1.0, volume: float = 1.0):
    """
    Main function to speak text - tries gTTS first, falls back to browser TTS.
    
    Args:
        text: Text to speak
        rate: Speech rate (used for browser TTS fallback)
        pitch: Voice pitch (used for browser TTS fallback)
        volume: Volume (used for browser TTS fallback)
    """
    if not text:
        return
    
    # Try gTTS first (more reliable)
    if GTTS_AVAILABLE:
        success = speak_text_gtts(text)
        if success:
            return
    
    # Fall back to browser TTS
    speak_text_browser(text, rate, pitch, volume)


def stop_speech():
    """Stop any ongoing browser-based speech"""
    html_code = """
    <script>
        if ('speechSynthesis' in window) {
            window.speechSynthesis.cancel();
        }
    </script>
    """
    components.html(html_code, height=0)


def is_gtts_available():
    """Check if gTTS is available"""
    return GTTS_AVAILABLE
