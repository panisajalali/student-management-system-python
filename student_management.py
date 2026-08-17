"""
Professional Student Management System
---------------------------------------

A desktop student management application built with:
    - Python
    - Object-Oriented Programming
    - SQLite
    - Tkinter / ttk

Features:
    - Add students
    - Edit students
    - Delete students
    - Search students
    - Sort students
    - Filter students
    - Input validation
    - SQLite persistence
    - Dashboard statistics
    - Attractive modern interface
    - CSV export
    - Error handling

Author: Your Name
Version: 1.0
"""

import csv
import re
import sqlite3
import tkinter as tk
from dataclasses import dataclass
from datetime import datetime
from tkinter import filedialog, messagebox, ttk
from typing import Optional


# ============================================================
# MODEL
# ============================================================

@dataclass
class Student:
    """Represents a student record."""

    student_id: str
    first_name: str
    last_name: str
    age: int
    email: str
    phone: str
    grade: str
    average_score: float
    attendance: float
    enrollment_date: str
    database_id: Optional[int] = None

    @property
    def full_name(self) -> str:
        """Return the student's complete name."""
        return f"{self.first_name} {self.last_name}"

    @property
    def performance(self) -> str:
        """Return a performance category based on score."""
        if self.average_score >= 90:
            return "Excellent"
        if self.average_score >= 80:
            return "Very Good"
        if self.average_score >= 70:
            return "Good"
        if self.average_score >= 60:
            return "Satisfactory"
        return "Needs Improvement"


# ============================================================
# DATABASE
# ============================================================

