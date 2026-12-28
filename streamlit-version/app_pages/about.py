"""About ISL Studio and project team."""
import streamlit as st

from utils.ui import page_header

page_header(
    "About ISL Studio",
    "Built by Team HII_1 for Mastek DeepBlue Season 11.",
)

col1, col2 = st.columns(2, gap="large")
with col1:
    with st.container(border=True, height="stretch"):
        st.subheader("How recognition works")
        st.write(
            "MediaPipe Tasks locates 21 landmarks on each visible hand. A scikit-learn classifier uses the "
            "normalized landmark coordinates to estimate an Indian Sign Language letter or digit directly from your webcam."
        )
        st.caption("Lighting, background clutter, camera angle, and hand motion can affect accuracy.")

with col2:
    with st.container(border=True, height="stretch"):
        st.subheader("Current scope")
        st.write(
            "ISL Studio supports individual fingerspelling letters (A–Z) and digits (0–9) in both directions: "
            "lookup from text or speech, and live webcam recognition."
        )
        st.caption("Continuous signing, regional variations, and full sentence translation are not supported.")

st.subheader("Project team")
st.caption("Problem statement: Bridging communication gaps for the hearing-impaired in India · Mentor: Sucheta Ranade")

team = [
    ("Abhay Gupta", "https://in.linkedin.com/in/abhay-gupta-197b17264"),
    ("Bhumika Patel", "https://www.linkedin.com/in/bhumika-patel-ml/"),
    ("Kripanshu Gupta", "https://in.linkedin.com/in/kripanshu-gupta-a66349261"),
    ("Dipanshu Patel", "https://www.linkedin.com/in/dipanshu-patel-080513243/"),
]

for col, (name, url) in zip(st.columns(4), team):
    with col.container(border=True, height="stretch"):
        st.markdown(f"**{name}**")
        st.link_button("LinkedIn", url, icon=":material/open_in_new:", width="stretch")

with st.container(horizontal=True):
    st.link_button(
        "GitHub repository",
        "https://github.com/Abs6187/ISL_MASTEK",
        icon=":material/code:",
        width="content",
    )
    st.link_button(
        "Practice game",
        "https://isl-mastek.onrender.com/",
        icon=":material/sports_esports:",
        width="content",
    )
    st.link_button(
        "Project demo",
        "https://youtu.be/TAf5Z4fR3uI",
        icon=":material/play_circle:",
        width="content",
    )
