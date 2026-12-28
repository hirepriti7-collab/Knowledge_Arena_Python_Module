import re
from difflib import SequenceMatcher
from typing import Iterable
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .config import SIMILARITY_THRESHOLD, USE_SENTENCE_TRANSFORMERS, EMBEDDING_MODEL

def normalize(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\\s]", " ", text)
    return re.sub(r"\\s+", " ", text)

def similarity_score(new_text: str, old_texts: Iterable[str]) -> tuple[float, str | None]:
    old_texts = list(old_texts)
    if not old_texts:
        return 0.0, None
    normalized_new = normalize(new_text)
    normalized_old = [normalize(x) for x in old_texts]

    for original, normalized in zip(old_texts, normalized_old):
        if normalized_new == normalized:
            return 1.0, original

    # Optional semantic embeddings. The package/model is downloaded on first use.
    if USE_SENTENCE_TRANSFORMERS:
        try:
            from sentence_transformers import SentenceTransformer
            model = SentenceTransformer(EMBEDDING_MODEL)
            vectors = model.encode([new_text] + old_texts, normalize_embeddings=True)
            scores = cosine_similarity([vectors[0]], vectors[1:])[0]
            index = int(scores.argmax())
            return float(scores[index]), old_texts[index]
        except Exception:
            # Continue with local TF-IDF if optional model is unavailable.
            pass

    corpus = [new_text] + old_texts
    matrix = TfidfVectorizer(ngram_range=(1, 2), stop_words="english").fit_transform(corpus)
    scores = cosine_similarity(matrix[0:1], matrix[1:])[0]
    index = int(scores.argmax())
    # SequenceMatcher is a second lexical signal; use the stronger score.
    seq = SequenceMatcher(None, normalized_new, normalized_old[index]).ratio()
    score = max(float(scores[index]), float(seq))
    return score, old_texts[index]

def find_duplicate(new_text: str, existing_texts: list[str], threshold: float | None = None):
    score, matched = similarity_score(new_text, existing_texts)
    limit = SIMILARITY_THRESHOLD if threshold is None else threshold
    return {
        "is_duplicate": matched is not None and score >= limit,
        "similarity": round(score, 4),
        "matched_question": matched,
        "threshold": limit,
    }
