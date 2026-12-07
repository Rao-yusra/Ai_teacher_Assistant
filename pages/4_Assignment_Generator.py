import streamlit as st

from assignment_service import ASSIGNMENT_TYPES, generate_assignment
from pdf_service import assignment_to_pdf
from database import create_tables
from llm import is_api_key_set
from notes_service import notes_ready

st.set_page_config(page_title="Assignment Generator", page_icon="📝", layout="centered")
create_tables()
# Paste this below st.set_page_config
# Change only these 3 lines for each page
PAGE_ICON = "📝"
PAGE_TITLE = "Assignment Generator"
PAGE_DESC = "Generate classwork and homework from your notes."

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
    color: white !important;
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

# ---------- Color Palette ----------
st.markdown("""
<style>
/* 1. Main Background - Light Blue */
.stApp {
    background-color: #DFF3FA !important;
}
/* 2. Default Text - Navy Blue for good contrast on light background */
p, label, span, div {
    color: #14115E !important;
}
/* 3. Page Title - Navy Blue with Gold underline */
h1 {
    color: #14115E !important;
    border-bottom: 4px solid #FFC107 !important;
    padding-bottom: 8px;
}
/* 4. Subheader - Navy Blue */
h2, h3, h4 {
    color: #14115E !important;
}
/* 5. Form - White card */
[data-testid="stForm"] {
    background-color: #FFFFFF !important;
    border-radius: 12px !important;
    padding: 20px !important;
}
/* 6. Primary Button - Navy background with White text */
div.stButton > button,
div[data-testid="stFormSubmitButton"] > button {
    background-color: #14115E !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    width: 100% !important;
}
div.stButton > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {
    background-color: #2A2580 !important;
    color: #FFFFFF !important;
}
div.stButton > button p,
div.stButton > button span,
div[data-testid="stFormSubmitButton"] > button p,
div[data-testid="stFormSubmitButton"] > button span {
    color: #FFFFFF !important;
}
/* 7. Download Button - White background with Navy text and Navy border */
div.stDownloadButton > button {
    background-color: #FFFFFF !important;
    color: #14115E !important;
    border: 2px solid #14115E !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    width: 100% !important;
}
div.stDownloadButton > button p,
div.stDownloadButton > button span {
    color: #14115E !important;
}
/* 8. Input Fields - White background with Navy text */
input, textarea, select {
    background-color: #FFFFFF !important;
    color: #14115E !important;
}
/* 9. Error Message - Red background with White text */
div[data-testid="stAlertError"] {
    background-color: #E74C3C !important;
    color: #FFFFFF !important;
}
div[data-testid="stAlertError"] * {
    color: #FFFFFF !important;
}
/* 10. Warning Message - Gold background with Navy text */
div[data-testid="stAlertWarning"] {
    background-color: #FFC107 !important;
    color: #14115E !important;
}
div[data-testid="stAlertWarning"] * {
    color: #14115E !important;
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

#st.title("📝 Assignment Generator")

if not is_api_key_set():
    st.error("No Groq key found. Add `GROQ_API_KEY=gsk_...` to your `.env` file and restart.")
    st.stop()

# ---------- 1. The Form -----------------------------------------------------
with st.form("assignment_form"):
    topic = st.text_input("Topic", placeholder="Factors affecting photosynthesis")
    col1, col2, col3 = st.columns(3)
    assignment_type = col1.selectbox("Type", ASSIGNMENT_TYPES)
    grade = col2.text_input("Grade", value="Grade 8")
    num_tasks = col3.slider("Tasks", 1, 10, 5)
    instructions = st.text_area("Extra instructions (optional)",
                                placeholder="Include one real-life example question")
    # Use the teacher's notes (RAG)
    use_notes = st.checkbox("Use my class notes (RAG)", value=notes_ready(), disabled=not notes_ready(),
                            help="Add notes on the Class Notes page first.")
    submitted = st.form_submit_button("Generate assignment", type="primary")

if submitted:
    if not topic.strip():
        st.warning("Please type a topic.")
    else:
        with st.spinner("The AI is writing the assignment..."):
            try:
                # Session state keeps the assignment when the page reruns (e.g. on a click)
                st.session_state.assignment = generate_assignment(
                    topic, assignment_type, grade, num_tasks, instructions, use_notes
                )
            except Exception as error:
                st.error(f"The AI could not write the assignment. Please try again.\n\n{error}")


    # ---------- 2. Show the Assignment ------------------------------------------
# (Upar wala hissa same rahega)

assignment = st.session_state.get("assignment")
if assignment:
    st.markdown(assignment)

    # --- NAYA: Download format ka option ---
    download_format = st.radio("Download format", ["PDF (.pdf)", "Text (.md)"])

if download_format == "PDF (.pdf)":
    st.download_button(
        "⬇️ Download (PDF)",
        data=assignment_to_pdf(assignment),
        file_name="assignment.pdf",
        mime="application/pdf",
        key="dl_assign_pdf"
    )
else:
    st.download_button(
        "⬇️ Download (Markdown)",
        data=assignment,
        file_name="assignment.md",
        key="dl_assign_md"
    )