"""Shared header, motion preferences and navigation."""
import streamlit as st


def header(title, subtitle, eyebrow="ISL STUDIO"):
    st.html("""<style>
    .stMainBlockContainer {max-width:1120px; padding-top:4.5rem}
    [data-testid="stSidebar"] {background:#0a1628; border-right:1px solid #20354a}
    [data-testid="stSidebarNavLink"] {
      min-height:2.6rem; border-left:3px solid transparent; border-radius:.6rem;
      transition:background-color .15s ease,border-color .15s ease
    }
    [data-testid="stSidebarNavLink"]:hover {background:#132642}
    [data-testid="stSidebarNavLink"][aria-current="page"] {
      border-color:#53dec2; background:rgba(45,212,191,.14)
    }
    .isl-hero {
      isolation:isolate; overflow:hidden; position:relative; border:1px solid #265065;
      border-radius:24px; padding:clamp(1.2rem,2.4vw,2rem);
      background:radial-gradient(circle at 92% 20%,#175968,transparent 48%),#10243c;
      margin-bottom:.5rem
    }
    .isl-hero::after {
      content:""; position:absolute; z-index:-1; right:-4rem; top:-8rem;
      width:20rem; height:20rem; border-radius:45%; border:1px solid #51e1bf88;
      box-shadow:0 0 0 28px #56ddbb12,0 0 0 56px #56ddbb10,0 0 0 84px #56ddbb08
    }
    .isl-hero small {color:#75efd6; font-weight:700; letter-spacing:.16em; font-size:.78rem}
    .isl-hero h1 {margin:0;line-height:1.15;font-size:clamp(2rem,4vw,3.6rem); letter-spacing:-.045em; padding:.4rem 0}
    .isl-hero p {max-width:35rem; margin:0; color:#c4d9ed; font-size:1.05rem}
    [data-testid="stPageLink"] a {color:#75efd6; padding:.25rem 0}
    [data-testid="stImage"] img {border-radius:16px}
    .prediction-box {background:#10243c; border-radius:16px; padding:1rem; text-align:center}
    .prediction-text {font-size:2rem; color:#75efd6}
    @media (prefers-reduced-motion:no-preference) {
      .isl-hero {animation:enter .45s ease-out both}
      .isl-hero::after {animation:orbit 18s linear infinite}
      @keyframes enter {from {opacity:0; transform:translateY(8px)}}
      @keyframes orbit {to {transform:rotate(360deg)}}
    }
    [data-testid="stSidebarNavLink"]:focus-visible {outline:2px solid #53dec2}
    @media (prefers-reduced-motion:reduce) {[data-testid="stSidebarNavLink"] {transition:none}}
    @media (max-width:640px) {.isl-hero::after {opacity:.28}}
    </style>""")
    st.html(f'<header class="isl-hero"><small>{eyebrow}</small><h1>{title}</h1><p>{subtitle}</p></header>')
    st.sidebar.link_button("Practice game ↗", "https://isl-mastek.onrender.com/", width="stretch")
    st.sidebar.link_button("Watch the demo ↗", "https://youtu.be/TAf5Z4fR3uI", width="stretch")
