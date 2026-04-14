# Design Decisions and System Observations

## 1. Why Chunk Size of 512 Words?

**Chosen chunk size:** 512 words with 50-word overlap

**Reasoning:**
- A chunk that is too small (e.g., 50 words) loses context
- A chunk that is too large (e.g., 2000 words) retrieves too much irrelevant content
- 512 words contains 2-4 full paragraphs which is enough for a complete thought
- The 50-word overlap prevents losing information at chunk boundaries

**Result:** At 256 words, retrieval missed multi-sentence answers. 
At 512 words, answers improved significantly.

---

## 2. One Retrieval Failure Case Observed

**Case:** Very short or vague queries

**Example query:** "Explain" or "What?"

**What happened:** When the query is too short, its embedding is a 
generic vector that matches many chunks with similar low scores 
(all scores around 0.2-0.3). The retrieved chunks were unrelated 
to any specific topic.

**Root cause:** The sentence-transformer model embeds short queries 
into a low-information vector. There is not enough semantic signal 
to distinguish between chunks.

**Mitigation:** Added minimum query length validation (3 characters) 
in Pydantic model to prevent vague queries.

---

## 3. Metrics Tracked

### Primary Metric: Cosine Similarity Score (0 to 1)

All retrieved chunks include a similarity score logged for every query.

**What it tells us:**
- Score above 0.7 means high confidence retrieval
- Score 0.4 to 0.7 means moderate confidence
- Score below 0.4 means low confidence

**Observed values:**
- Relevant query on matching document: 0.78 to 0.91
- Irrelevant query on wrong document: 0.21 to 0.38

### Secondary Metric: End-to-End Latency (ms)

Every query response includes latency_ms field.

**Breakdown:**
- Embedding the query: ~50ms
- FAISS search: less than 5ms
- LLM generation (Groq API): 400ms to 800ms

**Bottleneck:** LLM generation dominates latency.