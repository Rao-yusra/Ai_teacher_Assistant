"""
Smart Teacher Assistant — PHASE 3: RAG + AI Agent (the complete app)
Run with:   streamlit run Home.py
"""

from datetime import date

import streamlit as st

import config
from attendance_service import get_attendance_by_date
from database import create_tables
from llm import is_api_key_set
from notes_service import list_note_files
from sample_data import load_sample_data
from student_service import get_all_students

st.set_page_config(page_title="Smart Teacher Assistant", page_icon="🎓")
create_tables()
# Home.py me st.set_page_config ke neeche ye paste kar do

st.markdown("""
<style>
/* ===== HOME PREMIUM HEADER - Video jaisa ===== */
.home-header {
    background: linear-gradient(135deg, #0DAAFF 0%, #E291FF 55%, #0DAAFF 100%);
    padding: 38px 30px 32px 30px;
    border-radius: 26px;
    margin: 10px 0px 28px 0px;
    text-align: center;
    box-shadow: 0px 12px 30px rgba(20,17,94,0.30);
    position: relative;
    overflow: hidden;
}
.home-header::before {
    content: "";
    position: absolute;
    width: 200px; height: 200px;
    background: rgba(255,255,255,0.15);
    border-radius: 50%;
    top: -80px; right: -40px;
}
.home-header::after {
    content: "";
    position: absolute;
    width: 140px; height: 140px;
    background: rgba(255,255,255,0.10);
    border-radius: 50%;
    bottom: -60px; left: -30px;
}
.home-pill {
    display: inline-block;
    background: rgba(255,255,255,0.22);
    color: white !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    letter-spacing: 1.5px;
    padding: 6px 16px;
    border-radius: 50px;
    margin-bottom: 12px;
}
.home-header h1 {
    .home-header h1 {
    color: #14115E !important;
    font-size: 52px !important;
    margin: 0px !important;
    line-height: 1.05 !important;
    border: none !important;
    padding: 0px !important;
}
.home-header h2 {
    color: #FFD966 !important;
    font-size: 20px !important;
    font-weight: 600 !important;
    margin: 8px 0px 0px 0px !important;
}
.home-header p {
    color: #E8E6FF !important;
    font-size: 15.5px !important;
    margin: 10px auto 0px auto !important;
    max-width: 520px;
    line-height: 1.5;
}


</style>

<div class='home-header'>
    <div class='home-pill'>✦ YOUR TEACHING PARTNER</div>
    <h1>TeachMate</h1>
    <h2>Welcome back, Teacher! 👋</h2>
    <p>Your AI reads your notes and helps you manage students, attendance, quizzes & assignments — all in one place.</p>
</div>
""", unsafe_allow_html=True)


# ---------- UI ONLY - Nayi Blue Palette ----------
st.markdown("""
<style>
.stApp { background-color: #DFF3FA; }
h1 { color: #14115E !important; text-align: center !important; font-size: 48px !important; }
.subtitle { color: #137AB4; text-align: center; font-size: 18px; margin-bottom: 35px; }

/* Demo wala Circle */
.circle {
    width: 150px; height: 150px;
    background-color: #A9DDF0;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 70px;
    margin: 10px auto 15px auto;
    border: 5px solid white;
    box-shadow: 0px 6px 15px rgba(20, 17, 94, 0.25);
    position: relative;
}

/* Card */
.card {
    background: #FFFFFF;
    border-radius: 20px 20px 0px 0px;
    padding: 15px 5px 10px 5px;
    text-align: center;
    border: 1px solid white;
    border-bottom: none;
    margin-bottom: 0px !important;
    padding-bottom: 10px !important;
}

/* Card aur Button ke beech ka gap khatam */
div[data-testid="stVerticalBlock"] > div:has(> div > .card) {
    margin-bottom: 0px !important;
    padding-bottom: 0px !important;
}
div[data-testid="element-container"]:has(.card) {
    margin-bottom: 0px !important;
    padding-bottom: 0px !important;
}

/* Neeche wala Button - Bilkul Card jitna wide */
div.stButton {
    width: 100% !important;
    margin-top: -1px !important;
    padding-top: 0px !important;
}
div.stButton > button {
    width: 100% !important;
    min-width: 100% !important;
    max-width: 100% !important;
    border-radius: 0px 0px 20px 20px !important;
    background-color: #14115E !important;
    color: white !important;
    border: none !important;
    font-size: 15px !important;
    font-weight: bold !important;
    padding: 12px 10px !important;
    text-align: center !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    margin: 0px !important;
}
div.stButton > button:hover {
    background-color: #00A9C6 !important;
    color: white !important;
}
div.stButton > button p,
div.stButton > button span {
    color: white !important;
    text-align: center !important;
    width: 100% !important;
}

/* Floating AI Button - WhatsApp jaisa, right-bottom corner me */
.floating-ai {
    position: fixed;
    bottom: 25px;
    right: 25px;
    z-index: 9999;
    text-align: center;
}
.floating-ai a {
    text-decoration: none !important;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 5px;
}
.floating-ai-icon {
    width: 65px;
    height: 65px;
    background-color: #14115E;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 32px;
    box-shadow: 0px 6px 18px rgba(20, 17, 94, 0.4);
    border: 3px solid white;
}
.floating-ai-icon:hover {
    background-color: #00A9C6;
}
.floating-ai-label {
    background-color: #14115E;
    color: white !important;
    font-size: 12px;
    font-weight: bold;
    padding: 4px 12px;
    border-radius: 50px;
    box-shadow: 0px 4px 10px rgba(20, 17, 94, 0.3);
    white-space: nowrap;
}

/* Metrics */
[data-testid="stMetric"] {
    background-color: white !important;
    border: 2px solid #A9DDF0 !important;
    border-radius: 20px !important;
    padding: 12px !important;
}
[data-testid="stMetricLabel"] { color: #137AB4 !important; }
[data-testid="stMetricValue"] { color: #14115E !important; }
h2, h3 { color: #14115E !important; }
/* Sidebar - Soft Lavender Purple, matches Blue palette */
[data-testid="stSidebar"] {
    background-color: #D8D2F5 !important;
}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] div,
[data-testid="stSidebar"] a,
[data-testid="stSidebar"] label {
    color: #14115E !important;
}
/* Sidebar - Selected page highlight */
[data-testid="stSidebarNav"] a[aria-current="page"] {
    background-color: #FFFFFF !important;
    color: #14115E !important;
    font-weight: 700 !important;
}
/* Sidebar - Code boxes White */
[data-testid="stSidebar"] code {
    background-color: #FFFFFF !important;
    color: #14115E !important;
}
</style>
""", unsafe_allow_html=True)

