import pickle
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

index = faiss.read_index("database/company.index")

with open("database/chunks.pkl", "rb") as f:
    chunks = pickle.load(f)


def search(query):

    embedding = model.encode([query])

    # Return only the best matching chunk
    D, I = index.search(np.array(embedding).astype("float32"), 1)

    return chunks[I[0][0]]