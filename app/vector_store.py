from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_clauses(clauses):
    embeddings = model.encode(clauses, convert_to_numpy=True)
    faiss.normalize_L2(embeddings)  # normalize embeddings
    return embeddings

def build_faiss_index(clauses):
    embeddings = embed_clauses(clauses)
    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings)
    return index, clauses

def rank_by_query_overlap(clauses, query):
    query_terms = set(query.lower().split())
    scored = []
    for clause in clauses:
        clause_terms = set(clause.lower().split())
        overlap = len(query_terms.intersection(clause_terms))
        scored.append((overlap, clause))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [clause for _, clause in scored]

def semantic_search(query, index, clauses, k=20):  # retrieve more candidates
    query_vec = embed_clauses([query])
    faiss.normalize_L2(query_vec)
    _, I = index.search(query_vec, k)
    retrieved_clauses = [clauses[i] for i in I[0]]

    # Dynamically rank by overlap with query terms
    ranked_clauses = rank_by_query_overlap(retrieved_clauses, query)

    # Return top 5 after ranking
    return ranked_clauses[:20]
