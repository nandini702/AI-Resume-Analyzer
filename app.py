

from flask import Flask, render_template_string, request
from PyPDF2 import PdfReader
import re
from io import BytesIO

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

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
        input[type=file] {
            margin: 15px;
        }
        .result {
            background: #e9e7ff;
            padding: 15px;
            margin-top: 20px;
            border-radius: 8px;
        }
        .error {
            color: red;
            margin: 15px;
        }
    </style>
</head>
<body>
<div class="container">
    <h1>AI Resume Analyzer</h1>
    <p>Upload your resume or paste your resume text.</p>

    <form method="POST" enctype="multipart/form-data">

        <h3>Upload Resume (PDF)</h3>
        <input type="file" name="resume_file"
               accept=".pdf,application/pdf">

        <h3>OR Resume Text</h3>
        <textarea name="resume"
        placeholder="Paste your resume here">{{ resume_text }}</textarea>

        <h3>Job Description</h3>
        <textarea name="job" required
        placeholder="Paste job description here">{{ job_text }}</textarea>

        <br>
        <button type="submit">Analyze Resume</button>
    </form>

    {% if error %}
        <p class="error">{{ error }}</p>
    {% endif %}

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
    error = ""
    resume_text = ""
    job_text = ""

    if request.method == "POST":

        resume_text = request.form.get("resume", "")
        job_text = request.form.get("job", "")

        uploaded_file = request.files.get("resume_file")

        if uploaded_file and uploaded_file.filename:

            if not uploaded_file.filename.lower().endswith(".pdf"):
                error = "Please upload a PDF file."

            else:
                try:
                    pdf = PdfReader(BytesIO(uploaded_file.read()))
                    resume_text = " ".join(
                        page.extract_text() or ""
                        for page in pdf.pages
                    )

                    if not resume_text.strip():
                        error = "No readable text found in PDF. Try a text-based PDF."

                except Exception:
                    error = "Unable to read PDF. Please upload a valid PDF."

        if not error:
            if not resume_text.strip():
                error = "Please paste resume text or upload a PDF."

            elif not job_text.strip():
                error = "Please enter a job description."

            else:
                resume = resume_text.lower()
                job = job_text.lower()

                skills = [
                    "python", "java", "c++", "html",
                    "css", "javascript", "sql", "flask",
                    "react", "machine learning", "excel"
                ]

                required = [
                    skill for skill in skills if skill in job
                ]

                matched = [
                    skill for skill in required if skill in resume
                ]

                missing = [
                    skill for skill in required if skill not in resume
                ]

                score = round(
                    len(matched) / len(required) * 100
                ) if required else 0

    return render_template_string(
        HTML,
        score=score,
        matched=matched,
        missing=missing,
        error=error,
        resume_text=resume_text,
        job_text=job_text
    )


if __name__ == "__main__":
    app.run(debug=True)

