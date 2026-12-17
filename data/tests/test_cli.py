from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from file_handler import FileHandler
from main import StudentResultCLI
from student_manager import StudentManager
from tests.test_file_handler import build_fictional_students


class TestStudentResultCLI(unittest.TestCase):
    """Simulated interactive CLI tests using temporary CSV storage."""

    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.csv_path = Path(self.temp_dir.name) / "cli_test_students.csv"
        handler = FileHandler(self.csv_path)
        handler.save_students(build_fictional_students(55))

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def _run_cli_session(self, inputs: list[str]) -> str:
        """Instantiate a fresh manager & CLI and replay simulated user inputs."""
        manager = StudentManager(FileHandler(self.csv_path))
        cli = StudentResultCLI(manager)
        output_buffer = io.StringIO()
        with patch("builtins.input", side_effect=inputs), redirect_stdout(output_buffer):
            cli.run()
        return output_buffer.getvalue()

    def test_full_cli_workflow_and_persistence_across_restart(self) -> None:
        # Session 1: Add (1), View All sorted (2), Update (4), Delete cancel + confirm (5), Exit (0)
        session_1_inputs = [
            # 1. Add student 156 (includes empty name retry and invalid mark retries)
            "1",
            "156",
            "   ",          # invalid empty name -> prompts again
            "Meera Nair",
            "abc",          # invalid non-numeric Math mark -> prompts again
            "105",          # invalid >100 Math mark -> prompts again
            "80",           # Math
            "85",           # Science
            "90",           # English
            "75",           # History
            "95",           # Computer Science
            # 2. View All sorted by Percentage Highest First
            "2",
            "3",
            # 4. Update student 156: keep name, update Math to 100, keep remaining marks
            "4",
            "156",
            "",             # keep current name "Meera Nair"
            "100",          # update Math from 80 -> 100
            "",             # keep Science (85)
            "",             # keep English (90)
            "",             # keep History (75)
            "",             # keep Computer Science (95)
            # 5. Delete roll 101 -> cancel with 'n'
            "5",
            "101",
            "n",
            # 5. Delete roll 155 -> confirm with 'y'
            "5",
            "155",
            "y",
            # 0. Exit Session 1
            "0",
        ]
        session_1_output = self._run_cli_session(session_1_inputs)

        self.assertIn("[Error] Input cannot be empty.", session_1_output)
        self.assertIn("Please enter a valid number for Math.", session_1_output)
        self.assertIn("Marks for Math must be between 0 and 100.", session_1_output)
        self.assertIn("[Success] Student record added and saved:", session_1_output)
        self.assertIn("Total records displayed: 56", session_1_output)
        self.assertIn("[Success] Student record updated and saved:", session_1_output)
        self.assertIn("Total Marks : 445 / 500", session_1_output)
        self.assertIn("[Cancelled] Student record was not deleted.", session_1_output)
        self.assertIn("[Success] Deleted student 'Test Student 55' (Roll 155).", session_1_output)

        # Session 2: Restart application with a new StudentManager & CLI instance
        session_2_inputs = [
            "3", "156",     # verify added & updated student persisted
            "3", "155",     # verify deletion persisted
            "3", "101",     # verify cancelled deletion kept 101
            "2", "1",       # view all sorted by Roll Number Ascending
            "0",            # exit
        ]
        session_2_output = self._run_cli_session(session_2_inputs)

        self.assertIn("Name        : Meera Nair", session_2_output)
        self.assertIn("Math              : 100 / 100", session_2_output)
        self.assertIn("Percentage  : 89.00%", session_2_output)
        self.assertIn("No student records matched '155'.", session_2_output)
        self.assertIn("Roll Number : 101", session_2_output)
        self.assertIn("Total records displayed: 55", session_2_output)

    def test_cli_error_handling_for_duplicate_missing_and_invalid_menu(self) -> None:
        inputs = [
            "99",           # invalid menu choice
            "1",            # attempt duplicate roll 101
            "101",
            "Duplicate Person",
            "70", "70", "70", "70", "70",
            "4", "999",     # update missing student
            "5", "999",     # delete missing student
            "0",
        ]
        output = self._run_cli_session(inputs)

        self.assertIn("[Error] Invalid menu choice.", output)
        self.assertIn("already exists", output)
        self.assertIn("No student found with roll number '999'.", output)


if __name__ == "__main__":
    unittest.main()
