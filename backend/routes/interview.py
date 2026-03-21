from fastapi import APIRouter
from services.question_generator import generate_question

router = APIRouter()

@router.post("/generate-question")
async def get_question(data: dict):
    resume = data.get("resume")
    jd = data.get("jd")
    difficulty = data.get("difficulty", "medium")

    question = generate_question(resume, jd, difficulty)

    return {
        "question": question
    }