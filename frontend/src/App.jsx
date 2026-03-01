import { useMemo, useState } from 'react'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

const starterContext = {
  role: 'Machine Learning Engineer',
  skills: ['Python', 'FastAPI', 'MLOps'],
  experience_years: 3,
  resume_summary: 'Candidate built and deployed NLP ranking systems.',
  focus_areas: ['System design', 'Model optimization'],
}

export default function App() {
  const [resumeFile, setResumeFile] = useState(null)
  const [jdFile, setJdFile] = useState(null)
  const [threshold, setThreshold] = useState(0.65)
  const [matchResult, setMatchResult] = useState(null)

  const [priorAnswers, setPriorAnswers] = useState([])
  const [latestAnswer, setLatestAnswer] = useState('')
  const [questionResult, setQuestionResult] = useState(null)

  const [speechFile, setSpeechFile] = useState(null)
  const [speechResult, setSpeechResult] = useState(null)

  const [videoFile, setVideoFile] = useState(null)
  const [videoResult, setVideoResult] = useState(null)

  const [feedbackResult, setFeedbackResult] = useState(null)

  const canGenerateFeedback = useMemo(
    () => Boolean(matchResult && speechResult && videoResult),
    [matchResult, speechResult, videoResult],
  )

  const submitMatch = async (e) => {
    e.preventDefault()
    if (!resumeFile || !jdFile) return

    const formData = new FormData()
    formData.append('resume', resumeFile)
    formData.append('job_description', jdFile)
    formData.append('threshold', threshold)

    const res = await fetch(`${API_BASE}/api/match-score`, { method: 'POST', body: formData })
    setMatchResult(await res.json())
  }

  const fetchAdaptiveQuestion = async () => {
    const payload = { context: starterContext, prior_answers: priorAnswers }
    const res = await fetch(`${API_BASE}/api/adaptive-question`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
    setQuestionResult(await res.json())
  }

  const addAnswer = () => {
    if (!latestAnswer.trim()) return
    setPriorAnswers((prev) => [...prev, latestAnswer.trim()])
    setLatestAnswer('')
  }

  const submitSpeech = async () => {
    if (!speechFile) return
    const formData = new FormData()
    formData.append('audio', speechFile)

    const res = await fetch(`${API_BASE}/api/analyze-speech`, { method: 'POST', body: formData })
    setSpeechResult(await res.json())
  }

  const submitVideo = async () => {
    if (!videoFile) return
    const formData = new FormData()
    formData.append('video', videoFile)

    const res = await fetch(`${API_BASE}/api/analyze-video`, { method: 'POST', body: formData })
    setVideoResult(await res.json())
  }

  const generateFeedback = async () => {
    if (!canGenerateFeedback) return
    const formData = new FormData()
    formData.append('candidate_name', 'Sample Candidate')
    formData.append('role', starterContext.role)
    formData.append('similarity_score', matchResult.similarity)
    formData.append('decision', matchResult.decision)
    formData.append('question_count', String(priorAnswers.length + (questionResult ? 1 : 0)))
    formData.append('speech_confidence', speechResult.confidence)
    formData.append('engagement_score', videoResult.engagement_score)

    const res = await fetch(`${API_BASE}/api/feedback-dashboard`, { method: 'POST', body: formData })
    setFeedbackResult(await res.json())
  }

  return (
    <div className="layout">
      <h1>AI Adaptive Interview Platform</h1>

      <section className="card">
        <h2>1) Resume + Job Description Match</h2>
        <form onSubmit={submitMatch} className="grid">
          <label>
            Resume (.txt)
            <input type="file" onChange={(e) => setResumeFile(e.target.files?.[0] || null)} />
          </label>
          <label>
            Job Description (.txt)
            <input type="file" onChange={(e) => setJdFile(e.target.files?.[0] || null)} />
          </label>
          <label>
            Threshold: {threshold}
            <input type="range" min="0.4" max="0.9" step="0.05" value={threshold} onChange={(e) => setThreshold(e.target.value)} />
          </label>
          <button type="submit">Calculate Similarity</button>
        </form>
        {matchResult && (
          <p className="result">Similarity: {matchResult.similarity} | Decision: {matchResult.decision}</p>
        )}
      </section>

      <section className="card">
        <h2>2) Adaptive Interview Engine</h2>
        <button onClick={fetchAdaptiveQuestion}>Generate Adaptive Question</button>
        {questionResult && (
          <div className="result">
            <p><strong>Question:</strong> {questionResult.question}</p>
            <p><strong>Intent:</strong> {questionResult.intent}</p>
            <p><strong>Hint:</strong> {questionResult.follow_up_hint}</p>
          </div>
        )}
        <div className="inline">
          <input
            placeholder="Add candidate answer"
            value={latestAnswer}
            onChange={(e) => setLatestAnswer(e.target.value)}
          />
          <button onClick={addAnswer}>Save Answer</button>
        </div>
      </section>

      <section className="card">
        <h2>3) Speech + Video Analysis</h2>
        <div className="grid">
          <label>
            Upload speech audio
            <input type="file" onChange={(e) => setSpeechFile(e.target.files?.[0] || null)} />
            <button type="button" onClick={submitSpeech}>Analyze Speech</button>
          </label>
          <label>
            Upload interview video
            <input type="file" onChange={(e) => setVideoFile(e.target.files?.[0] || null)} />
            <button type="button" onClick={submitVideo}>Analyze Video</button>
          </label>
        </div>
        {speechResult && <p className="result">Speech sentiment: {speechResult.sentiment_label} ({speechResult.confidence})</p>}
        {videoResult && <p className="result">Engagement: {videoResult.engagement_score}</p>}
      </section>

      <section className="card">
        <h2>4) Feedback Dashboard</h2>
        <button onClick={generateFeedback} disabled={!canGenerateFeedback}>Generate Feedback</button>
        {feedbackResult && (
          <div className="result">
            <p><strong>Recommendation:</strong> {feedbackResult.recommendation}</p>
            <p><strong>Strengths:</strong> {feedbackResult.strengths.join(' | ')}</p>
            <p><strong>Growth Areas:</strong> {feedbackResult.growth_areas.join(' | ')}</p>
          </div>
        )}
      </section>
    </div>
  )
}
