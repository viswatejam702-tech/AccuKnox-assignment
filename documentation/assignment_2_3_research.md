# AccuKnox AI Security Engineer Trainee — Assignment 2 & 3 Study & Research Draft

> **Working Draft Notice:** Self-assessment ratings below are **initial recommendations** for interview preparation. Confirm each rating based on what you can independently code and defend live before submission. No metrics, employment history, or certifications have been fabricated.

- **Candidate:** Viswa Teja M.
- **Reference Repositories:**
  - [llm-eval-harness (Aegis Harness)](https://github.com/viswatejam702-tech/llm-eval-harness)
  - [verified-rag (Verified RAG)](https://github.com/viswatejam702-tech/verified-rag)

---

## Assignment 2 — Question 1: Self-Assessment (LLM / Deep Learning / AI / ML)

Rating scale: **A** = Can code independently · **B** = Can code under supervision · **C** = Little or no understanding.

| Area | Suggested Initial Rating | Supporting Evidence | Areas to Strengthen | Interview Self-Check (To Confirm A) |
|---|---|---|---|---|
| **LLM** | **A** *(verify)* | QLoRA experimentation, Hugging Face Transformers, RAG pipelines, LLM eval harnesses, local inference | Large-scale distributed pretraining, custom CUDA kernels | Can I implement a chunked RAG pipeline, LoRA config, and prompt-injection check from scratch without copying docs? |
| **Deep Learning** | **B** *(conservative)* | PyTorch fundamentals, fine-tuning, transfer learning | Custom autograd layers, mixed-precision distributed debugging | Can I write a PyTorch training loop with validation, checkpointing, and gradient clipping live? |
| **AI** | **A** *(verify)* | Independent AI projects, bounded agent orchestration, evaluation harnesses, retrieval systems | Formal planning algorithms & classic search theory | Can I design and defend tool boundaries, timeout/retry loops, and safety gates on a whiteboard? |
| **ML** | **A** *(verify)* | Data preprocessing, classification, clustering, evaluation metrics (AUC, F1, calibration) | Advanced causal inference & statistical power design | Can I explain leakage prevention, train/val/test splits, and precision-recall trade-offs cleanly? |

---

## Assignment 2 — Question 2: Key Architectural Components of an LLM Chatbot

```mermaid
flowchart TD
  U["USER"] --> F["FRONTEND"]
  F --> G["API GATEWAY"]
  G --> A["AUTHENTICATION & AUTHORIZATION"]
  A --> I["INTENT UNDERSTANDING"]
  I --> O["ORCHESTRATOR"]
  O --> MR["MODEL ROUTER"]
  O --> RAG["RAG PIPELINE"]
  MR --> SL["SMALL / FAST LLM"]
  RAG --> EMB["EMBEDDINGS"]
  EMB --> VDB["VECTOR DB"]
  VDB --> S["HYBRID SEARCH"]
  S --> RR["RERANKER"]
  SL --> CTX["CONTEXT CONSTRUCTION"]
  RR --> CTX
  CTX --> INF["LLM INFERENCE"]
  INF --> SAF["SAFETY GUARDRAILS & VALIDATION"]
  SAF --> OUT["STRUCTURED OUTPUT"]
  OUT --> U
```

### Core Components & Communication
1. **Frontend** — Collects messages, streams outputs, renders citations and errors.
2. **Backend / API Gateway** — Rate limiting, request IDs, CORS, body-size caps, timeouts.
3. **Authentication & Authorization** — Verifies identity and tenant scope server-side (never trusts client tenant headers).
4. **Conversation Manager** — Persists bounded session history per user.
5. **Intent Detection** — Classifies requests (Q&A, RAG lookup, tool call, refusal/emergency).
6. **Prompt Construction** — Separates system policy from untrusted user input and retrieved context.
7. **Model Routing** — Sends simple tasks to smaller/faster models and complex reasoning to larger models.
8. **LLM Inference** — Executes local (e.g., Ollama/vLLM) or hosted model APIs with retries/timeouts.
9. **Embedding Models** — Convert text into dense vectors for semantic similarity.
10. **Vector Database** — Stores embeddings with metadata for filtered ANN lookup.
11. **Document Ingestion** — Validates, parses, chunks, deduplicates, and indexes documents.
12. **Retrieval** — Combines dense semantic and sparse lexical (BM25/FTS) search.
13. **Reranking** — Cross-encoder rescoring of top candidates for precision.
14. **Context Management** — Token-budget truncation, source tagging, deduplication.
15. **Tool Calling** — Strict allowlisted functions with validated JSON schemas.
16. **Agent Orchestration** — Bounded state machine controlling steps, retries, and approvals.
17. **Safety Guardrails** — Prompt-injection defense, output filtering, PII redaction.
18. **Structured Output Validation** — Pydantic v2 / JSON Schema validation with bounded retries.
19. **Logging & Monitoring** — Latency, token cost, error rates, audit events (without logging secrets).

### Chatbot Comparison
- **Normal LLM Chatbot:** Prompt → LLM → text reply. Fast, no external grounding, prone to stale/unsupported answers.
- **RAG-Based Chatbot:** Retrieves relevant passages from a document/vector store before generation, enabling source citations.
- **Agentic Chatbot:** Adds bounded planning, tool calling, verification steps, and multi-step orchestration under explicit permissions.

### AI Security Risks & Mitigations (Aligned with OWASP LLM Top 10 & MITRE ATLAS)
| Risk | Mitigation |
|---|---|
| Prompt injection (direct/indirect) | Delimit untrusted text, separate system policy, block tool invocation from retrieved content |
| Sensitive info disclosure | Server-side secret storage, output redaction, PII scrubbing before external search |
| Insecure tool execution | Allowlisted typed tools, strict schema validation, human approval for destructive actions |
| Data / retrieval poisoning | Ingestion validation, content hashing, review workflows, trusted source allowlists |
| Cross-user data leakage | Tenant-scoped DB queries, PostgreSQL RLS, per-tenant metadata filters |
| Excessive permissions | Least-privilege RBAC, scoped short-lived tokens |
| Denial of service | Rate limits, token/page caps, request timeouts, bounded concurrency |

---

## Assignment 2 — Question 3: Vector Databases & Enterprise Research Assistant

### Key Concepts
- **Vector Embeddings:** Numeric arrays representing semantic meaning produced by embedding models (e.g., Sentence Transformers).
- **Similarity Metrics:**
  - *Cosine similarity:* Measures angle between vectors (common for normalized text embeddings).
  - *Euclidean distance (L2):* Measures straight-line distance in vector space.
- **ANN & HNSW:** Approximate Nearest Neighbor (ANN) algorithms trade tiny recall loss for dramatic speedups; **HNSW** builds a multi-layer navigable graph for sub-millisecond/low-millisecond search.
- **Hybrid Retrieval & Reranking:** Combines dense vectors (meaning) + sparse/BM25 (exact terms), fuses ranks (e.g., RRF), applies metadata filters, and optionally reranks top candidates with a cross-encoder.

### Vector Database Comparison
| Database | Architecture | Scalability | Filtering | Integration | Strengths | Limitations | Best Fit |
|---|---|---|---|---|---|---|---|
| **Qdrant** | Rust service (gRPC/REST) | High (distributed cluster) | Rich payload filtering | Strong Python/TS SDKs | Fast HNSW + native sparse/dense hybrid + payload indexes | Separate service to operate | Enterprise RAG, multi-tenant research assistants |
| **pgvector** | PostgreSQL extension | Moderate–High (with PG tuning) | Full SQL + `JSONB` | Single DB with existing SQL | Transactional consistency, `ON DELETE CASCADE`, RLS | Less specialized tuning than dedicated engines at massive scale | Teams already on PostgreSQL/Supabase |
| **Chroma** | Embedded/server (Python/Rust) | Low–Moderate | Metadata dicts | Very simple Python API | Fast prototyping & local notebooks | Less mature for large distributed clusters | Small prototypes & local tools |
| **FAISS** | C++/Python library | In-memory (sharded manually) | Limited (manual) | Embedded in Python | Extremely fast raw vector math | Not a full database (no built-in persistence/auth/CRUD) | Research benchmarks & static indexes |
| **Milvus** | Distributed microservices | Very High | Strong scalar filtering | Good SDKs | Built for billion-scale deployments | Heavy operational footprint | Very large enterprise search |

### Hypothetical Problem: Enterprise Research Assistant
For searching technical PDFs, API docs, and internal engineering notes, **Qdrant** is a strong engineering choice (*not universally "best" for every case* — `pgvector` is equally compelling when strict single-DB SQL transactions are preferred).

```mermaid
flowchart LR
  DOCS["PDFs / API Docs / Notes"] --> ING["Ingestion & Chunking"]
  ING --> EMB["Embedding Model"]
  EMB --> QD["Qdrant (Dense + Sparse + Metadata/Tenant Filter)"]
  Q["User Query"] --> HYB["Hybrid Search + RRF"]
  QD --> HYB
  HYB --> RR["Cross-Encoder Reranker"]
  RR --> LLM["LLM Answer + Citations"]
```
- Access control is enforced using verified server-side `tenant_id` / ACL metadata filters **before** final ranking.

---

## Assignment 3 — Project I Am Proud Of: Aegis Harness

- **Repository:** [https://github.com/viswatejam702-tech/llm-eval-harness](https://github.com/viswatejam702-tech/llm-eval-harness)
- **Overview:** An evaluation and safety harness for LLMs covering factuality, adversarial robustness/red-teaming, demographic bias, paraphrase consistency, LLM-as-a-Judge calibration, regression reporting, and reproducible worker runs.
- **Technologies:** Python, FastAPI, SQLAlchemy, Parquet analytics, Pytest, multi-provider model adapters.
- **Key Engineering Challenges:**
  1. Nondeterministic model outputs across safety and reliability dimensions.
  2. Calibrating automated LLM judges against human-labeled datasets to measure false positives/negatives.
  3. Building crash-recoverable, reproducible evaluation workflows with immutable configs and regression detection.
- **Important Limitations:** Automated judges and benchmark packs do not prove universal real-world safety; human review and domain-specific test suites remain essential.

### Three-Line Explanation (Why It Is Difficult)
1. Evaluating nondeterministic LLM outputs consistently across factuality, safety, and robustness dimensions is inherently noisy.
2. Calibrating automated evaluation judges against human-labelled data requires carefully measuring agreement and controlling false positives and false negatives.
3. Engineering reproducible adversarial test suites, crash-recoverable async workers, and CI regression workflows demands strict provenance and isolation.

---

## Technical References
1. [OWASP Top 10 for Large Language Model Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/)
2. [NIST AI Risk Management Framework (AI RMF 1.0)](https://www.nist.gov/itl/ai-risk-management-framework)
3. [NIST Generative AI Profile (NIST AI 600-1)](https://airc.nist.gov/Docs/1)
4. [MITRE ATLAS (Adversarial Threat Landscape for AI Systems)](https://atlas.mitre.org/)
5. [Hugging Face Transformers Documentation](https://huggingface.co/docs/transformers/index)
6. [Qdrant Documentation](https://qdrant.tech/documentation/)
7. [pgvector Repository & Documentation](https://github.com/pgvector/pgvector)
8. [Sentence Transformers Documentation](https://www.sbert.net/)
9. [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks (Lewis et al., 2020)](https://arxiv.org/abs/2005.11401)
10. [Holistic Evaluation of Language Models (HELM)](https://crfm.stanford.edu/helm/)
