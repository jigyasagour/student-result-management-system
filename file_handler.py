from __future__ import annotations

import csv
import tempfile
from pathlib import Path

from student import Student

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DATA_FILE = BASE_DIR / "data" / "students.csv"


class FileHandler:
    """Handles reading and writing Student records to a CSV file."""

    FIELDNAMES: tuple[str, ...] = (
        "roll_number",
        "name",
        *Student.SUBJECTS,
        "total",
        "percentage",
        "grade",
    )
    REQUIRED_COLUMNS: tuple[str, ...] = ("roll_number", "name", *Student.SUBJECTS)

    def __init__(self, file_path: Path | str | None = None) -> None:
        self.file_path = Path(file_path) if file_path is not None else DEFAULT_DATA_FILE

    def ensure_file_exists(self) -> None:
        """Create the parent folder and CSV header if the file does not exist or is empty."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists() or self.file_path.stat().st_size == 0:
            self._write_rows([])

    def load_students(self) -> list[Student]:
        """Load and validate all student records from the CSV file."""
        self.ensure_file_exists()

        try:
            with self.file_path.open(mode="r", newline="", encoding="utf-8") as csv_file:
                reader = csv.DictReader(csv_file)
                if reader.fieldnames is None:
                    self._write_rows([])
                    return []

                missing_columns = [
                    col for col in self.REQUIRED_COLUMNS if col not in reader.fieldnames
                ]
                if missing_columns:
                    raise ValueError(
                        f"CSV file is missing required column(s): {', '.join(missing_columns)}"
                    )

                students: list[Student] = []
                for line_number, row in enumerate(reader, start=2):
                    if not any((value or "").strip() for value in row.values()):
                        continue
                    try:
                        students.append(Student.from_dict(row))
                    except ValueError as exc:
                        raise ValueError(
                            f"Invalid data on CSV line {line_number}: {exc}"
                        ) from exc
                return students
        except OSError as exc:
            raise OSError(f"Could not read CSV file '{self.file_path}': {exc}") from exc

    def save_students(self, students: list[Student]) -> None:
        """Save all student records to the CSV file safely."""
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        rows = [student.to_dict() for student in students]
        self._write_rows(rows)

    def _write_rows(self, rows: list[dict[str, str | float]]) -> None:
        """Write CSV rows atomically using a temporary file in the same directory."""
        temp_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                newline="",
                encoding="utf-8",
                dir=self.file_path.parent,
                delete=False,
                suffix=".tmp",
            ) as temp_file:
                temp_path = Path(temp_file.name)
                writer = csv.DictWriter(temp_file, fieldnames=self.FIELDNAMES)
                writer.writeheader()
                writer.writerows(rows)

            temp_path.replace(self.file_path)
        except OSError as exc:
            if temp_path is not None and temp_path.exists():
                temp_path.unlink(missing_ok=True)
            raise OSError(f"Could not write CSV file '{self.file_path}': {exc}") from exc
