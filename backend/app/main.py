from __future__ import annotations

from pathlib import Path
import uuid

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.models import (
    AdaptiveQuestionRequest,
    AdaptiveQuestionResponse,
    FeedbackResponse,
    ParsePairResponse,
    ParsedDocument,
    SimilarityResponse,
    SpeechAnalysisResponse,
    VideoAnalysisResponse,
)
from app.services.interview_engine import AdaptiveInterviewEngine
from app.services.nlp import calculate_similarity, decision_from_threshold
from app.services.parser import ProfileParser
from app.services.speech_analysis import sentiment_from_transcript, synthesize_feedback_audio, transcribe_audio
from app.services.video_analysis import analyze_video

app = FastAPI(title="AI Adaptive Interview Platform", version="1.0.0")
engine = AdaptiveInterviewEngine()
parser = ProfileParser()

BASE_DIR = Path(__file__).resolve().parents[1]
UPLOAD_DIR = BASE_DIR / "data"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}




@app.post("/api/parse-documents", response_model=ParsePairResponse)
async def parse_documents(
    resume: UploadFile = File(...),
    job_description: UploadFile = File(...),
) -> ParsePairResponse:
    resume_text = (await resume.read()).decode("utf-8", errors="ignore")
    jd_text = (await job_description.read()).decode("utf-8", errors="ignore")

    resume_profile = parser.parse(
        source_type="resume",
        raw_text=resume_text,
        metadata={"filename": resume.filename or "resume.txt"},
    )
    jd_profile = parser.parse(
        source_type="job_description",
        raw_text=jd_text,
        metadata={"filename": job_description.filename or "job_description.txt"},
    )

    resume_path = parser.save_structured_json(resume_profile, UPLOAD_DIR / "parsed")
    jd_path = parser.save_structured_json(jd_profile, UPLOAD_DIR / "parsed")

    return ParsePairResponse(
        resume=ParsedDocument(**resume_profile.__dict__, stored_json_path=str(resume_path)),
        job_description=ParsedDocument(**jd_profile.__dict__, stored_json_path=str(jd_path)),
    )


@app.post("/api/match-score", response_model=SimilarityResponse)
async def match_score(
    resume: UploadFile = File(...),
    job_description: UploadFile = File(...),
    threshold: float = Form(0.65),
) -> SimilarityResponse:
    resume_text = (await resume.read()).decode("utf-8", errors="ignore")
    jd_text = (await job_description.read()).decode("utf-8", errors="ignore")

    similarity_result = calculate_similarity(resume_text, jd_text)
    decision = decision_from_threshold(similarity_result.score, threshold)

    return SimilarityResponse(similarity=similarity_result.score, threshold=threshold, decision=decision)


@app.post("/api/adaptive-question", response_model=AdaptiveQuestionResponse)
def adaptive_question(payload: AdaptiveQuestionRequest) -> AdaptiveQuestionResponse:
    question = engine.generate_question(payload.context, payload.prior_answers)
    return AdaptiveQuestionResponse(**question)


@app.post("/api/analyze-speech", response_model=SpeechAnalysisResponse)
async def analyze_speech(audio: UploadFile = File(...)) -> SpeechAnalysisResponse:
    file_path = UPLOAD_DIR / f"{uuid.uuid4()}_{audio.filename}"
    file_path.write_bytes(await audio.read())

    transcript = transcribe_audio(file_path)
    sentiment_label, confidence = sentiment_from_transcript(transcript)

    return SpeechAnalysisResponse(transcript=transcript, sentiment_label=sentiment_label, confidence=round(confidence, 3))


@app.post("/api/analyze-video", response_model=VideoAnalysisResponse)
async def analyze_video_endpoint(video: UploadFile = File(...)) -> VideoAnalysisResponse:
    file_path = UPLOAD_DIR / f"{uuid.uuid4()}_{video.filename}"
    file_path.write_bytes(await video.read())
    return VideoAnalysisResponse(**analyze_video(file_path))


@app.post("/api/feedback-dashboard", response_model=FeedbackResponse)
def feedback_dashboard(
    candidate_name: str = Form(...),
    role: str = Form(...),
    similarity_score: float = Form(...),
    decision: str = Form(...),
    question_count: int = Form(...),
    speech_confidence: float = Form(...),
    engagement_score: float = Form(...),
) -> FeedbackResponse:
    strengths = []
    growth = []

    if similarity_score >= 0.75:
        strengths.append("Resume strongly aligns with role requirements.")
    else:
        growth.append("Increase emphasis on role-specific project outcomes.")

    if engagement_score >= 0.7:
        strengths.append("Strong video engagement and professional delivery.")
    else:
        growth.append("Improve eye contact and posture consistency.")

    if speech_confidence >= 0.7:
        strengths.append("Clear, confident verbal communication.")
    else:
        growth.append("Practice concise storytelling with quantifiable impact.")

    recommendation = "Hire" if len(growth) <= 1 and decision != "Reject" else "Further Review"

    summary = (
        f"{candidate_name} interviewed for {role}. Decision is {recommendation}. "
        f"Similarity {similarity_score:.2f}, engagement {engagement_score:.2f}."
    )
    synthesize_feedback_audio(summary, UPLOAD_DIR / f"feedback_{uuid.uuid4()}.mp3")

    return FeedbackResponse(
        candidate_name=candidate_name,
        role=role,
        similarity_score=similarity_score,
        decision=decision,
        question_count=question_count,
        speech_confidence=speech_confidence,
        engagement_score=engagement_score,
        strengths=strengths,
        growth_areas=growth,
        recommendation=recommendation,
        raw_metrics={
            "similarity_score": similarity_score,
            "speech_confidence": speech_confidence,
            "engagement_score": engagement_score,
            "question_count": float(question_count),
        },
    )
