import os
from groq import Groq

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def evaluate_answer(question, answer):

    prompt = f"""
    You are a senior technical interviewer.

    Question:
    {question}

    Candidate Answer:
    {answer}

    Evaluate the answer and provide:

    1. Score (0-10)
    2. Strengths
    3. Weaknesses
    4. Difficulty adjustment (increase/decrease/same)

    Return in structured format.
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )

    return response.choices[0].message.content