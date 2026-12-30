# Most Complex Database Code Reference — Verified RAG

> Note: This assignment repository does **not** copy the full Verified RAG codebase. It documents the actual PostgreSQL + `pgvector` schema in the repository below.

- **Repository:** [https://github.com/viswatejam702-tech/verified-rag](https://github.com/viswatejam702-tech/verified-rag)
- **Schema File:** [`schema.sql`](https://github.com/viswatejam702-tech/verified-rag/blob/main/schema.sql)

## Core Schema Components
1. **Extensions (`vector`, `uuid-ossp`):** Enables native `VECTOR(384)` columns (matching 384-dim models like `all-MiniLM-L6-v2` / `bge-small`) and UUID primary keys.
2. **Normalized Relational Tables & Foreign Keys:**
   - `documents`: Stores raw source title, source path/URL, full text, and `JSONB` metadata.
   - `document_chunks`: References `documents(id) ON DELETE CASCADE` so deleting a source document automatically cleans up all derived chunks and embeddings.
   - `query_logs`: Stores query text, `retrieved_chunk_ids UUID[]`, `reranked_chunk_ids UUID[]`, generated answer, faithfulness score, hallucination rate, and `latency_breakdown JSONB`.
   - `claim_verification_logs`: References `query_logs(id) ON DELETE CASCADE` and `document_chunks(id) ON DELETE SET NULL`, enforcing allowed verdicts via `CHECK (verdict IN ('VERIFIED', 'CONTRADICTION', 'UNSUPPORTED'))`.
   - `eval_runs`: Tracks benchmark evaluation summaries in `JSONB`.
3. **Indexing Strategy:**
   - B-tree index on `document_chunks(document_id)` for fast parent joins.
   - **GIN index** on `document_chunks(metadata)` for fast `JSONB` containment (`@>`) filtering.
   - **HNSW vector index** (`USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64)`) for fast approximate nearest-neighbor cosine similarity search.
4. **Cosine Similarity Search (`match_document_chunks`):**
   - PL/pgSQL function computing `1 - (dc.embedding <=> query_embedding) AS similarity` with optional `JSONB` metadata filtering, threshold cutoff, and `LIMIT`.

## Why This Architecture Fits Production RAG
Keeping relational metadata, deletion cascades (`ON DELETE CASCADE`), `JSONB` filtering, audit logs, and HNSW vector search inside one transactional PostgreSQL database avoids drift between separate document and vector stores while preserving claim-level auditability.
