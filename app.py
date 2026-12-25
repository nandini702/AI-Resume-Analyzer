
import re
from flask import Flask, render_template, request
from PyPDF2 import PdfReader
from io import BytesIO

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

SKILLS = [
    "python", "java", "c++", "html", "css",
    "javascript", "sql", "flask", "react",
    "machine learning", "excel", "django",
    "php", "mysql", "mongodb", "node.js",
    "typescript", "angular", "git", "github",
    "data analysis", "power bi", "aws",
    "communication", "problem solving"
]

SKILL_ALIASES = {
    "javascript": ["javascript", "java script", "js"],
    "react": ["react", "react.js", "reactjs"],
    "node.js": ["node.js", "nodejs", "node js"],
    "machine learning": ["machine learning", "ml"],
    "c++": ["c++"],
    "html": ["html", "html5"],
    "css": ["css", "css3"],
    "python": ["python", "python3"],
    "sql": ["sql"],
    "django": ["django"],
    "flask": ["flask"]
}

SUGGESTIONS = {
    "python": "Practice Python programming, functions and OOP concepts.",
    "flask": "Learn Flask routing, templates and REST APIs.",
    "react": "Learn React components, props, state and hooks.",
    "django": "Learn Django models, views, templates and ORM.",
    "javascript": "Practice JavaScript DOM manipulation and ES6.",
    "html": "Learn semantic HTML5 and accessible forms.",
    "css": "Practice CSS Flexbox, Grid and responsive design.",
    "sql": "Practice SQL joins, queries and database design.",
    "java": "Practice Java OOP, collections and exception handling.",
    "machine learning": "Study supervised learning and basic ML algorithms.",
    "excel": "Practice Excel formulas, charts and pivot tables.",
    "php": "Learn PHP fundamentals and database connectivity.",
    "mysql": "Practice MySQL queries and database management.",
    "mongodb": "Learn MongoDB collections and CRUD operations.",
    "node.js": "Learn Node.js and backend API development.",
    "typescript": "Learn TypeScript types, interfaces and functions.",
    "angular": "Learn Angular components, services and routing.",
    "git": "Practice Git commits, branches and version control.",
    "github": "Practice GitHub repositories and collaboration.",
    "data analysis": "Practice data cleaning and data visualization.",
    "power bi": "Learn Power BI dashboards and data modelling.",
    "aws": "Learn AWS fundamentals and cloud deployment.",
    "communication": "Practice professional communication skills.",
    "problem solving": "Practice coding problems and logical reasoning."
}


def has_skill(text, skill):
    aliases = SKILL_ALIASES.get(skill, [skill])

    for alias in aliases:
        pattern = r'(?<![a-z0-9])' + re.escape(alias) + r'(?![a-z0-9])'
        if re.search(pattern, text, re.IGNORECASE):
            return True

    return False


@app.route("/", methods=["GET", "POST"])
def home():

    score = None
    matched = []
    missing = []
    suggestions = []
    error = ""
    resume_text = ""
    job_text = ""

    if request.method == "POST":

        resume_text = request.form.get("resume", "")
        job_text = request.form.get("job", "")

        resume_file = request.files.get("resume_file")
        if resume_file and resume_file.filename:

            if not resume_file.filename.lower().endswith(".pdf"):
                error = "Please upload a PDF file."

            else:
                try:
                    pdf_reader = PdfReader(BytesIO(resume_file.read()))

                    resume_text = ""

                    for page in pdf_reader.pages:
                        page_text = page.extract_text()

                        if page_text:
                            resume_text += page_text + "\n"

                    if not resume_text.strip():
                        error = "No readable text found in PDF. Please paste resume text."

                except Exception as e:
                    error = f"Unable to read PDF: {str(e)}"

                except Exception:
                    error = "Unable to read PDF. Please upload a valid text-based PDF."

        if not error:

            if not resume_text.strip():
                error = "Please upload your resume or paste resume text."

            elif not job_text.strip():
                error = "Please enter a job description."

            else:

                resume = resume_text.lower()
                job = job_text.lower()

                required = [
                    skill for skill in SKILLS
                    if has_skill(job, skill)
                ]

                matched = [
                    skill for skill in required
                    if has_skill(resume, skill)
                ]

                missing = [
                    skill for skill in required
                    if not has_skill(resume, skill)
                ]

                suggestions = [
                    SUGGESTIONS.get(
                        skill,
                        f"Learn and practice {skill} with practical projects."
                    )
                    for skill in missing
                ]

                if required:
                    score = round(
                        len(matched) / len(required) * 100, 1
                    )
                else:
                    score = 0

    return render_template(
        "index.html",
        score=score,
        matched=matched,
        missing=missing,
        suggestions=suggestions,
        error=error,
        resume_text=resume_text,
        job_text=job_text
    )


if __name__ == "__main__":
    app.run()
