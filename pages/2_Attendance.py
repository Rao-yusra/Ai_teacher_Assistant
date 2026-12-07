from datetime import date

import streamlit as st

import attendance_service
import config
from database import create_tables

st.set_page_config(page_title="Attendance", page_icon="✅", layout="centered")
create_tables()
# Har page ke upar ye paste kar do - bas!
# Paste this below st.set_page_config
# Change only these 3 lines for each page
PAGE_ICON = "✅"
PAGE_TITLE = "Attendance"
PAGE_DESC = "Mark daily attendance and check who is regular and who needs attention."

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
/* 4. Tabs - White background with Navy text */
button[data-baseweb="tab"] {
    background-color: #FFFFFF !important;
    color: #14115E !important;
    border-radius: 10px 10px 0px 0px !important;
    font-weight: 600 !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    background-color: #14115E !important;
    color: #FFFFFF !important;
}
/* 5. Save Button - Navy background with White text */
div.stButton > button {
    background-color: #14115E !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    width: 100% !important;
}
div.stButton > button:hover {
    background-color: #2A2580 !important;
    color: #FFFFFF !important;
}
div.stButton > button p,
div.stButton > button span {
    color: #FFFFFF !important;
}
/* 6. Table / Data Editor - White card */
[data-testid="stDataFrame"], [data-testid="stDataEditor"] {
    background-color: #FFFFFF !important;
    border-radius: 12px !important;
    padding: 10px !important;
}
/* 7. Success Message - Green background with White text */
div[data-testid="stAlertSuccess"] {
    background-color: #2ECC71 !important;
    color: #FFFFFF !important;
}
div[data-testid="stAlertSuccess"] * {
    color: #FFFFFF !important;
}
/* 8. Warning Message - Red background with White text (Low attendance) */
div[data-testid="stAlertWarning"] {
    background-color: #E74C3C !important;
    color: #FFFFFF !important;
}
div[data-testid="stAlertWarning"] * {
    color: #FFFFFF !important;
}
/* 9. Info Message - Gold background with Navy text */
div[data-testid="stAlertInfo"] {
    background-color: #FFC107 !important;
    color: #14115E !important;
}
div[data-testid="stAlertInfo"] * {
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

#st.title("✅ Attendance")

tab_mark, tab_report = st.tabs(["✏️ Mark attendance", "📊 Report"])

# ---------- 1. Mark Attendance ---------------------------------------------
with tab_mark:
    # Label above the date picker
    st.markdown("<p style='font-weight:700; color:#B7950B !important;'>📅 Select date to mark attendance</p>", unsafe_allow_html=True)
    selected_date = st.date_input("Date", value=date.today()).isoformat()
    sheet = attendance_service.get_attendance_by_date(selected_date)

    if sheet.empty:
        st.info("No students yet. Add students first.")
    else:
        # Legend for attendance statuses
        st.markdown(
            "<p><span style='background:#2ECC71; color:white !important; padding:4px 10px; border-radius:20px; font-weight:700;'>● Present</span> &nbsp; "
            "<span style='background:#E74C3C; color:white !important; padding:4px 10px; border-radius:20px; font-weight:700;'>● Absent</span> &nbsp; "
            "<span style='background:#F39C12; color:white !important; padding:4px 10px; border-radius:20px; font-weight:700;'>● Leave</span></p>",
            unsafe_allow_html=True
        )

        # Students not marked yet start as "Present" to save teacher time
        sheet["status"] = sheet["status"].replace("Not marked", "Present")

        # Data editor - a table the teacher can edit, like Excel
        edited = st.data_editor(
            sheet,
            hide_index=True,
            disabled=["roll_no", "name"],  # Only the status column can be changed
            column_config={
                "status": st.column_config.SelectboxColumn(
                    "Status", options=config.ATTENDANCE_STATUSES, required=True
                )
            },
            key=f"sheet_{selected_date}",
        )

        if st.button("Save attendance", type="primary"):
            statuses = dict(zip(edited["roll_no"], edited["status"]))
            attendance_service.mark_class_attendance(statuses, selected_date)
            st.success(f"Attendance saved for {selected_date}.")

# ---------- 2. Report -------------------------------------------------------
with tab_report:
    summary = attendance_service.get_attendance_summary()
    if summary.empty:
        st.info("No students yet.")
    else:
        st.markdown("<h4 style='color:#14115E;'>📊 Attendance Summary</h4>", unsafe_allow_html=True)
        st.dataframe(summary, hide_index=True)
        st.bar_chart(summary.set_index("name")["attendance_%"])

        low = summary[(summary["total_days"] > 0) & (summary["attendance_%"] < config.LOW_ATTENDANCE_LIMIT)]
        if not low.empty:
            st.warning(
                f"Below {config.LOW_ATTENDANCE_LIMIT}% attendance: " + ", ".join(low["name"])
            )