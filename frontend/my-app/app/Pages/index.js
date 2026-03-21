import { useState } from "react";
import axios from "axios";

export default function Home() {
  const [resume, setResume] = useState(null);
  const [jd, setJd] = useState(null);
  const [result, setResult] = useState(null); // NEW

  const handleUpload = async () => {
    if (!resume || !jd) {
      alert("Please upload both files");
      return;
    }

    const formData = new FormData();
    formData.append("resume", resume);
    formData.append("jd", jd);

    try {
      const res = await axios.post(
        "http://127.0.0.1:8000/analyze", // ✅ UPDATED
        formData
      );

      setResult(res.data); // ✅ STORE RESULT
    } catch (error) {
      console.error(error);
      alert("Error uploading files");
    }
  };

  return (
    <div style={{ padding: "20px" }}>
      <h1>Upload Resume & JD</h1>

      <input type="file" onChange={(e) => setResume(e.target.files[0])} />
      <br /><br />

      <input type="file" onChange={(e) => setJd(e.target.files[0])} />
      <br /><br />

      <button onClick={handleUpload}>Analyze</button>

      {/* ✅ RESULT DISPLAY */}
      {result && (
        <div style={{ marginTop: "30px" }}>
          <h2>Similarity Score: {result.similarity_score}</h2>

          <h3>Resume Skills:</h3>
          <ul>
            {result.resume_skills.map((s, i) => (
              <li key={i}>{s}</li>
            ))}
          </ul>

          <h3>JD Skills:</h3>
          <ul>
            {result.jd_skills.map((s, i) => (
              <li key={i}>{s}</li>
            ))}
          </ul>

          <h3>Matched Skills:</h3>
          <ul>
            {result.matched_skills.map((s, i) => (
              <li key={i}>{s}</li>
            ))}
          </ul>

          <h3>Missing Skills:</h3>
          <ul>
            {result.missing_skills.map((s, i) => (
              <li key={i}>{s}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}