import faiss
import numpy as np
import logging
from sentence_transformers import SentenceTransformer
from app.config import settings

logger = logging.getLogger(__name__)


class VectorStore:
    def __init__(self):
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.dimension = 384
        self.stores: dict = {}

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        embeddings = self.model.encode(
            texts,
            show_progress_bar=False,
            normalize_embeddings=True
        )
        return embeddings.astype(np.float32)

    def add_document(self, document_id: str, chunks: list[str]) -> int:
        if not chunks:
            raise ValueError("No chunks to add")

        embeddings = self.embed_texts(chunks)

        index = faiss.IndexFlatIP(self.dimension)
        index.add(embeddings)

        self.stores[document_id] = {
            "index": index,
            "chunks": chunks
        }

        logger.info(f"Stored {len(chunks)} chunks for document {document_id}")
        return len(chunks)

    def search(self, document_id: str, query: str, top_k: int = 4) -> list[dict]:
        if document_id not in self.stores:
            raise KeyError(f"Document {document_id} not found in vector store")

        store = self.stores[document_id]
        query_embedding = self.embed_texts([query])

        scores, indices = store["index"].search(query_embedding, top_k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx != -1:
                results.append({
                    "chunk": store["chunks"][idx],
                    "score": float(score),
                    "chunk_index": int(idx)
                })

        top_score = results[0]['score'] if results else 0
        logger.info(f"Retrieved {len(results)} chunks. Top score: {top_score:.4f}")
        return results

    def search_all(self, query: str, top_k: int = 4) -> list[dict]:
        all_results = []
        for doc_id in self.stores:
            results = self.search(doc_id, query, top_k)
            for r in results:
                r["document_id"] = doc_id
            all_results.extend(results)

        all_results.sort(key=lambda x: x["score"], reverse=True)
        return all_results[:top_k]

    def document_exists(self, document_id: str) -> bool:
        return document_id in self.stores

    def get_document_info(self, document_id: str) -> dict:
        if document_id not in self.stores:
            return {}
        return {
            "document_id": document_id,
            "chunk_count": len(self.stores[document_id]["chunks"])
        }


# Global instance shared across the app
vector_store = VectorStore()