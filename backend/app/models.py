from __future__ import annotations

from pydantic import BaseModel, Field
from typing import Dict, List


class SimilarityResponse(BaseModel):
    similarity: float = Field(..., ge=0.0, le=1.0)
    threshold: float = Field(..., ge=0.0, le=1.0)
    decision: str


class InterviewContext(BaseModel):
    role: str
    skills: List[str] = []
    experience_years: int = 0
    resume_summary: str
    focus_areas: List[str] = []


class AdaptiveQuestionRequest(BaseModel):
    context: InterviewContext
    prior_answers: List[str] = []


class AdaptiveQuestionResponse(BaseModel):
    question: str
    intent: str
    follow_up_hint: str


class SpeechAnalysisResponse(BaseModel):
    transcript: str
    sentiment_label: str
    confidence: float


class VideoAnalysisResponse(BaseModel):
    eye_contact_score: float
    posture_score: float
    engagement_score: float
    notes: List[str]


class FeedbackResponse(BaseModel):
    candidate_name: str
    role: str
    similarity_score: float
    decision: str
    question_count: int
    speech_confidence: float
    engagement_score: float
    strengths: List[str]
    growth_areas: List[str]
    recommendation: str
    raw_metrics: Dict[str, float]


class ParsedDocument(BaseModel):
    source_type: str
    cleaned_text: str
    skills: List[str]
    experience_years: int
    education: List[str]
    embeddings: List[float]
    metadata: Dict[str, str]
    stored_json_path: str


class ParsePairResponse(BaseModel):
    resume: ParsedDocument
    job_description: ParsedDocument
