from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

API_KEY = "student123"
DATABASE = "students.db"


# Database connection
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def initialize_database():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        )
    """)

    conn.commit()
    conn.close()


# API authentication
def check_auth():
    key = request.headers.get("X-API-Key")
    return key == API_KEY


# Home route
@app.route("/")
def home():
    return jsonify({
        "message": "Student Management REST API is running!"
    })


# Add student
@app.route("/students", methods=["POST"])
def add_student():
    if not check_auth():
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON data required"}), 400

    name = data.get("name")
    department = data.get("department")
    email = data.get("email")

    if not all(isinstance(v, str) and v.strip()
               for v in [name, department, email]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_db()

    try:
        cursor = conn.execute(
            "INSERT INTO students (name, department, email) VALUES (?, ?, ?)",
            (name.strip(), department.strip(), email.strip())
        )
        conn.commit()

        return jsonify({
            "message": "Student added successfully",
            "student_id": cursor.lastrowid
        }), 201

    except sqlite3.IntegrityError:
        return jsonify({"error": "Email already exists"}), 409

    finally:
        conn.close()


# View all students
@app.route("/students", methods=["GET"])
def get_students():
    if not check_auth():
        return jsonify({"error": "Unauthorized"}), 401

    conn = get_db()
    students = conn.execute(
        "SELECT * FROM students"
    ).fetchall()
    conn.close()

    return jsonify([dict(row) for row in students])


# View one student
@app.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    if not check_auth():
        return jsonify({"error": "Unauthorized"}), 401

    conn = get_db()
    student = conn.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()
    conn.close()

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    return jsonify(dict(student))


# Update student
@app.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    if not check_auth():
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON data required"}), 400

    name = data.get("name")
    department = data.get("department")
    email = data.get("email")

    if not all(isinstance(v, str) and v.strip()
               for v in [name, department, email]):
        return jsonify({"error": "All fields are required"}), 400

    conn = get_db()

    try:
        cursor = conn.execute("""
            UPDATE students
            SET name = ?, department = ?, email = ?
            WHERE id = ?
        """, (name.strip(), department.strip(),
              email.strip(), student_id))

        conn.commit()

        if cursor.rowcount == 0:
            return jsonify({"error": "Student not found"}), 404

        return jsonify({"message": "Student updated successfully"})

    except sqlite3.IntegrityError:
        return jsonify({"error": "Email already exists"}), 409

    finally:
        conn.close()


# Delete student
@app.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    if not check_auth():
        return jsonify({"error": "Unauthorized"}), 401

    conn = get_db()

    cursor = conn.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Student not found"}), 404

    return jsonify({"message": "Student deleted successfully"})


if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)