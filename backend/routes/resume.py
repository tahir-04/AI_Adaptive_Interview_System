from fastapi import APIRouter, UploadFile, File
from services.extractor import extract_text
from services.similarity import compute_similarity
from services.skill_extractor import extract_skills_llm
from services.skill_gap import analyze_skill_gap
from services.feedback_generator import generate_feedback
import shutil

router = APIRouter()

THRESHOLD = 0.65  # ✅ define threshold

@router.post("/analyze")
async def analyze_resume(
    resume: UploadFile = File(...),
    jd: UploadFile = File(...)
):
    # Save files
    with open(f"data/{resume.filename}", "wb") as f:
        shutil.copyfileobj(resume.file, f)

    with open(f"data/{jd.filename}", "wb") as f:
        shutil.copyfileobj(jd.file, f)

    # Extract text
    resume_text = extract_text(f"data/{resume.filename}", resume.filename)
    jd_text = extract_text(f"data/{jd.filename}", jd.filename)

    # Step 1: Similarity
    score = compute_similarity(resume_text, jd_text)

    # Step 2: Extract skills
    resume_skills = extract_skills_llm(resume_text)
    jd_skills = extract_skills_llm(jd_text)

    # Step 3: Skill gap
    matched, missing = analyze_skill_gap(resume_skills, jd_skills)

    # Step 4: Generate feedback
    feedback = generate_feedback(
        resume_text,
        jd_text,
        missing,
        score
    )

    # ✅ Step 5: Threshold decision
    if score < THRESHOLD:
        return {
            "status": "rejected",  # ❌ not eligible
            "similarity_score": round(score, 2),
            "missing_skills": missing,
            "feedback": feedback
        }

    else:
        return {
            "status": "accepted",  # ✅ eligible
            "similarity_score": round(score, 2),
            "matched_skills": matched,
            "missing_skills": missing,
            "feedback": feedback,
            "resume_text":resume_text,
            "jd_text":jd_text
        }