from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import pickle
import numpy as np

app = Flask(__name__)
CORS(app)

# Load ML model
model = pickle.load(open("model.pkl", "rb"))

# -------------------------------
# Home Route (Fix Page Not Found)
# -------------------------------
@app.route("/")
def home():
    return "Smart Study Habit Analyzer Backend Running"


# -------------------------------
# Create Database
# -------------------------------
def init_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


# -------------------------------
# Signup API
# -------------------------------
@app.route("/signup", methods=["POST"])
def signup():

    data = request.get_json()

    username = data["username"]
    password = data["password"]

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO users(username,password) VALUES(?,?)",
        (username, password)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Signup successful"})


# -------------------------------
# Login API
# -------------------------------
@app.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    username = data["username"]
    password = data["password"]

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )

    user = cursor.fetchone()

    conn.close()

    if user:
        return jsonify({"status": "success"})
    else:
        return jsonify({"status": "failed"})


# -------------------------------
# ML Prediction API
# -------------------------------
@app.route("/predict", methods=["POST"])
def predict():

    data = request.get_json()

    studytime = float(data["studytime"])
    absences = float(data["absences"])
    freetime = float(data["freetime"])
    goout = float(data["goout"])
    health = float(data["health"])

    features = np.array([[studytime, absences, freetime, goout, health]])

    prediction = model.predict(features)[0]

    # Productivity detection
    if studytime >= 3 and absences < 5 and goout <= 3:
        productivity = "Productive Study Pattern"
    else:
        productivity = "Unproductive Study Pattern"

    # Recommendations
    recommendations = []

    if studytime < 3:
        recommendations.append("Increase study hours")

    if absences > 5:
        recommendations.append("Attend classes regularly")

    if goout > 3:
        recommendations.append("Reduce social activities")

    if health < 3:
        recommendations.append("Improve sleep and health")

    if len(recommendations) == 0:
        recommendations.append("Your study habits look good!")

    # Study Plan
    if productivity == "Productive Study Pattern":

        study_plan = [
            "Maintain your current study routine",
            "Revise notes regularly",
            "Practice mock tests weekly"
        ]

    else:

        study_plan = [
            "Monday: Study 2 hours",
            "Tuesday: Practice problems",
            "Wednesday: Revise notes",
            "Thursday: Study 2 hours",
            "Friday: Mock test",
            "Saturday: Review mistakes",
            "Sunday: Light revision"
        ]

    return jsonify({
        "Exam_Readiness": round(float(prediction), 2),
        "Productivity": productivity,
        "Recommendations": recommendations,
        "StudyPlan": study_plan
    })


# -------------------------------
# Run Flask Server
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)