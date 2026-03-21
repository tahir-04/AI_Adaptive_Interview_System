    "use client";

    import { useState, useRef } from "react";
    import axios from "axios";
    import { FaceMesh } from "@mediapipe/face_mesh";
    import { Camera } from "@mediapipe/camera_utils";
    

    export default function Home() {
      const [resume, setResume] = useState<File | null>(null);
      const [jd, setJd] = useState<File | null>(null);
      const [result, setResult] = useState<any>(null);
      const [question, setQuestion] = useState("");  // ✅ NEW
      
      const [answer, setAnswer] = useState("");
      const [evaluation, setEvaluation] = useState("");
      const [difficulty, setDifficulty] = useState("medium");

      const videoRef = useRef<HTMLVideoElement | null>(null);

      const [listening, setListening] = useState(false);

      const [confidence, setConfidence] = useState(0);

      const [eyeContact, setEyeContact] = useState(0);
      const [headStability, setHeadStability] = useState(0);

      const speakQuestion = (text: string) => {
        window.speechSynthesis.cancel(); // stop previous speech

        const speech = new SpeechSynthesisUtterance(text);
        speech.lang = "en-US";
        speech.rate = 1;
        speech.pitch = 1;

      window.speechSynthesis.speak(speech);
    };

      const startListening = () => {

        const SpeechRecognition =
          (window as any).SpeechRecognition ||
          (window as any).webkitSpeechRecognition;

        if (!SpeechRecognition) {
          alert("Speech Recognition not supported in this browser");
          return;
        }

        const recognition = new SpeechRecognition();
        recognition.lang = "en-US";

        recognition.onstart = () => setListening(true);

        recognition.onresult = (event: any) => {
          const transcript = event.results[0][0].transcript;
          setAnswer(transcript); // 🔥 fills textarea
        };

        recognition.onend = () => setListening(false);

        recognition.start();
      };

      const startCamera = async () => {
        
        try {
          const stream = await navigator.mediaDevices.getUserMedia({
            video: true,
          });

          if (videoRef.current) {
            videoRef.current.srcObject = stream;
          }
        } catch (err) {
          console.error(err);
          alert("Camera access denied");
        }
      };
      const captureFrame = () => {
        if (!videoRef.current) return null;

        const canvas = document.createElement("canvas");
        canvas.width = videoRef.current.videoWidth;
        canvas.height = videoRef.current.videoHeight;

        const ctx = canvas.getContext("2d");
        ctx?.drawImage(videoRef.current, 0, 0);

        return canvas.toDataURL("image/png"); // 📸 image
      };

      const startFaceAnalysis = () => {
          
        if (!videoRef.current) return;

        const faceMesh = new FaceMesh({
          locateFile: (file) =>
            `https://cdn.jsdelivr.net/npm/@mediapipe/face_mesh/${file}`,
        });

        faceMesh.setOptions({
          maxNumFaces: 1,
          refineLandmarks: true,
          minDetectionConfidence: 0.5,
          minTrackingConfidence: 0.5,
        });

        faceMesh.onResults((results) => {

          if (!results.multiFaceLandmarks || results.multiFaceLandmarks.length === 0) {
            setConfidence((prev) => Math.max(prev - 2, 0));
            return;
          }

          const landmarks = results.multiFaceLandmarks[0];

          // 👁️ Eye landmarks (approx indices)
          const leftEye = landmarks[33];
          const rightEye = landmarks[263];

          // 👃 Nose (center reference)
          const nose = landmarks[1];

          // 🎯 Eye contact check (horizontal alignment)
          const eyeDiff = Math.abs(leftEye.x - rightEye.x);

          let eyeScore = 0;
          if (eyeDiff < 0.1) {
            eyeScore = 1; // looking forward
          }

          // 🤖 Head movement (stability)
          const movement = Math.abs(nose.x - 0.5);

          let headScore = 0;
          if (movement < 0.1) {
            headScore = 1; // stable
          }

          // 🧠 Final confidence logic
          const combined = (eyeScore + headScore) / 2;

          if (combined > 0.7) {
            setConfidence((prev) => Math.min(prev + 2, 100));
          } else {
            setConfidence((prev) => Math.max(prev - 1, 0));
          }
        });

        const camera = new Camera(videoRef.current, {
          onFrame: async () => {
            if (videoRef.current) {
              await faceMesh.send({ image: videoRef.current });
            }
          },
          width: 640,
          height: 480,
        });

        camera.start();
      };

      const handleUpload = async () => {
        if (!resume || !jd) {
          alert("Please upload both files");
          return;
        }

        setResult(null); // 🔥 reset previous result

        const formData = new FormData();
        formData.append("resume", resume);
        formData.append("jd", jd);

        try {
          const res = await axios.post(
            "http://127.0.0.1:8000/analyze",
            formData
          );

          setResult(res.data);
        } catch (error) {
          console.error(error);
          alert("Upload failed");
        }
      };

      return (
        <div className="flex min-h-screen items-center justify-center bg-black text-white">
          <div className="bg-gray-900 p-10 rounded-xl shadow-lg text-center">
            <h1 className="text-3xl font-bold mb-4">
              AI Interview System
            </h1>

            <p className="mb-6">
              Upload Resume & Job Description
            </p>

            <input
              type="file"
              onChange={(e) => setResume(e.target.files?.[0] || null)}
              className="mb-4"
            />

            <br />

            <input
              type="file"
              onChange={(e) => setJd(e.target.files?.[0] || null)}
              className="mb-4"
            />

            <br />

            <button
              onClick={handleUpload}
              className="bg-blue-500 px-6 py-2 rounded hover:bg-blue-600"
            >
              Analyze
            </button>

            {/* ✅ RESULT DISPLAY */}
            {result && (
              <div className="mt-6 text-left">

                <h2 className="text-xl font-semibold">
                  Similarity Score: {result.similarity_score}
                </h2>

                {/* ✅ STATUS MESSAGE */}
                {result.status === "rejected" && (
                  <p className="text-red-400 mt-2">
                    ❌ Not eligible for interview. Improve your resume.
                  </p>
                )}

                {result.status === "accepted" && (
                  <p className="text-green-400 mt-2">
                    ✅ Eligible for interview. Proceed to next step.
                  </p>
                )}

                {/* ✅ MATCHED SKILLS (ONLY IF ACCEPTED) */}
                {result.status === "accepted" && (
                  <>
                    <h3 className="mt-4 font-semibold">Matched Skills:</h3>
                    <ul className="list-disc ml-5">
                      {result.matched_skills?.map((s: string, i: number) => (
                        <li key={i}>{s}</li>
                      ))}
                    </ul>
                  </>
                )}

                {/* ✅ MISSING SKILLS */}
                <h3 className="mt-4 font-semibold">Missing Skills:</h3>
                <ul className="list-disc ml-5">
                  {result.missing_skills?.map((s: string, i: number) => (
                    <li key={i}>{s}</li>
                  ))}
                </ul>

                {/* ✅ FEEDBACK */}
                <h3 className="mt-4 font-semibold">AI Recruiter Feedback:</h3>
                <div className="bg-black p-3 rounded mt-2 whitespace-pre-wrap text-sm">
                  {result.feedback}
                </div>

                {/* 🚀 START INTERVIEW BUTTON */}

                {result.status === "accepted" && (
                  <button
                    onClick={async () => {
                      try {
                        const res = await axios.post(
                          "http://127.0.0.1:8000/generate-question",
                          {
                            resume: result.resume_text,
                            jd: result.jd_text,
                            difficulty: "medium"
                          }
                        );

                        setQuestion(res.data.question);
                        speakQuestion(res.data.question); // 🔥 AI speaks
                        startCamera(); // 🎥 START CAMERA
                        setTimeout(() => {
                          startFaceAnalysis(); // 🔥 start after camera loads
                        }, 1000);
                        setEvaluation(""); // reset previous
                      } catch (err) {
                        console.error(err);
                        alert("Failed to generate question");
                      }
                    }}
                    className="mt-6 bg-green-500 px-6 py-2 rounded hover:bg-green-600"
                  >
                    Start Interview
                  </button>
                )}

                {/* ✅ SHOW QUESTION */}
                {question && (
                  <div className="mt-6 bg-black p-4 rounded">
                    <h3 className="font-semibold mb-2">Interview Question:</h3>
                    <p>{question}</p>
                  </div>
                )}

                {question && (
                  <div className="mt-4">
                    <video
                      ref={videoRef}
                      autoPlay
                      playsInline
                      className="w-full rounded border border-gray-600"
                    />
                  </div>
                )}

                {/* ✅ ANSWER INPUT */}
                {question && (
                  <div className="mt-4">
                    <textarea
                      placeholder="Type your answer here..."
                      value={answer}
                      onChange={(e) => setAnswer(e.target.value)}
                      className="w-full p-2 bg-black border border-gray-600 rounded"
                    />
                    <button
                      onClick={startListening}
                      className="mt-2 bg-purple-500 px-4 py-2 rounded"
                    >
                      {listening ? "🎙️ Listening..." : "🎤 Speak Answer"}
                    </button>
                  </div>
                )}

                {/* ✅ SUBMIT ANSWER */}
                {question && (
                  <button
                    onClick={async () => {
                      try {
                        const frame = captureFrame(); // 📸 capture image

                        const res = await axios.post(
                          "http://127.0.0.1:8000/next-question",
                          {
                            question: question,
                            answer: answer,
                            resume: result.resume_text,
                            jd: result.jd_text,
                            difficulty: difficulty,
                            frame: frame  // 🔥 send to backend
                          }
                        );

                        setEvaluation(res.data.evaluation);
                        setQuestion(res.data.next_question);
                        speakQuestion(res.data.next_question); // 🔥 speaks next question
                        setDifficulty(res.data.difficulty);
                        setAnswer("");

                      } catch (err) {
                        console.error(err);
                        alert("Error processing answer");
                      }
                    }}
                    className="mt-4 bg-blue-500 px-4 py-2 rounded"
                  >
                    Submit Answer
                  </button>
                )}

                {/* ✅ SHOW EVALUATION */}
                {evaluation && (
                  <div className="mt-4 bg-gray-800 p-3 rounded">
                    <h3 className="font-semibold mb-2">Evaluation:</h3>
                    <p>{evaluation}</p>
                  </div>
                )}
                </div>
            )}
          </div>
        </div>
      );  
    }
    