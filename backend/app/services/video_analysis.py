from __future__ import annotations

from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np


def analyze_video(video_path: Path) -> dict:
    cap = cv2.VideoCapture(str(video_path))
    face_mesh = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1)
    pose = mp.solutions.pose.Pose(static_image_mode=False)

    frame_count = 0
    eye_contact_samples = []
    posture_samples = []

    while cap.isOpened() and frame_count < 150:
        success, frame = cap.read()
        if not success:
            break

        frame_count += 1
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_result = face_mesh.process(rgb)
        pose_result = pose.process(rgb)

        eye_score = 0.45
        posture_score = 0.5

        if face_result.multi_face_landmarks:
            eye_score = 0.8
        if pose_result.pose_landmarks:
            shoulder_left = pose_result.pose_landmarks.landmark[11].visibility
            shoulder_right = pose_result.pose_landmarks.landmark[12].visibility
            posture_score = float(np.clip((shoulder_left + shoulder_right) / 2, 0, 1))

        eye_contact_samples.append(eye_score)
        posture_samples.append(posture_score)

    cap.release()
    face_mesh.close()
    pose.close()

    if frame_count == 0:
        return {
            "eye_contact_score": 0.0,
            "posture_score": 0.0,
            "engagement_score": 0.0,
            "notes": ["Unable to process video frames."],
        }

    eye = float(np.mean(eye_contact_samples))
    posture = float(np.mean(posture_samples))
    engagement = round((eye * 0.55 + posture * 0.45), 3)

    notes = []
    if eye > 0.75:
        notes.append("Maintains solid eye contact.")
    else:
        notes.append("Eye contact could be improved.")

    if posture > 0.7:
        notes.append("Professional and stable posture.")
    else:
        notes.append("Encourage more upright posture.")

    return {
        "eye_contact_score": round(eye, 3),
        "posture_score": round(posture, 3),
        "engagement_score": engagement,
        "notes": notes,
    }
