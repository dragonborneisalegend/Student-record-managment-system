"""
Student Academic Record Management System (Streamlit version)
Run locally:  streamlit run app.py
Data is stored in students.json
"""

import json
import os

import streamlit as st

DATA_FILE = "students.json"
PASS_MARK = 33


# ---------------- Data handling ----------------
def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def calculate_result(marks):
    if not marks:
        return 0, 0.0, "-", "No marks"
    total = sum(marks.values())
    percentage = round(total / len(marks), 2)
    if not all(m >= PASS_MARK for m in marks.values()):
        return total, percentage, "F", "FAIL"
    if percentage >= 90:
        grade = "A+"
    elif percentage >= 80:
        grade = "A"
    elif percentage >= 70:
        grade = "B"
    elif percentage >= 60:
        grade = "C"
    elif percentage >= 50:
        grade = "D"
    else:
        grade = "E"
    return total, percentage, grade, "PASS"


def report_text(roll, s):
    total, perc, grade, result = calculate_result(s["marks"])
    lines = [
        "STUDENT REPORT CARD",
        "=" * 40,
        f"Roll No : {roll}",
        f"Name    : {s['name']}",
        f"Class   : {s['class']}",
        f"Email   : {s.get('email') or '-'}",
        "-" * 40,
    ]
    for sub, m in s["marks"].items():
        lines.append(f"{sub:<25}{m:>5}")
    lines += ["-" * 40, f"Total      : {total}", f"Percentage : {perc}%",
              f"Grade      : {grade}", f"Result     : {result}"]
    return "\n".join(lines)


def student_label(data, roll):
    return f"{roll} - {data[roll]['name']}"


# ---------------- Pages ----------------
def page_view_all(data):
    st.subheader("All Students")
    if not data:
        st.info("No students yet. Add one from the sidebar.")
        return
    rows = []
    for roll, s in sorted(data.items()):
        total, perc, grade, result = calculate_result(s["marks"])
        rows.append({"Roll": roll, "Name": s["name"], "Class": s["class"],
                     "Total": total, "Percentage": perc, "Grade": grade, "Result": result})
    st.dataframe(rows, use_container_width=True, hide_index=True)


def page_add_student(data):
    st.subheader("Add New Student")
    with st.form("add_student", clear_on_submit=True):
        roll = st.text_input("Roll number").strip()
        name = st.text_input("Name").strip()
        cls = st.text_input("Class (e.g. 10-A)").strip()
        email = st.text_input("Email (optional)").strip()
        submitted = st.form_submit_button("Add student")
    if submitted:
        if not roll or not name or not cls:
            st.error("Roll number, name and class are required.")
        elif roll in data:
            st.error("A student with this roll number already exists.")
        else:
            data[roll] = {"name": name, "class": cls, "email": email, "marks": {}}
            save_data(data)
            st.success(f"Student '{name}' added.")


def pick_student(data, key):
    if not data:
        st.info("No students yet. Add one first.")
        return None
    return st.selectbox("Select student", sorted(data.keys()),
                        format_func=lambda r: student_label(data, r), key=key)


def page_report_card(data):
    st.subheader("Report Card")
    roll = pick_student(data, "report_pick")
    if roll is None:
        return
    s = data[roll]
    total, perc, grade, result = calculate_result(s["marks"])
    st.write(f"**{s['name']}** | Class {s['class']} | {s.get('email') or 'no email'}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total", total)
    c2.metric("Percentage", f"{perc}%")
    c3.metric("Grade", grade)
    c4.metric("Result", result)
    if s["marks"]:
        st.dataframe([{"Subject": k, "Marks": v} for k, v in s["marks"].items()],
                     use_container_width=True, hide_index=True)
    else:
        st.info("No marks added yet.")
    st.download_button("Download report card", report_text(roll, s),
                       file_name=f"report_{roll}.txt")


def page_update_student(data):
    st.subheader("Update Student")
    roll = pick_student(data, "update_pick")
    if roll is None:
        return
    s = data[roll]
    with st.form(f"update_{roll}"):
        name = st.text_input("Name", s["name"]).strip()
        cls = st.text_input("Class", s["class"]).strip()
        email = st.text_input("Email", s.get("email", "")).strip()
        submitted = st.form_submit_button("Save changes")
    if submitted:
        if not name or not cls:
            st.error("Name and class cannot be empty.")
        else:
            s.update({"name": name, "class": cls, "email": email})
            save_data(data)
            st.success("Student updated.")


def page_marks(data):
    st.subheader("Add / Update Marks")
    roll = pick_student(data, "marks_pick")
    if roll is None:
        return
    s = data[roll]
    with st.form(f"marks_{roll}", clear_on_submit=True):
        subject = st.text_input("Subject name").strip()
        marks = st.number_input("Marks (0-100)", min_value=0, max_value=100, value=0, step=1)
        submitted = st.form_submit_button("Save marks")
    if submitted:
        if not subject:
            st.error("Enter a subject name.")
        else:
            s["marks"][subject.title()] = int(marks)
            save_data(data)
            st.success(f"Saved {subject.title()}: {int(marks)}")
    if s["marks"]:
        st.write("Current marks")
        st.dataframe([{"Subject": k, "Marks": v} for k, v in s["marks"].items()],
                     use_container_width=True, hide_index=True)
        rm = st.selectbox("Remove a subject", ["-"] + list(s["marks"].keys()))
        if rm != "-" and st.button("Remove subject"):
            del s["marks"][rm]
            save_data(data)
            st.success(f"Removed {rm}. Refresh the page to update the table.")


def page_delete(data):
    st.subheader("Delete Student")
    roll = pick_student(data, "delete_pick")
    if roll is None:
        return
    confirm = st.checkbox(f"Yes, delete {data[roll]['name']}")
    if st.button("Delete", type="primary", disabled=not confirm):
        del data[roll]
        save_data(data)
        st.success("Record deleted. Pick another page or refresh to update the list.")


def page_stats(data):
    st.subheader("Class Statistics")
    results = {r: calculate_result(s["marks"]) for r, s in data.items() if s["marks"]}
    if not results:
        st.info("No marks available yet.")
        return
    topper = max(results, key=lambda r: results[r][1])
    passed = sum(1 for v in results.values() if v[3] == "PASS")
    avg = sum(v[1] for v in results.values()) / len(results)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Students with marks", len(results))
    c2.metric("Passed", passed)
    c3.metric("Failed", len(results) - passed)
    c4.metric("Class average", f"{avg:.2f}%")
    st.success(f"Topper: {data[topper]['name']} (Roll {topper}) with {results[topper][1]}%")
    st.bar_chart({data[r]["name"]: v[1] for r, v in results.items()})


# ---------------- Main ----------------
def main():
    st.set_page_config(page_title="Student Academic Record", page_icon="🎓", layout="wide")
    st.title("🎓 Student Academic Record System")
    data = load_data()

    pages = {
        "View all students": page_view_all,
        "Add student": page_add_student,
        "Report card": page_report_card,
        "Update student": page_update_student,
        "Add / update marks": page_marks,
        "Delete student": page_delete,
        "Class statistics": page_stats,
    }
    choice = st.sidebar.radio("Menu", list(pages.keys()))
    pages[choice](data)


main()
