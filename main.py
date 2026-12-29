import asyncio
import json
import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


app = FastAPI(title="Student Management API")

DB_NAME = "students.db"
BACKUP_FILE = "students_backup.json"
GRADE_LIMITS = (90, 75, 50)


def calculate_grade(marks: float) -> str:
    if marks >= GRADE_LIMITS[0]:
        return "A"
    elif marks >= GRADE_LIMITS[1]:
        return "B"
    elif marks >= GRADE_LIMITS[2]:
        return "C"
    return "Fail"


class DatabaseManager:
    def connect(self):
        return sqlite3.connect(DB_NAME)


class StudentService(DatabaseManager):
    def __init__(self):
        self.create_table()

    def create_table(self):
        with self.connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    marks REAL NOT NULL,
                    subjects TEXT NOT NULL
                )
            """)

    def add_student(self, student):
        subjects = sorted(set(student.subjects))
        with self.connect() as connection:
            cursor = connection.execute("""
                INSERT INTO students (name, age, marks, subjects)
                VALUES (?, ?, ?, ?)
            """, (
                student.name,
                student.age,
                student.marks,
                json.dumps(subjects)
            ))
            return cursor.lastrowid

    def get_all_students(self):
        with self.connect() as connection:
            connection.row_factory = sqlite3.Row
            rows = connection.execute(
                "SELECT * FROM students ORDER BY id"
            ).fetchall()

        students = [dict(row) for row in rows]
        for student in students:
            student["subjects"] = json.loads(student["subjects"])
            student["grade"] = calculate_grade(student["marks"])
        return students

    def get_student(self, student_id):
        for student in self.get_all_students():
            if student["id"] == student_id:
                return student
        return None

    def update_student(self, student_id, student):
        subjects = sorted(set(student.subjects))
        with self.connect() as connection:
            cursor = connection.execute("""
                UPDATE students
                SET name = ?, age = ?, marks = ?, subjects = ?
                WHERE id = ?
            """, (
                student.name,
                student.age,
                student.marks,
                json.dumps(subjects),
                student_id
            ))
            return cursor.rowcount

    def delete_student(self, student_id):
        with self.connect() as connection:
            cursor = connection.execute(
                "DELETE FROM students WHERE id = ?",
                (student_id,)
            )
            return cursor.rowcount


class Student(BaseModel):
    name: str = Field(min_length=2)
    age: int = Field(gt=0, le=100)
    marks: float = Field(ge=0, le=100)
    subjects: list[str] = Field(default_factory=list)


service = StudentService()


@app.post("/students", status_code=201)
def add_student(student: Student):
    student_id = service.add_student(student)
    return {
        "message": "Student added successfully",
        "student_id": student_id
    }


@app.get("/students")
def get_students():
    students = service.get_all_students()
    return {"total": len(students), "students": students}


@app.get("/students/topper/list")
def get_topper():
    students = service.get_all_students()
    students.sort(
        key=lambda student: student["marks"],
        reverse=True
    )
    return students[:3]


@app.get("/students/{student_id}")
def get_student(student_id: int):
    student = service.get_student(student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    updated = service.update_student(student_id, student)
    if updated == 0:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"message": "Student updated successfully"}


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    deleted = service.delete_student(student_id)
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"message": "Student deleted successfully"}


@app.get("/export/students")
def export_students():
    students = service.get_all_students()
    try:
        with open(BACKUP_FILE, "w", encoding="utf-8") as file:
            json.dump(students, file, indent=4)
    except OSError:
        raise HTTPException(
            status_code=500,
            detail="Could not create backup file"
        )
    return {"message": "Backup created successfully"}


@app.get("/students/async/report")
async def async_report():
    # SQLite work is synchronous, so run it in a worker thread.
    students = await asyncio.to_thread(service.get_all_students)
    average = (
        sum(student["marks"] for student in students) / len(students)
        if students else 0
    )
    return {
        "total_students": len(students),
        "average_marks": round(average, 2)
    }
