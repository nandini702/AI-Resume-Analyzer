
from flask import Flask, render_template_string, request
import re

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>AI Resume Analyzer</title>
    <style>
        body {
            font-family: Arial;
            background: #f4f4f9;
            text-align: center;
            padding: 40px;
        }
        .container {
            background: white;
            padding: 30px;
            max-width: 600px;
            margin: auto;
            border-radius: 12px;
            box-shadow: 0 0 10px #ccc;
        }
        textarea {
            width: 90%;
            height: 150px;
            padding: 10px;
            margin: 10px;
        }
        button {
            background: #5b4bdb;
            color: white;
            padding: 12px 25px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
        }
        .result {
            background: #e9e7ff;
            padding: 15px;
            margin-top: 20px;
            border-radius: 8px;
        }
    </style>
</head>
<body>
<div class="container">
    <h1>AI Resume Analyzer</h1>
    <p>Paste your resume and job description below.</p>

    <form method="POST">
        <h3>Resume Text</h3>
        <textarea name="resume" required
        placeholder="Paste your resume here"></textarea>

        <h3>Job Description</h3>
        <textarea name="job" required
        placeholder="Paste job description here"></textarea>

        <br>
        <button type="submit">Analyze Resume</button>
    </form>

    {% if score is not none %}
    <div class="result">
        <h2>Match Score: {{ score }}%</h2>
        <h3>Matched Skills</h3>
        <p>{{ matched }}</p>
        <h3>Missing Skills</h3>
        <p>{{ missing }}</p>
    </div>
    {% endif %}
</div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    score = None
    matched = []
    missing = []

    if request.method == "POST":
        resume = request.form["resume"].lower()
        job = request.form["job"].lower()

        skills = [
            "python", "java", "c++", "html",
            "css", "javascript", "sql", "flask",
            "react", "machine learning", "excel"
        ]

        required = [skill for skill in skills if skill in job]
        matched = [skill for skill in required if skill in resume]
        missing = [skill for skill in required if skill not in resume]

        score = round(
            len(matched) / len(required) * 100
        ) if required else 0

    return render_template_string(
        HTML, score=score, matched=matched, missing=missing
    )

if __name__ == "__main__":
    app.run(debug=True)

