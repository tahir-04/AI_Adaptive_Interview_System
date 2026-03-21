import os
from groq import Groq

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_feedback(resume_text, jd_text, missing_skills, similarity_score):

    prompt = f"""
    You are an recruiter with years of experience.

    Analyze the candidate based on:

    Resume:
    {resume_text}

    Job Description:
    {jd_text}

    Missing Skills:
    {missing_skills}

    Similarity Score:
    {similarity_score}

    IMPORTANT:
    - Only consider skills listed in "Missing Skills"
    - DO NOT assume or hallucinate new missing skills
    - DO NOT repeat skills already present
    - Only use the provided resume and JD
    - Do NOT assume missing sections like "Ideal Candidate Profile"
    - Be precise and realistic

    Based on the data provided, give:

    1. Reasons for mismatch
    2. Suggestions
    3. Final decision
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )

    return response.choices[0].message.content