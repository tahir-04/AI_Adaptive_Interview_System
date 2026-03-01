# AI Adaptive Interview System

Full-stack platform for AI-assisted candidate screening and interviewing.

## Features
- Resume + job description upload and NLP similarity scoring (TF-IDF + cosine similarity)
- Threshold-based screening decisions (strong match / proceed / review / reject)
- Adaptive interview question generation (OpenAI-backed with deterministic fallback)
- Speech analysis using Whisper transcription + heuristic sentiment scoring
- Video analysis using OpenCV + MediaPipe for eye contact/posture engagement signals
- Feedback dashboard with recommendation and generated TTS summary via gTTS

## Tech Stack
- **Backend**: FastAPI (Python)
- **Frontend**: React + Vite
- **AI**: OpenAI API
- **CV**: OpenCV + MediaPipe
- **Speech**: Whisper
- **TTS**: gTTS

## Project Structure
```
backend/
  app/
    main.py
    models.py
    services/
frontend/
  src/
    App.jsx
```

## Backend Setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend runs at `http://localhost:8000`.

## Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173` and calls backend using `VITE_API_BASE` (default `http://localhost:8000`).

## Notes
- Upload plain text resume and JD files (`.txt`) for quick scoring.
- Whisper model loading can take time on first request.
- OpenAI-powered adaptive questions require `OPENAI_API_KEY`; fallback logic is used otherwise.
