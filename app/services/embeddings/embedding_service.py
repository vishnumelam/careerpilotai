from functools import lru_cache
import numpy as np
from sentence_transformers import SentenceTransformer
from app.core.config import get_settings

@lru_cache(maxsize=1)
def model():
    return SentenceTransformer(get_settings().embedding_model)

def embed_texts(texts):
    if not texts: return np.empty((0,0),dtype=np.float32)
    return np.asarray(model().encode(texts,normalize_embeddings=True),dtype=np.float32)
