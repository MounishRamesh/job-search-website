import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
from pymongo import MongoClient
from logic.ranking_logic import process_and_insert, search_jobs, get_skill_counts, has_jobs
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
client = MongoClient(MONGODB_URI)
db = client["job_search_analysis"]
jobs_col = db["jobs"]

app = Flask(__name__, static_folder="../frontend/dist", static_url_path="/")
CORS(app)

@app.route("/upload", methods=["POST"])
def upload():
    f = request.files.get("file")
    if not f:
        return jsonify({"error":"No file uploaded"}), 400
    filename = f.filename
    # read into pandas
    try:
        if filename.lower().endswith(".csv"):
            df = pd.read_csv(f)
        elif filename.lower().endswith((".xls", ".xlsx")):
            df = pd.read_excel(f)
        elif filename.lower().endswith(".json"):
            df = pd.read_json(f)
        else:
            return jsonify({"error":"Unsupported file type"}), 400
    except Exception as e:
        return jsonify({"error":"Failed to parse file", "details": str(e)}), 400

    # process and insert into MongoDB (dedupe + normalization)
    inserted_count = process_and_insert(df, jobs_col)
    return jsonify({"message":"Dataset loaded: " + filename, "inserted": inserted_count})

@app.route("/search")
def search():
    if not has_jobs(jobs_col):
        return jsonify({"error":"No Database Found"}), 404
    skill = request.args.get("skill", "").strip()
    location = request.args.get("location", "").strip()
    experience = request.args.get("experience", "").strip()
    page = int(request.args.get("page", "1"))
    per_page = int(request.args.get("per_page", "20"))
    res = search_jobs(jobs_col, skill=skill, location=location, experience=experience, page=page, per_page=per_page)
    return jsonify(res)

@app.route("/about")
def about():
    content = {
        "title":"About",
        "content":"A job analysis project on LinkedIn typically involves conducting a thorough examination of a specific job role listed on the LinkedIn platform. The aim of this project is to scrape LinkedIn jobs website, analyze it and build a web-page to show insights generated from it."
    }
    return jsonify(content)

@app.route("/skill_counts")
def skill_counts():
    if not has_jobs(jobs_col):
        return jsonify({"error":"No Database Found"}), 404
    return jsonify(get_skill_counts(jobs_col))

# Serve frontend (optional)
@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path):
    # If dist exists, serve static files
    dist = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
    if path != "" and os.path.exists(os.path.join(dist, path)):
        return send_from_directory(dist, path)
    if os.path.exists(os.path.join(dist, "index.html")):
        return send_from_directory(dist, "index.html")
    return jsonify({"status":"backend running"})

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
