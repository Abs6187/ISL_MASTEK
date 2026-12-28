"""Indian Sign Language practice hub."""
import streamlit as st
from utils.ui import header
from utils.sign_images import sign_image

st.set_page_config(page_title="ISL Studio · Home", page_icon="🤟", layout="wide")
header("Indian Sign Language", "Practice one sign at a time. Look up a gesture or use your camera to recognize it.", "ISL STUDIO   /   MASTEK DEEPBLUE")

modes = [
    ("Text to sign", "Look up a letter or digit and hear it pronounced.", "4_Text_to_Sign_Translation", "keyboard"),
    ("Speech to sign", "Say a letter and review the matching sign.", "3_Speech_to_Sign_Translation", "mic"),
    ("Recognize letters", "Show a one-hand or two-hand sign for A–Z.", "1_Sign_Alphabet_Recognition", "sign_language"),
    ("Recognize numbers", "Hold up a number sign from 0 to 9.", "2_Sign_Number_Recognition", "pin"),
]
for row in (modes[:2], modes[2:]):
    for col, (title, description, path, icon) in zip(st.columns(2), row):
        with col.container(border=True):
            st.page_link(f"pages/{path}.py", label=f"**{title}**", icon=f":material/{icon}:", width="stretch")
            st.caption(description)

st.subheader("Sign gallery")
for col, letter in zip(st.columns(4), "AB59"):
    col.image(sign_image(letter), caption=letter, width="stretch")

st.page_link("pages/7_Camera_Test.py", label="Check your camera", icon=":material/videocam:")
