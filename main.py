from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import pdfplumber
from sentence_transformers import SentenceTransformer, util

app = FastAPI()

# CORS FIX
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load NLP model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Skills database (you can expand this)
skills_list = [
    "python","java","c++","html","css","javascript",
    "react","node","sql","mysql","machine learning",
    "deep learning","nlp","data analysis","aws","docker",
    "kubernetes","git","pandas","numpy","tensorflow",
    "pytorch","opencv","arduino"
]


@app.post("/analyze")
async def analyze(resume: UploadFile = File(...), job_description: str = Form(...)):

    # Extract resume text
    resume_text = ""

    with pdfplumber.open(resume.file) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                resume_text += text.lower()

    jd_text = job_description.lower()

    # ---------------------------
    # 1️⃣ Semantic Similarity
    # ---------------------------

    resume_embedding = model.encode(resume_text)
    jd_embedding = model.encode(jd_text)

    semantic_score = float(util.cos_sim(resume_embedding, jd_embedding))

    # ---------------------------
    # 2️⃣ Skill Matching
    # ---------------------------

    resume_skills = []
    jd_skills = []

    for skill in skills_list:
        if skill in resume_text:
            resume_skills.append(skill)

        if skill in jd_text:
            jd_skills.append(skill)

    matched_skills = list(set(resume_skills) & set(jd_skills))
    missing_skills = list(set(jd_skills) - set(resume_skills))

    if len(jd_skills) == 0:
        skill_score = 0
    else:
        skill_score = len(matched_skills) / len(jd_skills)

    # ---------------------------
    # 3️⃣ Final Score
    # ---------------------------

    final_score = (0.7 * semantic_score) + (0.3 * skill_score)

    final_score = final_score * 100

    return {
        "match_score": round(final_score,2),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills
    }