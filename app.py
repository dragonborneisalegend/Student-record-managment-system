"""
Student Academic Record Management System
-----------------------------------------
Single-file Python project (no external libraries needed).
Data is stored in a JSON file: students.json

Features:
  1. Add student
  2. View all students
  3. Search student by roll number
  4. Update student details
  5. Add / update marks for a subject
  6. View report card (total, percentage, grade, result)
  7. Delete student
  8. Class topper & statistics
  9. Export report card to a text file
"""

import json
import os

DATA_FILE = "students.json"
PASS_MARK = 33  # minimum marks required in each subject


# ---------------------------------------------------------------
# File handling
# ---------------------------------------------------------------
def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        print("Warning: data file unreadable. Starting with empty records.")
        return {}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


# ---------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------
def get_int(prompt, low=None, high=None):
    while True:
        try:
            value = int(input(prompt).strip())
            if (low is not None and value < low) or (high is not None and value > high):
                print(f"  Enter a number between {low} and {high}.")
                continue
            return value
        except ValueError:
            print("  Invalid number, try again.")


def get_text(prompt, allow_empty=False):
    while True:
        value = input(prompt).strip()
        if value or allow_empty:
            return value
        print("  This field cannot be empty.")


def calculate_result(marks):
    """Return total, percentage, grade, result for a marks dict."""
    if not marks:
        return 0, 0.0, "-", "No marks"
    total = sum(marks.values())
    percentage = total / len(marks)  # each subject out of 100
    passed = all(m >= PASS_MARK for m in marks.values())

    if not passed:
        grade, result = "F", "FAIL"
    else:
        result = "PASS"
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
    return total, round(percentage, 2), grade, result


def build_report(roll, s):
    total, perc, grade, result = calculate_result(s["marks"])
    lines = []
    lines.append("=" * 46)
    lines.append("            STUDENT REPORT CARD")
    lines.append("=" * 46)
    lines.append(f"Roll No   : {roll}")
    lines.append(f"Name      : {s['name']}")
    lines.append(f"Class     : {s['class']}")
    lines.append(f"Email     : {s.get('email', '-')}")
    lines.append("-" * 46)
    lines.append(f"{'Subject':<25}{'Marks (/100)':>15}")
    lines.append("-" * 46)
    if s["marks"]:
        for sub, m in s["marks"].items():
            lines.append(f"{sub:<25}{m:>15}")
    else:
        lines.append("No marks added yet.")
    lines.append("-" * 46)
    lines.append(f"Total      : {total}")
    lines.append(f"Percentage : {perc}%")
    lines.append(f"Grade      : {grade}")
    lines.append(f"Result     : {result}")
    lines.append("=" * 46)
    return "\n".join(lines)


# ---------------------------------------------------------------
# Menu operations
# ---------------------------------------------------------------
def add_student(data):
    print("\n--- Add New Student ---")
    roll = get_text("Roll number: ")
    if roll in data:
        print("A student with this roll number already exists.")
        return
    name = get_text("Name: ")
    cls = get_text("Class (e.g. 10-A): ")
    email = get_text("Email (optional): ", allow_empty=True)
    data[roll] = {"name": name, "class": cls, "email": email, "marks": {}}
    save_data(data)
    print(f"Student '{name}' added successfully.")


def view_all(data):
    print("\n--- All Students ---")
    if not data:
        print("No records found.")
        return
    print(f"{'Roll':<10}{'Name':<22}{'Class':<10}{'Total':>7}{'%':>8}{'Grade':>7}{'Result':>8}")
    print("-" * 72)
    for roll, s in sorted(data.items()):
        total, perc, grade, result = calculate_result(s["marks"])
        print(f"{roll:<10}{s['name']:<22}{s['class']:<10}{total:>7}{perc:>8}{grade:>7}{result:>8}")


