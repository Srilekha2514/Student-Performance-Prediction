from flask import Flask, render_template, request, send_file
import pandas as pd
from sklearn.linear_model import LinearRegression
from reportlab.pdfgen import canvas
import io

app = Flask(__name__)

# Load Dataset
data = pd.read_csv("student_data.csv")

# Features and Target
X = data[["Attendance", "StudyHours", "PreviousMarks", "AssignmentScore"]]
y = data["FinalMarks"]

# Train Model
model = LinearRegression()
model.fit(X, y)

# Store latest prediction
latest_result = {}

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    global latest_result

    # Get Form Data
    name = request.form["name"]
    attendance = float(request.form["attendance"])
    study_hours = float(request.form["study_hours"])
    previous_marks = float(request.form["previous_marks"])
    assignment_score = float(request.form["assignment_score"])

    # Prediction
    prediction = model.predict([[attendance, study_hours, previous_marks, assignment_score]])
    marks = round(prediction[0], 2)

    # Grade
    if marks >= 90:
        grade = "A+"
    elif marks >= 80:
        grade = "A"
    elif marks >= 70:
        grade = "B"
    elif marks >= 60:
        grade = "C"
    else:
        grade = "Fail"

    # Pass / Fail
    if marks >= 40:
        status = "PASS"
    else:
        status = "FAIL"

    # Recommendation
    if marks >= 90:
        recommendation = "Excellent Performance! Keep it up."
    elif marks >= 80:
        recommendation = "Very Good. Revise regularly."
    elif marks >= 70:
        recommendation = "Good. Practice more to improve."
    elif marks >= 60:
        recommendation = "Need more focus on studies."
    else:
        recommendation = "Increase study hours and improve attendance."

    # Save latest result
    latest_result = {
        "name": name,
        "attendance": attendance,
        "study_hours": study_hours,
        "previous_marks": previous_marks,
        "assignment_score": assignment_score,
        "prediction": marks,
        "grade": grade,
        "status": status,
        "recommendation": recommendation
    }

    return render_template(
        "result.html",
        name=name,
        attendance=attendance,
        study_hours=study_hours,
        previous_marks=previous_marks,
        assignment_score=assignment_score,
        prediction=marks,
        grade=grade,
        status=status,
        recommendation=recommendation
    )


@app.route("/download_pdf")
def download_pdf():

    buffer = io.BytesIO()

    pdf = canvas.Canvas(buffer)

    pdf.setTitle("Student Performance Report")

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(150, 800, "Student Performance Report")

    pdf.setFont("Helvetica", 12)

    pdf.drawString(50, 760, f"Student Name : {latest_result.get('name', '')}")
    pdf.drawString(50, 735, f"Attendance : {latest_result.get('attendance', '')}%")
    pdf.drawString(50, 710, f"Study Hours : {latest_result.get('study_hours', '')}")
    pdf.drawString(50, 685, f"Previous Marks : {latest_result.get('previous_marks', '')}")
    pdf.drawString(50, 660, f"Assignment Score : {latest_result.get('assignment_score', '')}")

    pdf.drawString(50, 620, f"Predicted Marks : {latest_result.get('prediction', '')}")
    pdf.drawString(50, 595, f"Grade : {latest_result.get('grade', '')}")
    pdf.drawString(50, 570, f"Status : {latest_result.get('status', '')}")

    pdf.drawString(50, 530, "Recommendation :")
    pdf.drawString(70, 510, latest_result.get("recommendation", ""))

    pdf.save()

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="Student_Report.pdf",
        mimetype="application/pdf"
    )


if __name__ == "__main__":
    app.run(debug=True)