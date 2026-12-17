# Student Result Management System (CLI)

A modular, Object-Oriented Python Command Line Interface (CLI) application for managing student academic records, calculating results and grades, analyzing class performance, and persisting records permanently in CSV format using only the Python standard library.

---

## Key Features

- **Full CRUD Operations**: Add, view, search, update, and delete student records from an interactive terminal menu.
- **Automatic Result Calculation**: Computes total marks (out of 500), overall percentage, and letter grade (`A`–`F`) across five subjects (`Math`, `Science`, `English`, `History`, `Computer Science`).
- **Permanent CSV Storage**: Automatically loads from and atomically saves to `data/students.csv` using Python's built-in `csv` and `pathlib` modules.
- **Strict Input Validation & Exception Handling**:
  - Enforces non-empty roll numbers and student names.
  - Validates all subject marks are numbers within `0`–`100`.
  - Rejects duplicate roll numbers (case-insensitive) via custom exceptions (`DuplicateRollNumberError`, `StudentNotFoundError`).
  - Handles invalid CLI inputs, malformed CSV data, and keyboard interrupts gracefully.
- **Sorting & Searching**:
  - Sort records by Roll Number (natural numeric-aware ascending/descending) or Percentage (highest/lowest first).
  - Search students by partial roll number or name (case-insensitive).
- **Class Performance Summary**: Displays total students, class average percentage, highest/lowest performers (including ties), pass/fail rate, grade distribution, and per-subject averages.
- **Preloaded Sample Dataset & Isolated Test Suite**: Includes 55 fictional student records in `data/students.csv` and an isolated `unittest` suite using temporary directories so tests never overwrite application data.

---

## Project Architecture

The application follows a layered architecture with separation of concerns:

```text
  User (Terminal)
        │
        ▼
  [ main.py ]               # CLI menu loop, user prompts, formatted tables
        │
        ▼
  [ student_manager.py ]    # Business logic: CRUD, uniqueness, sorting, search, analytics
     │            │
     ▼            ▼
[ student.py ]  [ file_handler.py ]
 (Model &         (CSV persistence with
  grade math)      atomic file writes)
```

### Folder Structure

```text
Student-Result-Management/
├── main.py                     # CLI interface and application entry point
├── student.py                  # Student class, validation, calculations, CSV serialization
├── student_manager.py          # StudentManager class, custom exceptions, CRUD & analytics
├── file_handler.py             # FileHandler class for safe CSV reading and atomic writing
├── data/
│   └── students.csv            # Permanent CSV storage (preloaded with 55 fictional records)
├── tests/
│   ├── __init__.py             # Marks tests as a Python package
│   ├── test_student.py         # Unit tests for Student model & validation
│   ├── test_file_handler.py    # Unit tests for CSV storage & 55-record bulk round-trip
│   ├── test_student_manager.py # Integration tests for CRUD, sorting, search & summary
│   └── test_cli.py             # Simulated interactive CLI & restart persistence tests
├── .gitignore                  # Git ignore rules for Python cache, virtualenvs, and temp files
└── README.md                   # Project documentation
```

---

## Grading Scale

| Percentage | Grade | Status |
| :--- | :---: | :--- |
| `90.00% – 100.00%` | **A** | Pass |
| `80.00% – 89.99%` | **B** | Pass |
| `70.00% – 79.99%` | **C** | Pass |
| `60.00% – 69.99%` | **D** | Pass |
| `Below 60.00%` | **F** | Fail |

---

## Installation & Usage

### Prerequisites
- Python **3.9+** (uses only Python standard library modules: `csv`, `pathlib`, `tempfile`, `unittest`).
- No external packages or `pip install` required.

### Run the Application
From inside the `Student-Result-Management` directory:

```bash
python main.py
```

### Run the Automated Test Suite
All tests use `tempfile.TemporaryDirectory()` and are completely isolated from `data/students.csv`:

```bash
python -m unittest discover -s tests -v
```

### Run the `Student` Module Demo

```bash
python student.py
```

---

## Sample CLI Output

```text
================================================================
         STUDENT RESULT MANAGEMENT SYSTEM (CLI)
================================================================

----------------------------------------
Main Menu
----------------------------------------
1. Add New Student
2. View All Students
3. Search Student
4. Update Student Record
5. Delete Student Record
6. View Class Performance Summary
0. Exit

Enter your choice (0-6): 6

==================================================
            CLASS PERFORMANCE SUMMARY
==================================================
Total Students         : 55
Class Average (%)      : 75.88%
Highest Percentage     : 96.00% -> Neha Gupta (Roll 114), Janhvi Deshpande (Roll 142)
Lowest Percentage      : 44.40% -> Manav Sethi (Roll 131)
Pass / Fail            : 47 Passed / 8 Failed (85.45% Pass Rate)
--------------------------------------------------
Grade Distribution:
  Grade A: 12 student(s)
  Grade B: 14 student(s)
  Grade C: 11 student(s)
  Grade D: 10 student(s)
  Grade F: 8 student(s)
--------------------------------------------------
Subject Averages (out of 100):
  Math              : 75.40
  Science           : 76.18
  English           : 75.20
  History           : 75.25
  Computer Science  : 77.38
==================================================
```

---

## OOP Concepts Applied

- **Encapsulation**: `Student` protects its state through validation helpers (`_validate_text`, `_validate_marks`, `update`), and `StudentManager` manages internal storage (`_students`) behind clean public methods.
- **Abstraction**: `main.py` interacts with `StudentManager` without needing to know how CSV files are parsed or atomically written by `FileHandler`.
- **Single Responsibility Principle**: Each class has one well-defined responsibility (`Student` = domain data & calculations, `FileHandler` = CSV I/O, `StudentManager` = CRUD & analytics, `StudentResultCLI` = terminal UI).
- **Custom Exceptions**: Domain-specific errors (`DuplicateRollNumberError`, `StudentNotFoundError`) inherit from built-in `ValueError` and `LookupError` for clean, semantic error handling.