st.markdown("<h1>🎓 Smart Teacher Assistant</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'> The AI reads your notes (RAG) and helps you as an assistant (Agent).</p>", unsafe_allow_html=True)

# ---------- Row 1 : 3 Cards ----------
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown("<div class='card'><div class='circle'>🧑‍🎓</div></div>", unsafe_allow_html=True)
    if st.button("Students", use_container_width=True):
        st.switch_page("pages/1_Students.py")
with c2:
    st.markdown("<div class='card'><div class='circle'>✅</div></div>", unsafe_allow_html=True)
    if st.button("Attendance", use_container_width=True):
        st.switch_page("pages/2_Attendance.py")
with c3:
    st.markdown("<div class='card'><div class='circle'>❓</div></div>", unsafe_allow_html=True)
    if st.button("Quiz Generator", use_container_width=True):
        st.switch_page("pages/3_Quiz_Generator.py")

st.markdown("<br>", unsafe_allow_html=True)

# ---------- Row 2 : 2 Cards - Center me ----------
_, c4, c5, _ = st.columns([1, 2, 2, 1])
with c4:
    st.markdown("<div class='card'><div class='circle'>📝</div></div>", unsafe_allow_html=True)
    if st.button("Assignment Generator", use_container_width=True):
        st.switch_page("pages/4_Assignment_Generator.py")
with c5:
    st.markdown("<div class='card'><div class='circle'>📖</div></div>", unsafe_allow_html=True)
    if st.button("Class Notes", use_container_width=True):
        st.switch_page("pages/5_Notes.py")

st.markdown("<br><br>", unsafe_allow_html=True)

# ---------- Quick numbers - LOGIC SAME ----------
students = get_all_students()
today = get_attendance_by_date(date.today().isoformat())

col1, col2, col3, col4 = st.columns(4)
col1.metric("Students", len(students))
col2.metric("Present today", int((today["status"] == "Present").sum()))
col3.metric("Absent today", int((today["status"] == "Absent").sum()))
col4.metric("Notes files", len(list_note_files()))

# ---------- AI status - LOGIC SAME ----------
if is_api_key_set():
    st.success(f"AI connected: Groq / `{config.CHAT_MODEL}`")
else:
    st.error("No Groq key found. Add `GROQ_API_KEY=gsk_...` to your `.env` file and restart.")

# ---------- Sample data - LOGIC SAME ----------
st.subheader("First time here?")
if st.button("Load sample class data (8 students)"):
    added = load_sample_data()
    if added:
        st.success(f"Added {added} students with marks and 5 days of attendance.")
        st.rerun()
    else:
        st.info("Sample data is already loaded.")
st.markdown("<p style='color:#14115E; font-size:15px; font-weight:bold;'>Then open <b>Class Notes</b> and click <b>Use sample notes</b> to try RAG.</p>", unsafe_allow_html=True)

# ---------- Floating AI Button ----------
st.markdown("""
<div class='floating-ai'>
    <a href='/AI_Assistant' target='_self'>
        <div class='floating-ai-icon'>🤖</div>
        <div class='floating-ai-label'>Ask AI</div>
    </a>
</div>
""", unsafe_allow_html=True)