from __future__ import annotations

from student import Student
from student_manager import (
    DuplicateRollNumberError,
    StudentManager,
    StudentNotFoundError,
)


class StudentResultCLI:
    """Interactive Command Line Interface for the Student Result Management System."""

    def __init__(self, manager: StudentManager) -> None:
        self.manager = manager

    def run(self) -> None:
        """Start the interactive menu loop."""
        print("=" * 64)
        print("         STUDENT RESULT MANAGEMENT SYSTEM (CLI)")
        print("=" * 64)

        while True:
            self._print_menu()
            try:
                choice = input("\nEnter your choice (0-6): ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n\nExiting Student Result Management System. Goodbye!")
                break

            try:
                if choice == "1":
                    self._handle_add_student()
                elif choice == "2":
                    self._handle_view_all_students()
                elif choice == "3":
                    self._handle_search_student()
                elif choice == "4":
                    self._handle_update_student()
                elif choice == "5":
                    self._handle_delete_student()
                elif choice == "6":
                    self._handle_class_summary()
                elif choice == "0":
                    print("\nThank you for using Student Result Management System. Goodbye!")
                    break
                else:
                    print("\n[Error] Invalid menu choice. Please select a number from 0 to 6.")
            except (EOFError, KeyboardInterrupt):
                print("\n\n[Cancelled] Action cancelled by user.")
            except (ValueError, LookupError, OSError) as exc:
                print(f"\n[Error] {exc}")

    @staticmethod
    def _print_menu() -> None:
        """Display the main CLI menu."""
        print("\n" + "-" * 40)
        print("Main Menu")
        print("-" * 40)
        print("1. Add New Student")
        print("2. View All Students")
        print("3. Search Student")
        print("4. Update Student Record")
        print("5. Delete Student Record")
        print("6. View Class Performance Summary")
        print("0. Exit")

    @staticmethod
    def _prompt_non_empty(prompt: str) -> str:
        """Prompt until the user enters a non-empty string."""
        while True:
            value = input(prompt).strip()
            if value:
                return value
            print("[Error] Input cannot be empty. Please try again.")

    @staticmethod
    def _prompt_mark(subject: str, current_mark: float | None = None) -> float:
        """Prompt for a valid mark between 0 and 100 (or keep current mark on Enter)."""
        while True:
            suffix = f" [current: {current_mark}]" if current_mark is not None else ""
            raw = input(f"  {subject} (0-100){suffix}: ").strip()
            if raw == "" and current_mark is not None:
                return current_mark
            try:
                score = float(raw)
            except ValueError:
                print(f"  [Error] Please enter a valid number for {subject}.")
                continue

            if not (0 <= score <= Student.MAX_MARKS_PER_SUBJECT):
                print(
                    f"  [Error] Marks for {subject} must be between 0 and {Student.MAX_MARKS_PER_SUBJECT}."
                )
                continue

            return int(score) if score.is_integer() else round(score, 2)

    @staticmethod
    def _print_students_table(students: list[Student]) -> None:
        """Print a formatted summary table of student records."""
        if not students:
            print("\nNo student records found.")
            return

        header = (
            f"{'Roll':<8} {'Name':<22} {'Math':>6} {'Sci':>6} "
            f"{'Eng':>6} {'Hist':>6} {'CS':>6} {'Total':>7} {'%':>7} {'Grd':>4}"
        )
        print("\n" + "=" * len(header))
        print(header)
        print("-" * len(header))
        for student in students:
            marks = student.marks
            print(
                f"{student.roll_number:<8} "
                f"{student.name[:22]:<22} "
                f"{marks['Math']:>6g} "
                f"{marks['Science']:>6g} "
                f"{marks['English']:>6g} "
                f"{marks['History']:>6g} "
                f"{marks['Computer Science']:>6g} "
                f"{student.calculate_total():>7g} "
                f"{student.calculate_percentage():>6.2f}% "
                f"{student.calculate_grade():>3}"
            )
        print("=" * len(header))
        print(f"Total records displayed: {len(students)}")

    def _handle_add_student(self) -> None:
        """Collect input and add a new student record."""
        print("\n--- Add New Student ---")
        roll_number = self._prompt_non_empty("Roll Number: ")
        name = self._prompt_non_empty("Student Name: ")
        print("Enter marks for each subject:")
        marks = {subject: self._prompt_mark(subject) for subject in Student.SUBJECTS}

        try:
            student = self.manager.add_student(roll_number, name, marks)
            print("\n[Success] Student record added and saved:")
            student.display_details()
        except DuplicateRollNumberError as exc:
            print(f"\n[Error] {exc}")

    def _handle_view_all_students(self) -> None:
        """Display all students with user-selected sorting."""
        print("\n--- View All Students ---")
        print("Sort by:")
        print("  1. Roll Number (Ascending)")
        print("  2. Roll Number (Descending)")
        print("  3. Percentage (Highest First)")
        print("  4. Percentage (Lowest First)")
        sort_choice = input("Choose sort option [default 1]: ").strip() or "1"

        sort_options = {
            "1": ("roll_number", False),
            "2": ("roll_number", True),
            "3": ("percentage", True),
            "4": ("percentage", False),
        }
        if sort_choice not in sort_options:
            print("[Error] Invalid sort option. Showing sorted by Roll Number (Ascending).")
            sort_by, descending = ("roll_number", False)
        else:
            sort_by, descending = sort_options[sort_choice]

        students = self.manager.get_all_students(sort_by=sort_by, descending=descending)
        self._print_students_table(students)

    def _handle_search_student(self) -> None:
        """Search by exact roll number or partial name/roll query."""
        print("\n--- Search Student ---")
        query = self._prompt_non_empty("Enter Roll Number or Name to search: ")
        matches = self.manager.search_students(query)
        if not matches:
            print(f"\nNo student records matched '{query}'.")
            return

        if len(matches) == 1:
            print("\n1 matching student found:")
            matches[0].display_details()
        else:
            print(f"\nFound {len(matches)} matching students:")
            self._print_students_table(matches)

    def _handle_update_student(self) -> None:
        """Update an existing student's name and/or marks."""
        print("\n--- Update Student Record ---")
        roll_number = self._prompt_non_empty("Enter Roll Number of student to update: ")
        try:
            student = self.manager.get_student(roll_number)
        except StudentNotFoundError as exc:
            print(f"\n[Error] {exc}")
            return

        print("\nCurrent record:")
        student.display_details()
        print("Press Enter on any field to keep its current value.")

        new_name_input = input(f"New Name [current: {student.name}]: ").strip()
        new_name = new_name_input if new_name_input else student.name

        print("Enter updated marks:")
        new_marks = {
            subject: self._prompt_mark(subject, current_mark=student.marks[subject])
            for subject in Student.SUBJECTS
        }

        updated = self.manager.update_student(
            roll_number=student.roll_number,
            name=new_name,
            marks=new_marks,
        )
        print("\n[Success] Student record updated and saved:")
        updated.display_details()

    def _handle_delete_student(self) -> None:
        """Delete a student record after confirmation."""
        print("\n--- Delete Student Record ---")
        roll_number = self._prompt_non_empty("Enter Roll Number of student to delete: ")
        try:
            student = self.manager.get_student(roll_number)
        except StudentNotFoundError as exc:
            print(f"\n[Error] {exc}")
            return

        student.display_details()
        confirm = input(
            f"Are you sure you want to delete '{student.name}' (Roll {student.roll_number})? [y/N]: "
        ).strip().lower()
        if confirm not in ("y", "yes"):
            print("\n[Cancelled] Student record was not deleted.")
            return

        self.manager.delete_student(student.roll_number)
        print(f"\n[Success] Deleted student '{student.name}' (Roll {student.roll_number}).")

    def _handle_class_summary(self) -> None:
        """Display overall class performance metrics."""
        summary = self.manager.get_class_summary()
        print("\n" + "=" * 50)
        print("            CLASS PERFORMANCE SUMMARY")
        print("=" * 50)

        total_students = summary["total_students"]
        if total_students == 0:
            print("No student records available yet.")
            print("=" * 50)
            return

        top_names = ", ".join(
            f"{s.name} (Roll {s.roll_number})" for s in summary["top_performers"]
        )
        low_names = ", ".join(
            f"{s.name} (Roll {s.roll_number})" for s in summary["lowest_performers"]
        )

        print(f"Total Students         : {total_students}")
        print(f"Class Average (%)      : {summary['class_average_percentage']:.2f}%")
        print(f"Highest Percentage     : {summary['highest_percentage']:.2f}% -> {top_names}")
        print(f"Lowest Percentage      : {summary['lowest_percentage']:.2f}% -> {low_names}")
        print(
            f"Pass / Fail            : {summary['pass_count']} Passed / "
            f"{summary['fail_count']} Failed ({summary['pass_rate']:.2f}% Pass Rate)"
        )
        print("-" * 50)
        print("Grade Distribution:")
        for grade, count in summary["grade_distribution"].items():
            print(f"  Grade {grade}: {count} student(s)")
        print("-" * 50)
        print("Subject Averages (out of 100):")
        for subject, avg in summary["subject_averages"].items():
            print(f"  {subject:<18}: {avg:.2f}")
        print("=" * 50)


def main() -> None:
    """Application entry point."""
    try:
        manager = StudentManager()
    except (ValueError, OSError) as exc:
        print(f"[Fatal Error] Unable to initialize Student Result Management System: {exc}")
        return

    cli = StudentResultCLI(manager)
    cli.run()


if __name__ == "__main__":
    main()
