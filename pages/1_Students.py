
import sqlite3

import streamlit as st

import student_service
from database import create_tables

st.set_page_config(page_title="Students", page_icon="👩‍🎓")
create_tables()
# Paste this below st.set_page_config
# Change only these 3 lines for each page
PAGE_ICON = "👩‍🎓"
PAGE_TITLE = "Students"
PAGE_DESC = "Manage your class, add students, import CSV and track marks in one place."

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


# ---------- UI ONLY - Blue Palette ----------
st.markdown("""
<style>
.stApp { background-color: #DFF3FA; }
h1, h2, h3 { color: #14115E !important; }
p, label, span { color: #14115E; }

/* Tabs */
button[data-baseweb="tab"] { color: #137AB4 !important; font-weight: bold !important; }
button[data-baseweb="tab"][aria-selected="true"] {
    color: white !important;
    background-color: #14115E !important;
    border-radius: 20px 20px 0px 0px !important;
}

/* Buttons - Save / Delete / Import */
div.stButton > button {
    background-color: #14115E !important;
    color: white !important;
    border-radius: 50px !important;
    border: none !important;
    font-weight: bold !important;
}
div.stButton > button:hover { background-color: #00A9C6 !important; color: white !important; }
div.stButton > button p,
div.stButton > button span {
    color: white !important;
}

/* Form Submit Button - Save student / Save marks - Text White */
button[kind="secondaryFormSubmit"], button[kind="primaryFormSubmit"] {
    background-color: #14115E !important;
    color: white !important;
    border-radius: 50px !important;
}
button[kind="secondaryFormSubmit"] p,
button[kind="secondaryFormSubmit"] span,
button[kind="primaryFormSubmit"] p,
button[kind="primaryFormSubmit"] span {
    color: white !important;
}

/* Inputs - Roll no, Name, etc */
input, textarea, select {
    border: 2px solid #A9DDF0 !important;
    border-radius: 12px !important;
}
div[data-baseweb="select"] > div { border: 2px solid #A9DDF0 !important; border-radius: 12px !important; }

/* Table */
[data-testid="stDataFrame"] { background-color: white !important; border-radius: 15px !important; }

/* File Uploader */
[data-testid="stFileUploader"] { background-color: white !important; border-radius: 15px !important; border: 2px dashed #00A9C6 !important; }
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

#st.title("👩‍🎓 Students")

tab_list, tab_add, tab_import, tab_results = st.tabs(
    ["📋 All students", "➕ Add student", "📥 Import CSV", "📝 Marks"]
)

# ---------- 1. List all students -------------------------------------------
with tab_list:
    students = student_service.get_all_students()
    if students.empty:
        st.info("No students yet. Add one or import a CSV.")
    else:
        st.dataframe(students, hide_index=True)
        
        to_delete = st.selectbox("Delete a student", [""] + students["roll_no"].tolist())
        if to_delete and st.button("Delete", type="primary"):
            student_service.delete_student(to_delete)
            st.success(f"Deleted {to_delete}")
            st.rerun()

# ---------- 2. Add one student ---------------------------------------------
with tab_add:
    with st.form("add_student", clear_on_submit=True):
        roll_no = st.text_input("Roll number", placeholder="R009")
        name = st.text_input("Full name")
        class_name = st.text_input("Class", value="Grade 8-A")
        email = st.text_input("Email (optional)")

        if st.form_submit_button("Save student"):
            if not roll_no.strip() or not name.strip():
                st.error("Roll number and name are required.")
            else:
                try:
                    student_service.add_student(roll_no, name, class_name, email)
                    st.success(f"Added {name}")
                except sqlite3.IntegrityError:  # PRIMARY KEY stops duplicates
                    st.error(f"Roll number {roll_no} already exists.")

# ---------- 3. Import many students from a CSV -----------------------------
with tab_import:
    st.write("The CSV needs these columns: `roll_no, name, class_name, email`")
    csv_file = st.file_uploader("Upload CSV", type="csv")

    if csv_file and st.button("Import"):
        try:
            added = student_service.import_students_from_csv(csv_file)
            st.success(f"Imported {added} new students.")
        except ValueError as error:
            st.error(str(error))

# ---------- 4. Marks --------------------------------------------------------
with tab_results:
    students = student_service.get_all_students()
    if students.empty:
        st.info("Add students first.")
    else:
        with st.form("add_result", clear_on_submit=True):
            col1, col2, col3, col4 = st.columns(4)
            student = col1.selectbox("Student", students["roll_no"] + " - " + students["name"])
            subject = col2.text_input("Subject", value="Math")
            marks = col3.number_input("Marks", min_value=0.0, value=50.0)
            total = col4.number_input("Total marks", min_value=1.0, value=100.0)

            if st.form_submit_button("Save marks"):
                if marks > total:
                    st.error("Marks cannot be more than total marks.")
                else:
                    roll_no = student.split(" - ")[0]  # "R001 - Ali Raza" -> "R001"
                    student_service.add_result(roll_no, subject, marks, total)
                    st.success("Saved.")

        results = student_service.get_results()
        if not results.empty:
            st.dataframe(results, hide_index=True)
            st.write("**Average percentage of each student**")
            st.bar_chart(results.groupby("name")["percentage"].mean())

            # ---------- Delete one result ----------
            st.write("**Delete a result**")
            to_delete_result = st.selectbox(
                "Select result to delete",
                [""] + (results["roll_no"] + " - " + results["name"] + " - " + results["subject"]).tolist(),
                key="delete_result_select",
            )
            if to_delete_result and st.button("Delete result", type="primary"):
                del_roll_no = to_delete_result.split(" - ")[0]
                del_subject = to_delete_result.split(" - ")[-1]
                student_service.delete_result(del_roll_no, del_subject)
                st.success(f"Deleted {del_subject} result for {del_roll_no}")
                st.rerun()