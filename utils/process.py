import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def clean_text(text):
    return re.sub(r'[^a-zA-Z0-9 ]', ' ', text.lower())

def match_resume(job_desc, resume_text):
    try:
        texts = [clean_text(job_desc), clean_text(resume_text)]

        vectorizer = TfidfVectorizer()
        vectors = vectorizer.fit_transform(texts)

        similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]

        score = int(similarity * 100)

        job_words = set(texts[0].split())
        resume_words = set(texts[1].split())

        matched = list(job_words.intersection(resume_words))
        missing = list(job_words - resume_words)

        return {
            "score": score,
            "matched": matched[:10],
            "missing": missing[:10]
        }

    except Exception as e:
        print("ML Error:", e)
        return {"score": 0, "matched": [], "missing": []}