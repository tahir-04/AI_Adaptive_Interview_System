from __future__ import annotations

from pathlib import Path

from gtts import gTTS


def transcribe_audio(audio_path: Path) -> str:
    try:
        import whisper

        model = whisper.load_model("base")
        result = model.transcribe(str(audio_path))
        return result.get("text", "").strip() or "Transcription unavailable"
    except Exception:
        return "Transcription unavailable - whisper model failed to load in this environment."


def sentiment_from_transcript(transcript: str) -> tuple[str, float]:
    positive_cues = ["improved", "achieved", "led", "optimized", "success"]
    hits = sum(1 for cue in positive_cues if cue in transcript.lower())
    confidence = min(0.99, 0.45 + hits * 0.1)

    if hits >= 3:
        return "Confident & Positive", confidence
    if hits >= 1:
        return "Neutral to Positive", confidence
    return "Neutral", 0.5


def synthesize_feedback_audio(text: str, output_path: Path) -> Path:
    tts = gTTS(text=text)
    tts.save(str(output_path))
    return output_path
