#Alexis Fullard
#CIS261
#WK10 VIBE Coding

import sys


DATA_FILE = "student_grades.txt"
STUDENT_FIELDS = ("name", "id", "test1", "test2", "test3", "average", "grade")


def calculate_grade(average):
    """Return a letter grade for an average score."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def get_student_name(prompt):
    """Read a non-empty name that can be stored in the pipe-delimited file."""
    while True:
        name = input(prompt).strip()
        if not name:
            print("Name cannot be empty.")
        elif "|" in name:
            print("Name cannot contain the | character.")
        else:
            return name


def get_test_score(test_number):
    """Read and validate a test score between 0 and 100."""
    while True:
        try:
            score = float(input(f"Enter Test {test_number} score (0-100): "))
        except ValueError:
            print("Please enter a valid number.")
            continue

        if 0 <= score <= 100:
            return score
        print("Score must be between 0 and 100.")


def add_student(students):
    """Prompt for a student's information and add the calculated record."""
    name = get_student_name("Enter student name: ")
    student_id = input("Enter student ID: ").strip()
    while not student_id or "|" in student_id:
        if not student_id:
            print("Student ID cannot be empty.")
        else:
            print("Student ID cannot contain the | character.")
        student_id = input("Enter student ID: ").strip()

    scores = [get_test_score(number) for number in range(1, 4)]
    average = sum(scores) / len(scores)
    students.append(
        {
            "name": name,
            "id": student_id,
            "test1": scores[0],
            "test2": scores[1],
            "test3": scores[2],
            "average": average,
            "grade": calculate_grade(average),
        }
    )
    print(f"Added {name} with an average of {average:.2f} ({calculate_grade(average)}).")


def display_students(students):
    """Display student records as a formatted table."""
    if not students:
        print("There are no student records to display.")
        return

    headers = ("Name", "Student ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    widths = (20, 12, 8, 8, 8, 8, 6)
    print(" | ".join(f"{header:<{width}}" for header, width in zip(headers, widths)))
    print("-+-".join("-" * width for width in widths))
    for student in students:
        values = (
            student["name"],
            student["id"],
            f'{student["test1"]:.2f}',
            f'{student["test2"]:.2f}',
            f'{student["test3"]:.2f}',
            f'{student["average"]:.2f}',
            student["grade"],
        )
        print(" | ".join(f"{value:<{width}}" for value, width in zip(values, widths)))


def display_class_statistics(students):
    """Display the highest, lowest, and overall class average."""
    if not students:
        print("There are no student records for class statistics.")
        return

    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(student["average"] for student in students) / len(students)
    print(f"Highest average: {highest['average']:.2f} ({highest['name']})")
    print(f"Lowest average:  {lowest['average']:.2f} ({lowest['name']})")
    print(f"Class average:   {class_average:.2f}")

    grade_counts = {grade: 0 for grade in ("A", "B", "C", "D", "F")}
    for student in students:
        grade_counts[student["grade"]] += 1
    print("Grade distribution:")
    for grade, count in grade_counts.items():
        percentage = count / len(students) * 100
        print(f"  {grade}: {count} student(s) ({percentage:.1f}%)")


def search_student(students):
    """Find and display students whose names contain the search text."""
    if not students:
        print("There are no student records to search.")
        return

    query = get_student_name("Enter a name to search for: ").casefold()
    matches = [
        student for student in students if query in student["name"].casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print(f"No students found matching '{query}'.")


def save_students(students):
    """Save all student records using the required pipe-delimited format."""
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as data_file:
            for student in students:
                values = (
                    student["name"],
                    student["id"],
                    f'{student["test1"]:.2f}',
                    f'{student["test2"]:.2f}',
                    f'{student["test3"]:.2f}',
                    f'{student["average"]:.2f}',
                    student["grade"],
                )
                data_file.write("|".join(values) + "\n")
    except OSError as error:
        print(f"Could not save student records: {error}")
        return False

    print(f"Saved {len(students)} student record(s) to {DATA_FILE}.")
    return True


def load_students():
    """Load valid student records from disk, reporting malformed lines."""
    students = []
    try:
        data_file = open(DATA_FILE, "r", encoding="utf-8")
    except FileNotFoundError:
        print(f"No saved records found; a new {DATA_FILE} will be created.")
        return students
    except OSError as error:
        print(f"Could not load student records: {error}")
        return students

    with data_file:
        for line_number, line in enumerate(data_file, start=1):
            values = line.rstrip("\r\n").split("|")
            if len(values) != len(STUDENT_FIELDS):
                print(f"Skipping malformed record on line {line_number}.")
                continue

            name, student_id = values[:2]
            try:
                scores = [float(value) for value in values[2:5]]
            except ValueError:
                print(f"Skipping invalid scores on line {line_number}.")
                continue

            if (
                not name
                or not student_id
                or any(not 0 <= score <= 100 for score in scores)
            ):
                print(f"Skipping invalid student data on line {line_number}.")
                continue

            average = sum(scores) / len(scores)
            students.append(
                {
                    "name": name,
                    "id": student_id,
                    "test1": scores[0],
                    "test2": scores[1],
                    "test3": scores[2],
                    "average": average,
                    "grade": calculate_grade(average),
                }
            )

    print(f"Loaded {len(students)} student record(s) from {DATA_FILE}.")
    return students


def read_menu_choice():
    """Read one menu key, treating the physical Escape key as an exit choice."""
    prompt = "Choose 1-5, or press Esc to exit (Enter is optional): "
    if not sys.stdin.isatty():
        try:
            choice = input(prompt).strip()
        except EOFError:
            return "ESC"
        return "ESC" if choice.casefold() in ("esc", "exit") else choice

    while True:
        if sys.platform == "win32":
            import msvcrt

            print(prompt, end="", flush=True)
            choice = msvcrt.getwch()
        else:
            import termios
            import tty

            terminal_settings = termios.tcgetattr(sys.stdin.fileno())
            try:
                tty.setraw(sys.stdin.fileno())
                print(prompt, end="", flush=True)
                choice = sys.stdin.read(1)
            finally:
                termios.tcsetattr(
                    sys.stdin.fileno(), termios.TCSADRAIN, terminal_settings
                )
        print()
        if choice in ("\r", "\n"):
            continue
        if choice != "\x1b":
            print(choice)
        return "ESC" if choice == "\x1b" else choice


def main():
    """Run the student grade calculator until the user presses Escape."""
    students = load_students()
    while True:
        print(
            "\nStudent Grade Calculator\n"
            "1. Add a student\n"
            "2. Display all students\n"
            "3. Display class statistics\n"
            "4. Search by student name\n"
            "5. Save records"
        )
        choice = read_menu_choice()

        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            display_class_statistics(students)
        elif choice == "4":
            search_student(students)
        elif choice == "5":
            save_students(students)
        elif choice == "ESC":
            save_students(students)
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please choose 1-5 or press Esc to exit.")


if __name__ == "__main__":
    main()