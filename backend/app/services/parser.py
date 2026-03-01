from __future__ import annotations

import json
import re
import uuid
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List

from openai import OpenAI
from sklearn.feature_extraction.text import TfidfVectorizer


COMMON_SKILLS = {
    "python", "java", "javascript", "typescript", "react", "node", "fastapi", "django",
    "flask", "sql", "postgresql", "mysql", "mongodb", "redis", "docker", "kubernetes",
    "aws", "gcp", "azure", "tensorflow", "pytorch", "scikit-learn", "nlp", "opencv",
    "mediapipe", "whisper", "git", "linux", "ci/cd", "mlops", "spark", "hadoop",
}

EDUCATION_KEYWORDS = [
    "bachelor", "master", "phd", "b.tech", "m.tech", "bsc", "msc", "mba", "bs", "ms",
]

EXPERIENCE_PATTERN = re.compile(r"(\d+)\+?\s+(?:years|yrs)", re.IGNORECASE)
NON_WORDS = re.compile(r"[^a-zA-Z0-9+.#\-/\s]")
MULTISPACE = re.compile(r"\s+")


@dataclass
class ParsedProfile:
    source_type: str
    cleaned_text: str
    skills: List[str]
    experience_years: int
    education: List[str]
    embeddings: List[float]
    metadata: Dict[str, str]


class ProfileParser:
    def __init__(self) -> None:
        self.openai_client = None
        import os

        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.openai_client = OpenAI(api_key=api_key)

    def clean_text(self, text: str) -> str:
        text = text.replace("\r", " ").replace("\n", " ").lower()
        text = NON_WORDS.sub(" ", text)
        return MULTISPACE.sub(" ", text).strip()

    def extract_skills(self, cleaned_text: str) -> List[str]:
        found = [skill for skill in COMMON_SKILLS if re.search(rf"\b{re.escape(skill)}\b", cleaned_text)]
        return sorted(found)

    def extract_experience_years(self, cleaned_text: str) -> int:
        matches = EXPERIENCE_PATTERN.findall(cleaned_text)
        if not matches:
            return 0
        return max(int(x) for x in matches)

    def extract_education(self, cleaned_text: str) -> List[str]:
        found = [k for k in EDUCATION_KEYWORDS if re.search(rf"\b{re.escape(k)}\b", cleaned_text)]
        return sorted(set(found))

    def generate_embeddings(self, cleaned_text: str) -> List[float]:
        if self.openai_client:
            try:
                res = self.openai_client.embeddings.create(
                    model="text-embedding-3-small",
                    input=cleaned_text,
                )
                return [round(float(v), 6) for v in res.data[0].embedding]
            except Exception:
                pass

        vectorizer = TfidfVectorizer(max_features=128)
        matrix = vectorizer.fit_transform([cleaned_text])
        dense = matrix.toarray()[0]
        return [round(float(v), 6) for v in dense.tolist()]

    def parse(self, source_type: str, raw_text: str, metadata: Dict[str, str] | None = None) -> ParsedProfile:
        cleaned = self.clean_text(raw_text)
        profile = ParsedProfile(
            source_type=source_type,
            cleaned_text=cleaned,
            skills=self.extract_skills(cleaned),
            experience_years=self.extract_experience_years(cleaned),
            education=self.extract_education(cleaned),
            embeddings=self.generate_embeddings(cleaned),
            metadata=metadata or {},
        )
        return profile

    def save_structured_json(self, profile: ParsedProfile, output_dir: Path) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"{profile.source_type}_{uuid.uuid4().hex}.json"
        output_path.write_text(json.dumps(asdict(profile), indent=2), encoding="utf-8")
        return output_path
