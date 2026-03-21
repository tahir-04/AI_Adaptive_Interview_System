from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer('all-MiniLM-L6-v2')

def analyze_skill_gap(resume_skills, jd_skills):
    matched = []
    missing = []

    for jd_skill in jd_skills:
        jd_emb = model.encode(jd_skill, convert_to_tensor=True)

        best_score = 0

        for res_skill in resume_skills:
            res_emb = model.encode(res_skill, convert_to_tensor=True)

            score = util.cos_sim(jd_emb, res_emb).item()

            if score > best_score:
                best_score = score

        # ✅ LOWER THRESHOLD (IMPORTANT)
        if best_score > 0.5:
            matched.append(jd_skill)
        else:
            missing.append(jd_skill)

    return matched, missing