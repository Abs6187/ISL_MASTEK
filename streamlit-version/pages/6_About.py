import streamlit as st
from utils.ui import header

st.set_page_config(page_title="About ISL Studio", page_icon="🤟", layout="wide")
header("About ISL Studio", "A Mastek DeepBlue Season 11 project for practicing Indian Sign Language.")
st.subheader("How recognition works")
st.write("MediaPipe locates 21 points on each hand. A classifier uses their relative positions to estimate a letter or digit. Lighting, camera angle and movement can change the result.")
st.write("This tool covers individual characters. It cannot interpret continuous signing or translate sentences.")
st.subheader("Project team")
st.write("Abhay Gupta · Bhumika Patel · Kripanshu Gupta · Dipanshu Patel")
st.link_button("Explore the project on GitHub", "https://github.com/Abs6187/ISL_MASTEK")
