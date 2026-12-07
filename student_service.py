# """
# student_service.py — student records and marks
# -----------------------------------------------
# Plain Python functions that read and write the database.
# The Streamlit pages call these functions. (In Phase 3 the AI agent
# will call the SAME functions, so we write them once and reuse them.)
# """

# import pandas as pd

# from database import get_connection


# # ---------- Students --------------------------------------------------------
# def add_student(roll_no, name, class_name, email=""):
#     with get_connection() as conn:
#         conn.execute(
#             "INSERT INTO students (roll_no, name, class_name, email) VALUES (?, ?, ?, ?)",
#             (roll_no.strip(), name.strip(), class_name.strip(), email.strip()),
#         )


# def delete_student(roll_no):
#     with get_connection() as conn:
#         conn.execute("DELETE FROM students WHERE roll_no = ?", (roll_no,))


# def get_all_students():
#     """Return all students as a table (pandas DataFrame)."""
#     with get_connection() as conn:
#         return pd.read_sql_query("SELECT * FROM students ORDER BY roll_no", conn)


# def find_student(roll_no):
#     """Return one student as a dictionary, or None if not found."""
#     with get_connection() as conn:
#         row = conn.execute("SELECT * FROM students WHERE roll_no = ?", (roll_no,)).fetchone()
#     return dict(row) if row else None


# def import_students_from_csv(csv_file):
#     """CSV columns: roll_no, name, class_name, email. Returns how many were added."""
#     df = pd.read_csv(csv_file, dtype=str).fillna("")

#     needed = {"roll_no", "name", "class_name"}
#     if not needed.issubset(df.columns):
#         raise ValueError(f"The CSV must have these columns: {', '.join(sorted(needed))}")

#     added = 0
#     for _, row in df.iterrows():
#         if find_student(row["roll_no"]) is None:  # skip students we already have
#             add_student(row["roll_no"], row["name"], row["class_name"], row.get("email", ""))
#             added += 1
#     return added


# # ---------- Results (marks) -------------------------------------------------
# def add_result(roll_no, subject, marks, total_marks=100):
#     with get_connection() as conn:
#         conn.execute(
#             "INSERT INTO results (roll_no, subject, marks, total_marks) VALUES (?, ?, ?, ?)",
#             (roll_no, subject.strip(), marks, total_marks),
#         )


# def get_results(roll_no=None):
#     """All results, or only one student's results. Includes a percentage column."""
#     query = """
#         SELECT r.roll_no, s.name, r.subject, r.marks, r.total_marks,
#                ROUND(r.marks * 100.0 / r.total_marks, 1) AS percentage
#         FROM results r
#         JOIN students s ON s.roll_no = r.roll_no
#     """
#     params = ()
#     if roll_no:
#         query += " WHERE r.roll_no = ?"
#         params = (roll_no,)
#     query += " ORDER BY r.roll_no, r.subject"

#     with get_connection() as conn:
#         return pd.read_sql_query(query, conn, params=params)





#===================================================================================
"""
student_service.py — student records and marks

Plain Python functions that read and write the database.
The Streamlit pages call these functions. (In Phase 3 the AI agent
will call the SAME functions, so we write them once and reuse them.)
"""

import pandas as pd

from database import get_connection

# ---------- Students --------------------------------------------------------
def add_student(roll_no, name, class_name, email=""):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO students (roll_no, name, class_name, email) VALUES (?, ?, ?, ?)",
            (roll_no.strip(), name.strip(), class_name.strip(), email.strip()),
        )

def delete_student(roll_no):
    with get_connection() as conn:
        conn.execute("DELETE FROM students WHERE roll_no = ?", (roll_no,))

def get_all_students():
    """Return all students as a table (pandas DataFrame)."""
    with get_connection() as conn:
        return pd.read_sql_query("SELECT * FROM students ORDER BY roll_no", conn)

def find_student(roll_no):
    """Return one student as a dictionary, or None if not found."""
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM students WHERE roll_no = ?", (roll_no,)).fetchone()
    return dict(row) if row else None

def import_students_from_csv(csv_file):
    """CSV columns: roll_no, name, class_name, email. Returns how many were added."""
    df = pd.read_csv(csv_file, dtype=str).fillna("")

    needed = {"roll_no", "name", "class_name"}
    if not needed.issubset(df.columns):
        raise ValueError(f"The CSV must have these columns: {', '.join(sorted(needed))}")

    added = 0
    for _, row in df.iterrows():
        if find_student(row["roll_no"]) is None:  # skip students we already have
            add_student(row["roll_no"], row["name"], row["class_name"], row.get("email", ""))
            added += 1
    return added

# ---------- Results (marks) -------------------------------------------------
def add_result(roll_no, subject, marks, total_marks=100):
    # Same student + same subject dobara aaye to nayi row na bane
    # LOWER + TRIM is liye taake "Math", "math", "Math " sab ek hi samjhe jayen
    subject = subject.strip()
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM results WHERE roll_no = ? AND LOWER(TRIM(subject)) = LOWER(?)",
            (roll_no, subject),
        )
        conn.execute(
            "INSERT INTO results (roll_no, subject, marks, total_marks) VALUES (?, ?, ?, ?)",
            (roll_no, subject, marks, total_marks),
        )

def delete_result(roll_no, subject):
    """Delete one result row - e.g. delete_result('R001', 'Math')"""
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM results WHERE roll_no = ? AND LOWER(TRIM(subject)) = LOWER(?)",
            (roll_no, subject.strip()),
        )

def cleanup_duplicate_results():
    """Purani duplicate rows ek dafa saaf karne ke liye - har student+subject ki sirf 1 nayi wali row rakhega"""
    with get_connection() as conn:
        conn.execute("""
            DELETE FROM results WHERE rowid NOT IN (
                SELECT MAX(rowid) FROM results
                GROUP BY roll_no, LOWER(TRIM(subject))
            )
        """)
        # Saare subjects ko saaf-suthra kar do - "Math ", "math" -> "Math"
        conn.execute("UPDATE results SET subject = TRIM(subject)")

def get_results(roll_no=None):
    """All results, or only one student's results. Includes a percentage column."""
    query = """
        SELECT r.roll_no, s.name, r.subject, r.marks, r.total_marks,
               ROUND(r.marks * 100.0 / r.total_marks, 1) AS percentage
        FROM results r
        JOIN students s ON s.roll_no = r.roll_no
    """
    params = ()
    if roll_no:
        query += " WHERE r.roll_no = ?"
        params = (roll_no,)
    query += " ORDER BY r.roll_no, r.subject"

    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)