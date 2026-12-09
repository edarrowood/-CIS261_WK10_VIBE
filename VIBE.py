# Elizabeth Arrowood
# CIS261
# WK10 VIBE Coding
# VIBE Usage:
# Used GitHub Copilot to assist with developing the program.
# Reviewed and tested the AI-generated code.
# Tested grade calculations, student searches, class statistics,
# file saving, file loading, and the ESC key exit feature.

"""Student Grade Calculator"""

import math
import sys
import termios
import tty


FILE_NAME = "student_grades.txt"


def calculate_grade(average):
    """Return a letter grade based on the student's average score."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def create_student(name, student_id, scores):
    """Create and return a student record with its calculated average and grade."""
    average = sum(scores) / len(scores)
    return {
        "name": name,
        "id": student_id,
        "test1": scores[0],
        "test2": scores[1],
        "test3": scores[2],
        "average": average,
        "grade": calculate_grade(average),
    }


def get_test_score(test_number):
    """Ask for one test score and validate that it is between 0 and 100."""
    while True:
        try:
            score = float(input(f"Enter test score {test_number} (0-100): "))
            if not math.isfinite(score) or not 0 <= score <= 100:
                print("Score must be a number between 0 and 100.")
                continue
            return score
        except ValueError:
            print("Please enter a numeric score.")


def add_student(students):
    """Collect student details and add a complete record to the list."""
    print("\nAdd New Student")
    while True:
        name = input("Enter student name: ").strip()
        if name and "|" not in name:
            break
        print("Name cannot be empty or contain the | character.")

    while True:
        student_id = input("Enter student ID: ").strip()
        if student_id and "|" not in student_id:
            break
        print("Student ID cannot be empty or contain the | character.")

    scores = [get_test_score(number) for number in range(1, 4)]
    students.append(create_student(name, student_id, scores))
    print(f"Student record added for {name}.")


def display_students(students):
    """Display every student record in a formatted table."""
    if not students:
        print("\nNo student records to display.")
        return

    print("\n{:<24} {:<14} {:>8} {:>8} {:>8} {:>9} {:>7}".format(
        "Name", "Student ID", "Test 1", "Test 2", "Test 3", "Average", "Grade"
    ))
    print("-" * 84)
    for student in students:
        print("{:<24} {:<14} {:>8.2f} {:>8.2f} {:>8.2f} {:>9.2f} {:>7}".format(
            student["name"][:24],
            student["id"][:14],
            student["test1"],
            student["test2"],
            student["test3"],
            student["average"],
            student["grade"],
        ))


def search_student(students):
    """Find and display student records whose names match without case sensitivity."""
    if not students:
        print("\nNo student records are available to search.")
        return

    search_name = input("\nEnter all or part of the student's name: ").strip()
    if not search_name:
        print("Please enter a name to search for.")
        return

    matches = [
        student for student in students
        if search_name.casefold() in student["name"].casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print(f"No students found matching '{search_name}'.")


def display_statistics(students):
    """Display the class high, low, and average scores plus grade counts."""
    if not students:
        print("\nNo student records are available for statistics.")
        return

    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(student["average"] for student in students) / len(students)
    grade_counts = {grade: 0 for grade in "ABCDF"}
    for student in students:
        grade_counts[student["grade"]] += 1

    print("\nClass Statistics")
    print(f"Highest average: {highest['average']:.2f} ({highest['name']})")
    print(f"Lowest average:  {lowest['average']:.2f} ({lowest['name']})")
    print(f"Class average:   {class_average:.2f}")
    print("Grade distribution:")
    for grade, count in grade_counts.items():
        print(f"  {grade}: {count}")


def save_students(students):
    """Save all student records in pipe-delimited format."""
    try:
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student['name']}|{student['id']}|"
                    f"{student['test1']:.2f}|{student['test2']:.2f}|"
                    f"{student['test3']:.2f}|{student['average']:.2f}|"
                    f"{student['grade']}\n"
                )
        print(f"Saved {len(students)} student record(s) to {FILE_NAME}.")
        return True
    except OSError as error:
        print(f"Error saving records to {FILE_NAME}: {error}")
        return False


def load_students():
    """Load student records from disk, skipping and reporting malformed lines."""
    students = []
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue
                try:
                    name, student_id = fields[0], fields[1]
                    scores = [float(value) for value in fields[2:5]]
                    if (
                        not name
                        or not student_id
                        or any("|" in value for value in (name, student_id))
                        or any(not math.isfinite(score) or not 0 <= score <= 100
                               for score in scores)
                    ):
                        raise ValueError
                except ValueError:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue

                students.append(create_student(name, student_id, scores))
    except FileNotFoundError:
        print(f"No saved records found. A new {FILE_NAME} will be created on save.")
    except OSError as error:
        print(f"Error loading records from {FILE_NAME}: {error}")
    else:
        print(f"Loaded {len(students)} student record(s) from {FILE_NAME}.")
    return students


def get_menu_choice():
    """Read a menu choice and recognize Escape immediately in a Linux terminal."""
    if not sys.stdin.isatty():
        return input("\nSelect an option (1-5, or ESC to save and exit): ").strip()

    print("\nSelect an option (1-5, or press ESC to save and exit): ", end="", flush=True)
    file_descriptor = sys.stdin.fileno()
    previous_settings = termios.tcgetattr(file_descriptor)
    choice = ""
    try:
        tty.setraw(file_descriptor)
        while True:
            character = sys.stdin.read(1)
            if character == "\x1b":
                print()
                return "ESC"
            if character in ("\r", "\n"):
                print()
                return choice.strip()
            if character in ("\x7f", "\b"):
                if choice:
                    choice = choice[:-1]
                    sys.stdout.write("\b \b")
                    sys.stdout.flush()
                continue
            if character == "\x03":
                raise KeyboardInterrupt
            if character.isprintable():
                choice += character
                sys.stdout.write(character)
                sys.stdout.flush()
    finally:
        termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)


def main():
    """Load records, run the menu, and save before exiting."""
    students = load_students()
    while True:
        print("\nStudent Grade Calculator")
        print("1. Add New Student")
        print("2. Display All Students")
        print("3. Search Student by Name")
        print("4. View Class Statistics")
        print("5. Save and Exit")

        choice = get_menu_choice()
        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            search_student(students)
        elif choice == "4":
            display_statistics(students)
        elif choice in ("5", "ESC"):
            if save_students(students):
                print("Goodbye!")
                break
        else:
            print("Invalid selection. Please choose an option from 1 to 5.")


if __name__ == "__main__":
    main()
