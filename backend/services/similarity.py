from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Load model once
model = SentenceTransformer('all-MiniLM-L6-v2')

def compute_similarity(resume_text, jd_text):
    embeddings = model.encode([resume_text, jd_text])

    resume_emb = embeddings[0]
    jd_emb = embeddings[1]

    score = cosine_similarity([resume_emb], [jd_emb])[0][0]

    return float(score)
