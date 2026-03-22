# 🚀 AI Adaptive Interview System (HireNova)

An advanced **AI-powered interview platform** that evaluates candidates using resume analysis, adaptive questioning, voice interaction, and real-time facial behavior analysis.

This system simulates a **real recruiter experience** by dynamically adjusting interview difficulty and providing detailed performance insights.

---

## 🔥 Key Features

### 📄 Resume & Job Description Analysis
- Semantic similarity scoring using NLP
- Skill extraction from resume & JD
- Skill gap analysis (matched vs missing skills)
- AI-generated recruiter feedback

---

### 🎯 Adaptive AI Interview System
- Dynamic question generation based on resume + JD
- Non-generic, role-specific technical questions
- Difficulty adapts based on candidate answers
- Continuous questioning until sufficient evaluation

---

### 🎤 Voice-Based Interaction
- Text-to-Speech (AI asks questions)
- Speech-to-Text (user answers via voice)
- Real-time transcription of responses

---

### 🎥 Camera & Behavioral Analysis
- Live camera feed during interview
- Face detection using MediaPipe
- Eye contact tracking
- Head movement stability analysis
- Confidence score generation

---

### 🧠 Intelligent Evaluation System
- Answer evaluation using LLM
- Technical + communication assessment
- Behavioral insights from facial data
- Adaptive feedback loop

---

## 🛠️ Tech Stack

### 🔹 Frontend
- **Next.js (React)**
- **Tailwind CSS**
- Web Speech API (TTS & STT)
- MediaPipe (FaceMesh)

---

### 🔹 Backend
- **FastAPI**
- NLP: Sentence Transformers
- LLM Integration (Groq API)
- Python-based processing pipelines

---

### 🔹 AI/ML Components
- Semantic similarity (MiniLM)
- Skill extraction via LLM
- Adaptive interview logic
- Facial landmark-based analysis

---

## ⚙️ System Workflow

```text
1. Upload Resume + Job Description
2. AI analyzes similarity & skills
3. Generates recruiter-style feedback
4. If qualified → starts interview
5. AI asks adaptive questions (voice + text)
6. User responds via voice + camera
7. System evaluates:
   - Answer quality
   - Voice response
   - Facial behavior
8. Generates final performance insights
