import os
from groq import Groq

client = Groq(api_key="Groq API key")

def generate_question(resume_text, jd_text, difficulty="medium"):

    prompt = f"""
    You are a senior technical interviewer.

    Generate ONE interview question based on:

    Resume:
    {resume_text}

    Job Description:
    {jd_text}

    Difficulty Level: {difficulty}

    Rules:
    - Ask NON-generic question
    - Focus on candidate projects/skills
    - Make it realistic like a recruiter
    - Do NOT ask basic definitions

    Only return the question.
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5
    )

    return response.choices[0].message.content