from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass
class SimilarityResult:
    score: float
    overlapping_keywords: List[str]


TOKEN_PATTERN = re.compile(r"[A-Za-z][A-Za-z\-\+.#]{1,}")


def normalize_text(text: str) -> str:
    return " ".join(text.split()).strip().lower()


def extract_keywords(text: str) -> List[str]:
    tokens = TOKEN_PATTERN.findall(text.lower())
    stop = {
        "with",
        "from",
        "that",
        "this",
        "have",
        "will",
        "your",
        "their",
        "about",
        "years",
        "experience",
    }
    return sorted({t for t in tokens if t not in stop and len(t) > 2})


def calculate_similarity(resume_text: str, jd_text: str) -> SimilarityResult:
    normalized_resume = normalize_text(resume_text)
    normalized_jd = normalize_text(jd_text)

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
    matrix = vectorizer.fit_transform([normalized_resume, normalized_jd])
    score = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])

    resume_keywords = set(extract_keywords(normalized_resume))
    jd_keywords = set(extract_keywords(normalized_jd))
    overlap = sorted(resume_keywords & jd_keywords)[:20]

    return SimilarityResult(score=round(score, 3), overlapping_keywords=overlap)


def decision_from_threshold(score: float, threshold: float) -> str:
    if score >= threshold + 0.15:
        return "Strong Match"
    if score >= threshold:
        return "Proceed to Interview"
    if score >= threshold - 0.1:
        return "Borderline - Recruiter Review"
    return "Reject"