class DatabaseManager:
    """Handles all SQLite database operations."""

    def __init__(self, database_name: str = "students.db"):
        self.database_name = database_name
        self.create_table()

    def connect(self):
        """Create and return a database connection."""
        return sqlite3.connect(self.database_name)

    def create_table(self):
        """Create the students table if it doesn't exist."""
        with self.connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT UNIQUE NOT NULL,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    email TEXT NOT NULL,
                    phone TEXT,
                    grade TEXT NOT NULL,
                    average_score REAL NOT NULL,
                    attendance REAL NOT NULL,
                    enrollment_date TEXT NOT NULL
                )
                """
            )

    def add_student(self, student: Student):
        """Insert a student into the database."""
        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO students (
                    student_id,
                    first_name,
                    last_name,
                    age,
                    email,
                    phone,
                    grade,
                    average_score,
                    attendance,
                    enrollment_date
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    student.student_id,
                    student.first_name,
                    student.last_name,
                    student.age,
                    student.email,
                    student.phone,
                    student.grade,
                    student.average_score,
                    student.attendance,
                    student.enrollment_date,
                ),
            )

    def update_student(self, student: Student):
        """Update an existing student."""
        with self.connect() as connection:
            connection.execute(
                """
                UPDATE students
                SET student_id = ?,
                    first_name = ?,
                    last_name = ?,
                    age = ?,
                    email = ?,
                    phone = ?,
                    grade = ?,
                    average_score = ?,
                    attendance = ?,
                    enrollment_date = ?
                WHERE id = ?
                """,
                (
                    student.student_id,
                    student.first_name,
                    student.last_name,
                    student.age,
                    student.email,
                    student.phone,
                    student.grade,
                    student.average_score,
                    student.attendance,
                    student.enrollment_date,
                    student.database_id,
                ),
            )

    def delete_student(self, database_id: int):
        """Delete a student by database ID."""
        with self.connect() as connection:
            connection.execute(
                "DELETE FROM students WHERE id = ?",
                (database_id,),
            )

    def get_all_students(self):
        """Return all students."""
        with self.connect() as connection:
            cursor = connection.execute(
                """
                SELECT *
                FROM students
                ORDER BY first_name, last_name
                """
            )
            return cursor.fetchall()

    def search_students(self, keyword: str):
        """Search students by multiple fields."""
        search_value = f"%{keyword}%"

        with self.connect() as connection:
            cursor = connection.execute(
                """
                SELECT *
                FROM students
                WHERE student_id LIKE ?
                   OR first_name LIKE ?
                   OR last_name LIKE ?
                   OR email LIKE ?
                   OR grade LIKE ?
                ORDER BY first_name, last_name
                """,
                (
                    search_value,
                    search_value,
                    search_value,
                    search_value,
                    search_value,
                ),
            )
            return cursor.fetchall()

    def get_statistics(self):
        """Return dashboard statistics."""
        with self.connect() as connection:
            cursor = connection.execute(
                """
                SELECT
                    COUNT(*),
                    COALESCE(AVG(average_score), 0),
                    COALESCE(AVG(attendance), 0),
                    COALESCE(MAX(average_score), 0),
                    COALESCE(MIN(average_score), 0)
                FROM students
                """
            )

            return cursor.fetchone()

    def get_grade_counts(self):
        """Return the number of students in each grade."""
        with self.connect() as connection:
            cursor = connection.execute(
                """
                SELECT grade, COUNT(*)
                FROM students
                GROUP BY grade
                ORDER BY grade
                """
            )
            return cursor.fetchall()


# ============================================================
# VALIDATION
# ============================================================

class Validator:
    """Provides validation methods for student information."""

    @staticmethod
    def validate(data: dict) -> list:
        """Validate all student fields."""
        errors = []

        required_fields = {
            "student_id": "Student ID",
            "first_name": "First name",
            "last_name": "Last name",
            "age": "Age",
            "email": "Email",
            "grade": "Grade",
            "average_score": "Average score",
            "attendance": "Attendance",
            "enrollment_date": "Enrollment date",
        }

        for key, label in required_fields.items():
            if not str(data.get(key, "")).strip():
                errors.append(f"{label} is required.")

        if errors:
            return errors

        if not re.fullmatch(
            r"[A-Za-z0-9_-]+",
            data["student_id"],
        ):
            errors.append(
                "Student ID may contain letters, numbers, "
                "hyphens, and underscores only."
            )

        if not data["first_name"].replace(" ", "").isalpha():
            errors.append(
                "First name must contain letters only."
            )

        if not data["last_name"].replace(" ", "").isalpha():
            errors.append(
                "Last name must contain letters only."
            )

        try:
            age = int(data["age"])

            if not 10 <= age <= 100:
                errors.append(
                    "Age must be between 10 and 100."
                )

        except ValueError:
            errors.append("Age must be a whole number.")

        email_pattern = (
            r"^[A-Za-z0-9._%+-]+@"
            r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
        )

        if not re.fullmatch(email_pattern, data["email"]):
            errors.append("Please enter a valid email address.")

        try:
            score = float(data["average_score"])

            if not 0 <= score <= 100:
                errors.append(
                    "Average score must be between 0 and 100."
                )

        except ValueError:
            errors.append("Average score must be a number.")

        try:
            attendance = float(data["attendance"])

            if not 0 <= attendance <= 100:
                errors.append(
                    "Attendance must be between 0 and 100."
                )

        except ValueError:
            errors.append("Attendance must be a number.")

        try:
            datetime.strptime(
                data["enrollment_date"],
                "%Y-%m-%d",
            )
        except ValueError:
            errors.append(
                "Enrollment date must use YYYY-MM-DD."
            )

        return errors


# ============================================================
# STUDENT MANAGER
# ============================================================

class StudentManager:
    """Handles student-related business logic."""

    def __init__(self, database: DatabaseManager):
        self.database = database

    @staticmethod
    def row_to_student(row) -> Student:
        """Convert a database row into a Student object."""
        return Student(
            database_id=row[0],
            student_id=row[1],
            first_name=row[2],
            last_name=row[3],
            age=row[4],
            email=row[5],
            phone=row[6],
            grade=row[7],
            average_score=row[8],
            attendance=row[9],
            enrollment_date=row[10],
        )

    def create_student(self, data: dict):
        """Create and save a student."""
        student = Student(
            student_id=data["student_id"].strip(),
            first_name=data["first_name"].strip(),
            last_name=data["last_name"].strip(),
            age=int(data["age"]),
            email=data["email"].strip(),
            phone=data["phone"].strip(),
            grade=data["grade"].strip(),
            average_score=float(data["average_score"]),
            attendance=float(data["attendance"]),
            enrollment_date=data["enrollment_date"].strip(),
        )

        self.database.add_student(student)

    def update_student(self, database_id: int, data: dict):
        """Update an existing student."""
        student = Student(
            database_id=database_id,
            student_id=data["student_id"].strip(),
            first_name=data["first_name"].strip(),
            last_name=data["last_name"].strip(),
            age=int(data["age"]),
            email=data["email"].strip(),
            phone=data["phone"].strip(),
            grade=data["grade"].strip(),
            average_score=float(data["average_score"]),
            attendance=float(data["attendance"]),
            enrollment_date=data["enrollment_date"].strip(),
        )

        self.database.update_student(student)


# ============================================================
# GUI APPLICATION
# ============================================================

class StudentManagementApp:
    """Main graphical application."""

    def __init__(self, root):
        self.root = root

        self.root.title(
            "Student Management System"
        )
        self.root.geometry("1250x800")
        self.root.minsize(1050, 700)

        self.database = DatabaseManager()
        self.manager = StudentManager(self.database)

        self.selected_database_id = None
        self.current_rows = []

        self.setup_style()
        self.create_variables()
        self.create_header()
        self.create_dashboard()
        self.create_form()
        self.create_search_area()
        self.create_table()
        self.create_status_bar()

        self.refresh_all()

    # --------------------------------------------------------
    # STYLE
    # --------------------------------------------------------

    def setup_style(self):
        """Configure the visual style."""
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Title.TLabel",
            font=("Segoe UI", 24, "bold"),
        )

        style.configure(
            "Subtitle.TLabel",
            font=("Segoe UI", 10),
        )

        style.configure(
            "Card.TFrame",
            relief="flat",
        )

        style.configure(
            "CardTitle.TLabel",
            font=("Segoe UI", 9),
        )

        style.configure(
            "CardValue.TLabel",
            font=("Segoe UI", 18, "bold"),
        )

        style.configure(
            "Treeview",
            rowheight=35,
            font=("Segoe UI", 10),
        )

        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
        )

        style.configure(
            "TButton",
            font=("Segoe UI", 9, "bold"),
            padding=(12, 8),
        )

        style.configure(
            "TEntry",
            padding=7,
        )

        style.configure(
            "TCombobox",
            padding=6,
        )

    # --------------------------------------------------------
    # VARIABLES
    # --------------------------------------------------------

    def create_variables(self):
        """Create Tkinter variables."""
        self.student_id = tk.StringVar()
        self.first_name = tk.StringVar()
        self.last_name = tk.StringVar()
        self.age = tk.StringVar()
        self.email = tk.StringVar()
        self.phone = tk.StringVar()
        self.grade = tk.StringVar()
        self.average_score = tk.StringVar()
        self.attendance = tk.StringVar()
        self.enrollment_date = tk.StringVar()

        self.search_text = tk.StringVar()

        self.filter_grade = tk.StringVar(
            value="All Grades"
        )

        self.sort_by = tk.StringVar(
            value="Name"
        )

        self.total_students = tk.StringVar(value="0")
        self.average_score_stat = tk.StringVar(value="0.00")
        self.average_attendance = tk.StringVar(
            value="0.00%"
        )
        self.highest_score = tk.StringVar(value="0.00")
        self.lowest_score = tk.StringVar(value="0.00")

        self.status_text = tk.StringVar(
            value="Ready"
        )

    # --------------------------------------------------------
    # HEADER
    # --------------------------------------------------------

    def create_header(self):
        """Create application header."""
        header = ttk.Frame(self.root)
        header.pack(
            fill="x",
            padx=25,
            pady=(20, 10),
        )

        title_frame = ttk.Frame(header)
        title_frame.pack(side="left")

        ttk.Label(
            title_frame,
            text="Student Management",
            style="Title.TLabel",
        ).pack(anchor="w")

        ttk.Label(
            title_frame,
            text=(
                "Manage student records, performance, "
                "and attendance in one place."
            ),
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(3, 0))

        ttk.Button(
            header,
            text="Export CSV",
            command=self.export_csv,
        ).pack(side="right")

    # --------------------------------------------------------
    # DASHBOARD
    # --------------------------------------------------------

    def create_dashboard(self):
        """Create statistics dashboard."""
        dashboard = ttk.Frame(self.root)
        dashboard.pack(
            fill="x",
            padx=25,
            pady=10,
        )

        cards = [
            (
                "TOTAL STUDENTS",
                self.total_students,
            ),
            (
                "AVERAGE SCORE",
                self.average_score_stat,
            ),
            (
                "AVERAGE ATTENDANCE",
                self.average_attendance,
            ),
            (
                "HIGHEST SCORE",
                self.highest_score,
            ),
            (
                "LOWEST SCORE",
                self.lowest_score,
            ),
        ]

        for index, (title, variable) in enumerate(cards):
            card = ttk.Frame(
                dashboard,
                style="Card.TFrame",
                padding=15,
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=5,
            )

            dashboard.columnconfigure(
                index,
                weight=1,
            )

            ttk.Label(
                card,
                text=title,
                style="CardTitle.TLabel",
            ).pack(anchor="w")

            ttk.Label(
                card,
                textvariable=variable,
                style="CardValue.TLabel",
            ).pack(anchor="w", pady=(5, 0))

    # --------------------------------------------------------
    # FORM
    # --------------------------------------------------------

    def create_form(self):
        """Create student input form."""
        form = ttk.LabelFrame(
            self.root,
            text="  Student Information  ",
            padding=15,
        )
        form.pack(
            fill="x",
            padx=25,
            pady=10,
        )

        fields = [
            ("Student ID", self.student_id),
            ("First Name", self.first_name),
            ("Last Name", self.last_name),
            ("Age", self.age),
            ("Email", self.email),
            ("Phone", self.phone),
            ("Grade / Class", self.grade),
            ("Average Score", self.average_score),
            ("Attendance %", self.attendance),
            ("Enrollment Date", self.enrollment_date),
        ]

        for index, (label, variable) in enumerate(fields):
            row = index // 5
            column = (index % 5) * 2

            ttk.Label(
                form,
                text=label,
            ).grid(
                row=row * 2,
                column=column,
                sticky="w",
                padx=7,
                pady=(3, 2),
            )

            ttk.Entry(
                form,
                textvariable=variable,
                width=20,
            ).grid(
                row=row * 2 + 1,
                column=column,
                sticky="ew",
                padx=7,
                pady=(0, 7),
            )

            form.columnconfigure(
                column,
                weight=1,
            )

        buttons = ttk.Frame(form)
        buttons.grid(
            row=4,
            column=0,
            columnspan=10,
            pady=(10, 0),
        )

        ttk.Button(
            buttons,
            text="＋  Add Student",
            command=self.add_student,
        ).pack(side="left", padx=4)

        ttk.Button(
            buttons,
            text="✎  Update",
            command=self.update_student,
        ).pack(side="left", padx=4)

        ttk.Button(
            buttons,
            text="Delete",
            command=self.delete_student,
        ).pack(side="left", padx=4)

        ttk.Button(
            buttons,
            text="Clear",
            command=self.clear_form,
        ).pack(side="left", padx=4)

    # --------------------------------------------------------
    # SEARCH / FILTER / SORT
    # --------------------------------------------------------

    def create_search_area(self):
        """Create search, filtering and sorting controls."""
        controls = ttk.Frame(self.root)
        controls.pack(
            fill="x",
            padx=25,
            pady=5,
        )

        ttk.Label(
            controls,
            text="Search",
        ).pack(side="left")

        search_entry = ttk.Entry(
            controls,
            textvariable=self.search_text,
            width=30,
        )
        search_entry.pack(
            side="left",
            padx=(8, 15),
        )

        search_entry.bind(
            "<Return>",
            lambda event: self.refresh_table(),
        )

        ttk.Button(
            controls,
            text="Search",
            command=self.refresh_table,
        ).pack(side="left", padx=3)

        ttk.Button(
            controls,
            text="Reset",
            command=self.reset_search,
        ).pack(side="left", padx=3)

        ttk.Label(
            controls,
            text="Filter:",
        ).pack(side="left", padx=(25, 5))

        grade_box = ttk.Combobox(
            controls,
            textvariable=self.filter_grade,
            values=self.get_grade_options(),
            state="readonly",
            width=15,
        )
        grade_box.pack(side="left")

        grade_box.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh_table(),
        )

        ttk.Label(
            controls,
            text="Sort by:",
        ).pack(side="left", padx=(20, 5))

        sort_box = ttk.Combobox(
            controls,
            textvariable=self.sort_by,
            values=[
                "Name",
                "Student ID",
                "Grade",
                "Score",
                "Attendance",
            ],
            state="readonly",
            width=15,
        )
        sort_box.pack(side="left")

        sort_box.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh_table(),
        )

    def get_grade_options(self):
        """Return available grade options."""
        grades = self.database.get_grade_counts()

        return ["All Grades"] + [
            grade[0] for grade in grades
        ]

    # --------------------------------------------------------
    # TABLE
    # --------------------------------------------------------

    def create_table(self):
        """Create student data table."""
        container = ttk.Frame(self.root)
        container.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(10, 5),
        )

        columns = (
            "id",
            "student_id",
            "name",
            "age",
            "grade",
            "score",
            "attendance",
            "performance",
        )

        self.table = ttk.Treeview(
            container,
            columns=columns,
            show="headings",
            selectmode="browse",
        )

        headings = {
            "id": "ID",
            "student_id": "Student ID",
            "name": "Student Name",
            "age": "Age",
            "grade": "Grade",
            "score": "Score",
            "attendance": "Attendance",
            "performance": "Performance",
        }

        widths = {
            "id": 60,
            "student_id": 110,
            "name": 190,
            "age": 70,
            "grade": 100,
            "score": 90,
            "attendance": 110,
            "performance": 170,
        }

        for column in columns:
            self.table.heading(
                column,
                text=headings[column],
            )

            self.table.column(
                column,
                width=widths[column],
                anchor="center",
            )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.table.yview,
        )

        self.table.configure(
            yscrollcommand=scrollbar.set
        )

        self.table.pack(
            side="left",
            fill="both",
            expand=True,
        )

        scrollbar.pack(
            side="right",
            fill="y",
        )

        self.table.bind(
            "<Double-1>",
            self.select_student,
        )

        self.table.tag_configure(
            "excellent",
            font=("Segoe UI", 10, "bold"),
        )

    # --------------------------------------------------------
    # STATUS BAR
    # --------------------------------------------------------

    def create_status_bar(self):
        """Create bottom status bar."""
        status = ttk.Label(
            self.root,
            textvariable=self.status_text,
            relief="sunken",
            anchor="w",
            padding=5,
        )

        status.pack(
            fill="x",
            side="bottom",
        )

    # --------------------------------------------------------
    # FORM DATA
    # --------------------------------------------------------

    def get_form_data(self):
        """Collect form values."""
        return {
            "student_id": self.student_id.get(),
            "first_name": self.first_name.get(),
            "last_name": self.last_name.get(),
            "age": self.age.get(),
            "email": self.email.get(),
            "phone": self.phone.get(),
            "grade": self.grade.get(),
            "average_score": self.average_score.get(),
            "attendance": self.attendance.get(),
            "enrollment_date": self.enrollment_date.get(),
        }

    # --------------------------------------------------------
    # ADD
    # --------------------------------------------------------

    def add_student(self):
        """Validate and add a student."""
        data = self.get_form_data()
        errors = Validator.validate(data)

        if errors:
            messagebox.showerror(
                "Validation Error",
                "\n".join(
                    f"• {error}"
                    for error in errors
                ),
            )
            return

        try:
            self.manager.create_student(data)

            messagebox.showinfo(
                "Success",
                "Student has been added successfully.",
            )

            self.status_text.set(
                f"Added student: "
                f"{data['first_name']} {data['last_name']}"
            )

            self.clear_form()
            self.refresh_all()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Student ID",
                "A student with this ID already exists.",
            )

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                f"Could not add student:\n{error}",
            )

    # --------------------------------------------------------
    # UPDATE
    # --------------------------------------------------------

    def update_student(self):
        """Validate and update selected student."""
        if self.selected_database_id is None:
            messagebox.showwarning(
                "No Student Selected",
                "Double-click a student in the table "
                "before updating.",
            )
            return

        data = self.get_form_data()
        errors = Validator.validate(data)

        if errors:
            messagebox.showerror(
                "Validation Error",
                "\n".join(
                    f"• {error}"
                    for error in errors
                ),
            )
            return

        try:
            self.manager.update_student(
                self.selected_database_id,
                data,
            )

            messagebox.showinfo(
                "Success",
                "Student has been updated successfully.",
            )

            self.status_text.set(
                "Student record updated."
            )

            self.clear_form()
            self.refresh_all()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Student ID",
                "Another student already uses this ID.",
            )

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                f"Could not update student:\n{error}",
            )

    # --------------------------------------------------------
    # DELETE
    # --------------------------------------------------------

    def delete_student(self):
        """Delete the selected student."""
        if self.selected_database_id is None:
            messagebox.showwarning(
                "No Student Selected",
                "Please select a student first.",
            )
            return

        confirmation = messagebox.askyesno(
            "Confirm Deletion",
            (
                "Are you sure you want to delete "
                "this student?\n\n"
                "This action cannot be undone."
            ),
        )

        if not confirmation:
            return

        try:
            self.database.delete_student(
                self.selected_database_id
            )

            messagebox.showinfo(
                "Deleted",
                "Student has been deleted.",
            )

            self.status_text.set(
                "Student record deleted."
            )

            self.clear_form()
            self.refresh_all()

        except sqlite3.Error as error:
            messagebox.showerror(
                "Database Error",
                f"Could not delete student:\n{error}",
            )

    # --------------------------------------------------------
    # SELECT
    # --------------------------------------------------------

    def select_student(self, event=None):
        """Load selected student into the form."""
        selected = self.table.selection()

        if not selected:
            return

        values = self.table.item(
            selected[0],
            "values",
        )

        self.selected_database_id = int(values[0])

        with self.database.connect() as connection:
            cursor = connection.execute(
                """
                SELECT *
                FROM students
                WHERE id = ?
                """,
                (self.selected_database_id,),
            )

            row = cursor.fetchone()

        if row is None:
            return

        (
            database_id,
            student_id,
            first_name,
            last_name,
            age,
            email,
            phone,
            grade,
            score,
            attendance,
            enrollment_date,
        ) = row

        self.student_id.set(student_id)
        self.first_name.set(first_name)
        self.last_name.set(last_name)
        self.age.set(str(age))
        self.email.set(email)
        self.phone.set(phone or "")
        self.grade.set(grade)
        self.average_score.set(str(score))
        self.attendance.set(str(attendance))
        self.enrollment_date.set(enrollment_date)

        self.status_text.set(
            f"Selected student: "
            f"{first_name} {last_name}"
        )

    # --------------------------------------------------------
    # REFRESH
    # --------------------------------------------------------

    def refresh_all(self):
        """Refresh the entire application."""
        self.refresh_table()
        self.refresh_dashboard()

    def refresh_table(self):
        """Refresh table based on search/filter/sort."""
        for item in self.table.get_children():
            self.table.delete(item)

        keyword = self.search_text.get().strip()

        if keyword:
            rows = self.database.search_students(
                keyword
            )
        else:
            rows = self.database.get_all_students()

        selected_grade = self.filter_grade.get()

        if selected_grade != "All Grades":
            rows = [
                row for row in rows
                if row[7] == selected_grade
            ]

        sort_option = self.sort_by.get()

        if sort_option == "Name":
            rows.sort(
                key=lambda row: (
                    row[2].lower(),
                    row[3].lower(),
                )
            )

        elif sort_option == "Student ID":
            rows.sort(
                key=lambda row: row[1].lower()
            )

        elif sort_option == "Grade":
            rows.sort(
                key=lambda row: row[7].lower()
            )

        elif sort_option == "Score":
            rows.sort(
                key=lambda row: row[8],
                reverse=True,
            )

        elif sort_option == "Attendance":
            rows.sort(
                key=lambda row: row[9],
                reverse=True,
            )

        self.current_rows = rows

        for row in rows:
            student = self.manager.row_to_student(row)

            self.table.insert(
                "",
                "end",
                values=(
                    student.database_id,
                    student.student_id,
                    student.full_name,
                    student.age,
                    student.grade,
                    f"{student.average_score:.1f}",
                    f"{student.attendance:.1f}%",
                    student.performance,
                ),
            )

        self.status_text.set(
            f"{len(rows)} student(s) displayed."
        )

    # --------------------------------------------------------
    # DASHBOARD REFRESH
    # --------------------------------------------------------

    def refresh_dashboard(self):
        """Update dashboard statistics."""
        (
            total,
            average_score,
            average_attendance,
            highest,
            lowest,
        ) = self.database.get_statistics()

        self.total_students.set(str(total))
        self.average_score_stat.set(
            f"{average_score:.2f}"
        )
        self.average_attendance.set(
            f"{average_attendance:.2f}%"
        )
        self.highest_score.set(
            f"{highest:.2f}"
        )
        self.lowest_score.set(
            f"{lowest:.2f}"
        )

        self.update_grade_filter()

    def update_grade_filter(self):
        """Refresh available grade filters."""
        current = self.filter_grade.get()

        options = self.get_grade_options()

        # Recreate the combobox values.
        for widget in self.root.winfo_children():
            self._update_grade_combobox(widget, options)

        if current in options:
            self.filter_grade.set(current)
        else:
            self.filter_grade.set("All Grades")

    def _update_grade_combobox(self, widget, options):
        """Find and update grade combobox recursively."""
        if isinstance(widget, ttk.Combobox):
            if widget.cget("textvariable") == str(
                self.filter_grade
            ):
                widget["values"] = options

        for child in widget.winfo_children():
            self._update_grade_combobox(
                child,
                options,
            )

    # --------------------------------------------------------
    # RESET
    # --------------------------------------------------------

    def reset_search(self):
        """Reset search and filters."""
        self.search_text.set("")
        self.filter_grade.set("All Grades")
        self.sort_by.set("Name")
        self.refresh_table()

    # --------------------------------------------------------
    # CLEAR FORM
    # --------------------------------------------------------

    def clear_form(self):
        """Clear all input fields."""
        self.selected_database_id = None

        variables = [
            self.student_id,
            self.first_name,
            self.last_name,
            self.age,
            self.email,
            self.phone,
            self.grade,
            self.average_score,
            self.attendance,
            self.enrollment_date,
        ]

        for variable in variables:
            variable.set("")

        for item in self.table.selection():
            self.table.selection_remove(item)

        self.status_text.set(
            "Form cleared."
        )

    # --------------------------------------------------------
    # CSV EXPORT
    # --------------------------------------------------------

    def export_csv(self):
        """Export displayed students to CSV."""
        if not self.current_rows:
            messagebox.showwarning(
                "Nothing to Export",
                "There are no students to export.",
            )
            return

        file_path = filedialog.asksaveasfilename(
            title="Save Student Data",
            defaultextension=".csv",
            filetypes=[
                ("CSV files", "*.csv"),
                ("All files", "*.*"),
            ],
        )

        if not file_path:
            return

        try:
            with open(
                file_path,
                "w",
                newline="",
                encoding="utf-8",
            ) as file:

                writer = csv.writer(file)

                writer.writerow(
                    [
                        "Student ID",
                        "First Name",
                        "Last Name",
                        "Age",
                        "Email",
                        "Phone",
                        "Grade",
                        "Average Score",
                        "Attendance",
                        "Enrollment Date",
                        "Performance",
                    ]
                )

                for row in self.current_rows:
                    student = self.manager.row_to_student(
                        row
                    )

                    writer.writerow(
                        [
                            student.student_id,
                            student.first_name,
                            student.last_name,
                            student.age,
                            student.email,
                            student.phone,
                            student.grade,
                            student.average_score,
                            student.attendance,
                            student.enrollment_date,
                            student.performance,
                        ]
                    )

            messagebox.showinfo(
                "Export Complete",
                "Student data exported successfully.",
            )

            self.status_text.set(
                f"Exported {len(self.current_rows)} "
                f"student(s)."
            )

        except OSError as error:
            messagebox.showerror(
                "Export Error",
                f"Could not export the file:\n{error}",
            )


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

def main():
    """Start the application."""
    root = tk.Tk()

    # Improve appearance on high-resolution displays.
    try:
        root.tk.call(
            "tk",
            "scaling",
            1.2,
        )
    except tk.TclError:
        pass

    StudentManagementApp(root)

    root.mainloop()


if __name__ == "__main__":
    main()