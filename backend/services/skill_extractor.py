import os
from groq import Groq
import json
import re

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def extract_skills_llm(text):
    prompt = f"""
    Extract all technical skills, tools, technologies, and frameworks
    from the following text.

    Rules:
    - Only include technical skills
    - Ignore soft skills
    - Return output as a JSON list

    Text:
    {text}
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    content = response.choices[0].message.content

    # Clean response
    content = re.sub(r"```json|```", "", content).strip()

    try:
        skills = json.loads(content)
    except:
        skills = []

    return skills