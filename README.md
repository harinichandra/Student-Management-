# Python Student Management API

## Requirements
- Python 3.10+
- pip

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment (recommended):
   - Windows: `py -m venv .venv`
   - Windows PowerShell: `.venv\\Scripts\\Activate.ps1`
3. Install packages:
   `pip install -r requirements.txt`
4. Start the API:
   `uvicorn main:app --reload`
5. Open Swagger documentation:
   `http://127.0.0.1:8000/docs`

The `students.db` database is created automatically when the app starts.
The JSON backup is created when you call `GET /export/students`.

## Endpoints
- `POST /students` - add a student
- `GET /students` - list students
- `GET /students/{student_id}` - get one student
- `PUT /students/{student_id}` - update a student
- `DELETE /students/{student_id}` - delete a student
- `GET /students/topper/list` - top three students
- `GET /export/students` - export records to JSON
- `GET /students/async/report` - asynchronous report

## Example request body
{
  "name": "Jancy",
  "age": 25,
  "marks": 95,
  "subjects": ["Python", "Angular", "MySQL"]
}
