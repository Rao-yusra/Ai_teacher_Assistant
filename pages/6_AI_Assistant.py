
#===========================================================
import streamlit as st

from agent_service import ask_agent
from database import create_tables
from llm import is_api_key_set

st.set_page_config(page_title="AI Assistant", page_icon="🤖")
create_tables()
# Paste this below st.set_page_config
# Change only these 3 lines for each page
PAGE_ICON = "🤖"
PAGE_TITLE = "AI Assistant"
PAGE_DESC = "Ask anything from your notes, get instant help for teaching."

st.markdown(f"""
<style>
/* ===== PREMIUM HEADER ===== */
.teachmate-header {{
     background: linear-gradient(135deg, #0088FF 0%, #D096FF 55%, #0DAAFF 100%);
    padding: 28px 30px 26px 30px;
    border-radius: 24px;
    margin: 10px 0px 28px 0px;
    box-shadow: 0px 12px 30px rgba(20,17,94,0.30);
    position: relative;
    overflow: hidden;
}}
/* Soft circle glow in background */
.teachmate-header::before {{
    content: "";
    position: absolute;
    width: 180px; height: 180px;
    background: rgba(255,255,255,0.15);
    border-radius: 50%;
    top: -70px; right: -40px;
}}
.teachmate-header::after {{
    content: "";
    position: absolute;
    width: 120px; height: 120px;
    background: rgba(255,255,255,0.10);
    border-radius: 50%;
    bottom: -50px; right: 120px;
}}
.app-pill {{
    display: inline-block;
    background: rgba(255,255,255,0.22);
    color: white !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    letter-spacing: 1.5px;
    padding: 5px 14px;
    border-radius: 50px;
    margin-bottom: 10px;
}}
.teachmate-header h1 {{
    color: #14115E !important;
    font-size: 38px !important;
    margin: 0px !important;
    line-height: 1.1 !important;
    border: none !important;
    padding: 0px !important;
}}
.teachmate-header p {{
    color: #E8E6FF !important;
    font-size: 15px !important;
    margin: 8px 0px 0px 0px !important;
    opacity: 0.95;
}}


</style>

<div class='teachmate-header'>
    <div class='app-pill'>TEACHMATE - YOUR TEACHING PARTNER</div>
    <h1>{PAGE_ICON} {PAGE_TITLE}</h1>
    <p>{PAGE_DESC}</p>
</div>
""", unsafe_allow_html=True)


# ---------- Color Palette - Light Blue Background and Blue Buttons ----------
st.markdown("""
<style>
/* Main Background - Light Blue */
.stApp {
    background-color: #DFF3FA !important;
}
/* Title - Navy Blue */
h1 {
    color: #14115E !important;
}
/* Caption - Navy Blue */
[data-testid="stCaptionContainer"] {
    color: #14115E !important;
}
/* Chat Message - White bar behind both User and AI messages */
[data-testid="stChatMessage"] {
    background-color: #FFFFFF !important;
    border-radius: 12px !important;
    padding: 12px 16px !important;
    margin-bottom: 10px !important;
    border: 1px solid #D6EAF8 !important;
}
/* Chat Text - Navy Blue */
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] span,
[data-testid="stChatMessage"] div {
    color: #14115E !important;
}
/* All Buttons - Navy Blue background with White text */
div.stButton > button {
    background-color: #14115E !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    opacity: 1 !important;
}
div.stButton > button:hover {
    background-color: #2A2580 !important;
    color: #FFFFFF !important;
}
div.stButton > button p,
div.stButton > button span {
    color: #FFFFFF !important;
    opacity: 1 !important;
}
/* Disabled Button - Also Blue, not faded Grey */
div.stButton > button:disabled {
    background-color: #14115E !important;
    color: #FFFFFF !important;
    opacity: 1 !important;
}
div.stButton > button:disabled p,
div.stButton > button:disabled span {
    color: #FFFFFF !important;
    opacity: 1 !important;
}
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

#st.title("🤖 AI Assistant")
st.caption("Ask in plain English. The assistant uses tools to read and update your real data.")

if not is_api_key_set():
    st.error("No Groq key found. Add `GROQ_API_KEY=gsk_...` to your `.env` file and restart.")
    st.stop()

EXAMPLES = [
    "Who was absent today?",
    "Which students have attendance below 80%?",
    "Show Ali Raza's marks",
    "Who has the highest marks in Math?",
    "Mark R005 absent today",
    "What do my notes say about stomata?",
]

# The chat history lives in session_state so it survives page reruns
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.write("**Try asking:**")
    for example in EXAMPLES:
        st.code(example, language=None)
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

# 1. Show the old messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 2. A new message from the teacher
if prompt := st.chat_input("Ask about students, attendance, marks or notes..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking and using tools..."):
            try:
                reply = ask_agent(st.session_state.messages)
            except Exception as error:
                reply = f"Sorry, something went wrong. Please try again.\n\n`{error}`"
        st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})