from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import os
import re

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Temporary storage for results
student_results = []

# ✅ Define Grade to Point Mapping (KTU)
GRADE_POINTS = {"O": 10, "A+": 9, "A": 8, "B+": 7, "B": 6, "C": 5, "P": 4, "F": 0, "FE": 0, "I": 0, "Absent": 0, "TBP": 0}

# ✅ Function to Calculate SGPA from Extracted Grades
def calculate_sgpa(grades):
    total_credits = len(grades) * 3  # Assuming 3 credits per subject
    total_grade_points = sum(GRADE_POINTS.get(grade, 0) * 3 for grade in grades)

    return round(total_grade_points / total_credits, 2) if total_credits > 0 else 0.0

# ✅ Upload and Process Excel File
@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    try:
        # Read Excel file without assuming header row
        df = pd.read_excel(file_path, header=None)

        # 🔹 Locate the start of student result data
        register_row_index = df[df.apply(lambda row: row.astype(str).str.contains("Register No").any(), axis=1)].index[0]

        # Extract only the rows containing student results
        df = df.iloc[register_row_index + 1:].reset_index(drop=True)

        # ✅ Dynamically detect column count
        num_columns = len(df.columns)
        column_names = ["Register No"] + [f"Course {i}" for i in range(1, num_columns)]  # Assign dynamic column names
        df.columns = column_names

        # ✅ Process Data
        global student_results
        student_results = []

        for _, row in df.iterrows():
            register_number = str(row["Register No"]).strip()

            course_data = " ".join(str(row[col]) for col in df.columns[1:] if pd.notna(row[col]))

            # Extract subject codes and grades using regex (Assumes format like "CS201 (A+)")
            grades = re.findall(r"\(([^)]+)\)", course_data)  # Extract grades from parentheses
            failed_subjects = [subject.split("(")[0].strip() for subject in course_data.split(",") if any(grade in subject for grade in ["(F)", "(FE)", "(I)", "(Absent)"])]

            sgpa = calculate_sgpa(grades)

            # ✅ Mark if the student passed
            passed = "Yes" if not failed_subjects else "No"

            student = {
                "registerNumber": register_number,
                "failedSubjects": failed_subjects,
                "sgpa": sgpa,
                "passed": passed,
                "cgpa": 0.0  # CGPA Calculation can be added later
            }
            student_results.append(student)

        # ✅ Compute Statistics
        total_students = len(student_results)
        failed_students = sum(1 for student in student_results if student["failedSubjects"])
        passed_students = total_students - failed_students
        pass_percentage = round((passed_students / total_students) * 100, 2)

        return jsonify({
            "message": "File processed successfully!",
            "totalStudents": total_students,
            "failedStudents": failed_students,
            "passedStudents": passed_students,
            "passPercentage": pass_percentage,
            "results": student_results
        })

    except Exception as e:
        return jsonify({"error": f"Error processing file: {str(e)}"}), 500

# ✅ Get Processed Results
@app.route("/results", methods=["GET"])
def get_results():
    return jsonify({
        "totalStudents": len(student_results),
        "failedStudents": sum(1 for student in student_results if student["failedSubjects"]),
        "passedStudents": len(student_results) - sum(1 for student in student_results if student["failedSubjects"]),
        "passPercentage": round(((len(student_results) - sum(1 for student in student_results if student["failedSubjects"])) / len(student_results)) * 100, 2),
        "results": student_results
    })

# ✅ Faculty's Previous Results Page
@app.route("/faculty-previous-results", methods=["GET"])
def faculty_previous_results():
    total_students = len(student_results)
    failed_students = sum(1 for student in student_results if student["failedSubjects"])
    passed_students = total_students - failed_students
    pass_percentage = round((passed_students / total_students) * 100, 2)

    return jsonify({
        "totalStudents": total_students,
        "failedStudents": failed_students,
        "passedStudents": passed_students,
        "passPercentage": pass_percentage,
        "results": student_results
    })

# ✅ Start Server
if __name__ == "__main__":
    app.run(debug=True, port=5000)
