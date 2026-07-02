import os
import pickle
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Read company knowledge
with open("knowledge/company.txt", "r", encoding="utf-8") as f:
    text = f.read()

# Split into chunks
chunks = []

chunk_size = 400

for i in range(0, len(text), chunk_size):
    chunks.append(text[i:i + chunk_size])

# Create embeddings
embeddings = model.encode(chunks)

# Create FAISS index
dimension = embeddings.shape[1]

index = faiss.IndexFlatL2(dimension)

index.add(np.array(embeddings).astype("float32"))

# Save
os.makedirs("database", exist_ok=True)

faiss.write_index(index, "database/company.index")

with open("database/chunks.pkl", "wb") as f:
    pickle.dump(chunks, f)

print("Database Created Successfully")