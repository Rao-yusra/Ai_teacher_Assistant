
#================================================================
import streamlit as st

import config
import notes_service
from database import create_tables
from llm import is_api_key_set

st.set_page_config(page_title="Class Notes", page_icon="📚")
create_tables()
# Paste this below st.set_page_config
# Change only these 3 lines for each page
PAGE_ICON = "📖"
PAGE_TITLE = "Class Notes"
PAGE_DESC = "Upload your notes, AI will read and answer from them."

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

#st.title("📚 Class Notes (RAG)")
st.caption("Add your notes once. The Q&A box, quizzes, assignments and the assistant can all use them.")

# ---------- 1. Add notes (LOAD -> SPLIT -> EMBED -> STORE) -------------------
uploaded_files = st.file_uploader("Upload notes (PDF, TXT or MD)", type=["pdf", "txt", "md"],
                                  accept_multiple_files=True)

col1, col2 = st.columns(2)
add_clicked = col1.button("Add to notes", type="primary", disabled=not uploaded_files)
sample_clicked = col2.button("Use sample notes (Photosynthesis)")

if add_clicked or sample_clicked:
    if sample_clicked:
        files = [(config.SAMPLE_NOTES_FILE.name, config.SAMPLE_NOTES_FILE.read_bytes())]
    else:
        files = [(file.name, file.getvalue()) for file in uploaded_files]

    for file_name, file_bytes in files:
        try:
            notes_service.add_note_file(file_name, file_bytes)
        except Exception as error:
            st.error(f"Could not read {file_name}: {error}")

    with st.spinner("Splitting and embedding the notes (the first time takes about a minute)..."):
        chunks = notes_service.build_index()
    if chunks:
        st.success(f"Notes are ready: {chunks} chunks stored.")

note_files = notes_service.list_note_files()
st.write("**Notes added:**", ", ".join(note_files) if note_files else "none yet")
if note_files and st.button("Delete all notes"):
    notes_service.delete_all_notes()
    st.rerun()

st.divider()

# ---------- 2. Ask the notes (RETRIEVE -> GENERATE) -------------------------
st.subheader("Ask a question about your notes")

if not is_api_key_set():
    st.error("No Groq key found. Add `GROQ_API_KEY=gsk_...` to your `.env` file and restart.")
    st.stop()

question = st.text_input("Question", placeholder="What are the raw materials of photosynthesis?")

if st.button("Ask", disabled=not question.strip()):
    with st.spinner("Searching the notes and thinking..."):
        try:
            answer, chunks = notes_service.answer_from_notes(question)
        except Exception as error:
            st.error(f"Something went wrong. Please try again.\n\n{error}")
            st.stop()
    st.markdown(answer)

    # Show the retrieved chunks, so students can SEE what RAG found
    with st.expander("🔍 Chunks the AI read (the retrieval step)"):
        for number, chunk in enumerate(chunks, start=1):
            st.markdown(f"**Chunk {number}** — from `{chunk.metadata['source']}`")
            st.text(chunk.page_content)