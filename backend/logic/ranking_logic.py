import re
from pymongo import ASCENDING, DESCENDING
from bson import ObjectId

def normalize_text(s):
    if s is None:
        return ""
    return re.sub(r'\s+', ' ', str(s)).strip()

def split_skills(skills_field):
    if not skills_field:
        return []
    if isinstance(skills_field, list):
        return [normalize_text(s).lower() for s in skills_field if s]
    s = str(skills_field)
    parts = re.split(r'[;,|/]+', s)
    return [p.strip().lower() for p in parts if p.strip()]

def dedupe_key(doc):
    return (normalize_text(doc.get("title","")).lower(),
            normalize_text(doc.get("company","")).lower(),
            normalize_text(doc.get("location","")).lower())

def process_and_insert(df, col):
    # Expected columns: title, company, location, skills, experience, salary, description
    count_inserted = 0
    seen = set()
    records = []
    for _, row in df.fillna("").iterrows():
        doc = {
            "title": normalize_text(row.get("title") or row.get("Job Title") or row.get("job_title")),
            "company": normalize_text(row.get("company") or row.get("Company")),
            "location": normalize_text(row.get("location") or row.get("Location")),
            "skills_raw": normalize_text(row.get("skills") or row.get("Skills") or ""),
            "skills": split_skills(row.get("skills") or row.get("Skills") or ""),
            "experience": normalize_text(row.get("experience") or row.get("Experience") or ""),
            "salary": normalize_text(row.get("salary") or row.get("Salary") or ""),
            "description": normalize_text(row.get("description") or row.get("Description") or "")
        }
        key = dedupe_key(doc)
        if key in seen:
            continue
        seen.add(key)
        records.append(doc)
    if records:
        # Optional: you can clear collection before inserting to "replace dataset"
        # For persistence and replace semantics, we remove existing docs and insert new ones
        col.delete_many({})  # replace entire collection
        col.insert_many(records)
        count_inserted = len(records)
    return count_inserted

def has_jobs(col):
    return col.count_documents({}) > 0

def score_job(doc, skill_terms):
    # Simple ranking: +10 if skill present, +points for experience numbers, salary if numeric
    score = 0
    skills = doc.get("skills", [])
    for t in skill_terms:
        if any(t in s for s in skills):
            score += 10
    # experience heuristic: extract digits
    exp = doc.get("experience","")
    m = re.search(r'(\d+)', exp)
    if m:
        val = int(m.group(1))
        # prefer lower experience for freshers
        score += max(0, 10 - val)
    # salary heuristic (not robust)
    sal = doc.get("salary","")
    m2 = re.search(r'\d{2,}', sal.replace(',',''))
    if m2:
        score += min(10, int(m2.group(0))//10000)
    return score

def search_jobs(col, skill="", location="", experience="", page=1, per_page=20):
    q = {}
    if location:
        q["location"] = {"$regex": re.escape(location), "$options": "i"}
    if experience:
        q["experience"] = {"$regex": re.escape(experience), "$options": "i"}
    docs = list(col.find(q))
    skill_terms = [t.strip().lower() for t in skill.split() if t.strip()]
    # ranking
    scored = []
    for d in docs:
        score = score_job(d, skill_terms) if skill_terms else 0
        d["_id"] = str(d["_id"])
        d["score"] = score
        scored.append(d)
    # sort by score desc then company asc
    scored.sort(key=lambda x: (-x["score"], x.get("company","")))
    total = len(scored)
    # pagination
    start = (page-1)*per_page
    end = start + per_page
    items = scored[start:end]
    return {"total": total, "page": page, "per_page": per_page, "items": items}

def get_skill_counts(col, top_n=20):
    pipeline = [
        {"$project": {"skills": 1}},
        {"$unwind": "$skills"},
        {"$group": {"_id": "$skills", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": top_n}
    ]
    res = list(col.aggregate(pipeline))
    return [{"skill": r["_id"], "count": r["count"]} for r in res]
