from fastapi import APIRouter
from services.answer_evaluator import evaluate_answer
from services.question_generator import generate_question

router = APIRouter()

@router.post("/next-question")
async def next_question(data: dict):
    question = data.get("question")
    answer = data.get("answer")
    resume = data.get("resume")
    jd = data.get("jd")
    difficulty = data.get("difficulty", "medium")

    # Step 1: Evaluate answer
    evaluation = evaluate_answer(question, answer)

    # Step 2: Adjust difficulty
    if "increase" in evaluation.lower():
        difficulty = "hard"
    elif "decrease" in evaluation.lower():
        difficulty = "easy"

    # Step 3: Generate next question
    next_q = generate_question(resume, jd, difficulty)

    return {
        "evaluation": evaluation,
        "next_question": next_q,
        "difficulty": difficulty
    }