
import re
from io import BytesIO

from flask import Flask, render_template, request
import pymupdf
import pytesseract
from PIL import Image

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
    "python": "Practice Python basics, functions, OOP and build small projects.",
    "flask": "Learn Flask routing, templates, forms and database integration.",
    "react": "Learn React components, props, state and hooks.",
    "django": "Learn Django models, views, templates and authentication.",
    "javascript": "Practice JavaScript functions, DOM manipulation and events.",
    "html": "Learn semantic HTML, forms, tables and page structure.",
    "css": "Practice CSS layouts, Flexbox, Grid and responsive design.",
    "sql": "Practice SQL queries, joins, grouping and subqueries.",
    "java": "Learn Java OOP, collections and exception handling.",
    "machine learning": "Study ML algorithms and build practical ML projects.",
    "excel": "Practice formulas, charts, pivot tables and data cleaning.",
    "php": "Learn PHP syntax, forms and database connectivity.",
    "mysql": "Practice MySQL queries, joins and database management.",
    "mongodb": "Learn MongoDB documents, collections and CRUD operations.",
    "node.js": "Practice Node.js, Express and REST APIs.",
    "typescript": "Learn TypeScript types, interfaces and functions.",
    "angular": "Practice Angular components, services and routing.",
    "git": "Learn Git commits, branches, merge and version control.",
    "github": "Practice GitHub repositories, pull requests and collaboration.",
    "data analysis": "Practice data cleaning, analysis and visualization.",
    "power bi": "Learn dashboards, data modeling and DAX basics.",
    "aws": "Study AWS cloud fundamentals and core services.",
    "communication": "Improve communication through presentations and group discussions.",
    "problem solving": "Practice coding problems and logical reasoning regularly."
}


def has_skill(text, skill):
    aliases = SKILL_ALIASES.get(skill, [skill])

    for alias in aliases:
        pattern = r'(?<![a-z0-9])' + re.escape(alias) + r'(?![a-z0-9])'

        if re.search(pattern, text, re.IGNORECASE):
            return True

    return False



def extract_pdf_text(pdf_bytes):
    resume_text = ""

    with pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf"
    ) as pdf_document:

        for page in pdf_document:
            page_text = page.get_text()

            if not page_text.strip():

                # Render PDF page in low resolution and grayscale
                pix = page.get_pixmap(
                    dpi=72,
                    colorspace=pymupdf.csGRAY,
                    alpha=False
                )

                image_bytes = pix.tobytes("png")
                del pix

                with Image.open(BytesIO(image_bytes)) as image:

                    # Reduce image size to save memory
                    image.thumbnail((1000, 1000))

                    page_text = pytesseract.image_to_string(
                        image,
                        lang="eng",
                        config="--oem 1 --psm 6",
                        timeout=120
                    )

                del image_bytes

            resume_text += page_text + "\n"

    return resume_text




@app.route("/", methods=["GET", "POST"])
def home():

    score = None
    matched = []
    missing = []
    suggestions = []
    error = None
    resume_text = ""
    job_text = ""

    if request.method == "POST":

        resume_text = request.form.get("resume_text", "")
        job_text = request.form.get("job_text", "")

        resume_file = request.files.get("resume_file")

        if resume_file and resume_file.filename:

            if not resume_file.filename.lower().endswith(".pdf"):
                error = "Please upload a PDF file."

            else:
                try:
                    pdf_bytes = resume_file.read()

                    if not pdf_bytes:
                        error = "The uploaded PDF is empty."
                    else:
                        resume_text = extract_pdf_text(pdf_bytes)

                        if not resume_text.strip():
                            error = "Could not extract text from PDF."

                except Exception as e:
                    error = f"Unable to read PDF: {str(e)}"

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