def search_student(data):
    print("\n--- Search Student ---")
    roll = get_text("Enter roll number: ")
    if roll in data:
        print(build_report(roll, data[roll]))
    else:
        print("Student not found.")


def update_student(data):
    print("\n--- Update Student ---")
    roll = get_text("Enter roll number: ")
    if roll not in data:
        print("Student not found.")
        return
    s = data[roll]
    print("Leave blank to keep the current value.")
    name = input(f"Name [{s['name']}]: ").strip()
    cls = input(f"Class [{s['class']}]: ").strip()
    email = input(f"Email [{s.get('email', '')}]: ").strip()
    if name:
        s["name"] = name
    if cls:
        s["class"] = cls
    if email:
        s["email"] = email
    save_data(data)
    print("Student updated.")


def add_marks(data):
    print("\n--- Add / Update Marks ---")
    roll = get_text("Enter roll number: ")
    if roll not in data:
        print("Student not found.")
        return
    while True:
        subject = get_text("Subject name (or type 'done' to finish): ")
        if subject.lower() == "done":
            break
        marks = get_int(f"Marks in {subject} (0-100): ", 0, 100)
        data[roll]["marks"][subject.title()] = marks
        print(f"  Saved {subject.title()}: {marks}")
    save_data(data)
    print("Marks saved.")


def report_card(data):
    print("\n--- Report Card ---")
    roll = get_text("Enter roll number: ")
    if roll not in data:
        print("Student not found.")
        return
    print(build_report(roll, data[roll]))


def delete_student(data):
    print("\n--- Delete Student ---")
    roll = get_text("Enter roll number: ")
    if roll not in data:
        print("Student not found.")
        return
    confirm = input(f"Delete {data[roll]['name']}? (y/n): ").strip().lower()
    if confirm == "y":
        del data[roll]
        save_data(data)
        print("Record deleted.")
    else:
        print("Cancelled.")


def statistics(data):
    print("\n--- Class Statistics ---")
    scored = {r: s for r, s in data.items() if s["marks"]}
    if not scored:
        print("No marks available yet.")
        return
    results = {r: calculate_result(s["marks"]) for r, s in scored.items()}
    topper_roll = max(results, key=lambda r: results[r][1])
    avg = sum(v[1] for v in results.values()) / len(results)
    passed = sum(1 for v in results.values() if v[3] == "PASS")

    print(f"Total students with marks : {len(results)}")
    print(f"Passed                    : {passed}")
    print(f"Failed                    : {len(results) - passed}")
    print(f"Class average             : {avg:.2f}%")
    print(f"Topper                    : {data[topper_roll]['name']} "
          f"(Roll {topper_roll}) - {results[topper_roll][1]}%")


def export_report(data):
    print("\n--- Export Report Card ---")
    roll = get_text("Enter roll number: ")
    if roll not in data:
        print("Student not found.")
        return
    filename = f"report_{roll}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(build_report(roll, data[roll]))
    print(f"Report saved to {filename}")


# ---------------------------------------------------------------
# Main program
# ---------------------------------------------------------------
def main():
    data = load_data()
    menu = {
        "1": ("Add student", add_student),
        "2": ("View all students", view_all),
        "3": ("Search student", search_student),
        "4": ("Update student details", update_student),
        "5": ("Add / update marks", add_marks),
        "6": ("View report card", report_card),
        "7": ("Delete student", delete_student),
        "8": ("Class statistics & topper", statistics),
        "9": ("Export report card to file", export_report),
        "0": ("Exit", None),
    }

    while True:
        print("\n" + "=" * 40)
        print("  STUDENT ACADEMIC RECORD SYSTEM")
        print("=" * 40)
        for key, (label, _) in menu.items():
            print(f" {key}. {label}")
        choice = input("Enter your choice: ").strip()

        if choice == "0":
            print("Goodbye!")
            break
        elif choice in menu:
            menu[choice][1](data)
        else:
            print("Invalid choice, please try again.")


if __name__ == "__main__":
    main()