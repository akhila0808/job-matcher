import sys
import os
import pdfplumber
import docx

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from flask import Flask, request, jsonify, render_template, send_file
from utils.process import match_resume

app = Flask(__name__, template_folder="../templates")

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def read_file(filepath):
    try:
        if filepath.endswith(".txt"):
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()

        elif filepath.endswith(".pdf"):
            text = ""
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() or ""
            return text

        elif filepath.endswith(".docx"):
            doc = docx.Document(filepath)
            return "\n".join([p.text for p in doc.paragraphs])

        return ""
    except:
        return ""


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/match", methods=["POST"])
def match():
    try:
        job_desc = request.form.get("jobDescription", "")
        files = request.files.getlist("resumes")

        results = []

        for file in files:
            filepath = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(filepath)

            text = read_file(filepath)

            result = match_resume(job_desc, text)

            results.append({
                "fileName": file.filename,
                "score": result["score"],
                "strengths": result["matched"],
                "missing": result["missing"]
            })

        results = sorted(results, key=lambda x: x["score"], reverse=True)

        avg_score = sum(r["score"] for r in results) / len(results)
        best_score = results[0]["score"]

        # Save report
        with open("report.txt", "w") as f:
            for r in results:
                f.write(f"{r['fileName']} - {r['score']}%\n")

        return jsonify({
            "results": results,
            "averageScore": round(avg_score),
            "bestScore": best_score,
            "totalResumes": len(results)
        })

    except Exception as e:
        print("ERROR:", e)
        return jsonify({"error": "Server error"}), 500


@app.route("/download")
def download():
    return send_file("report.txt", as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)