# Most Complex Python Code Reference — Aegis Harness

> Note: This assignment repository does **not** copy the full Aegis Harness codebase. It documents and links to the actual implementation in the repository below.

- **Repository:** [https://github.com/viswatejam702-tech/llm-eval-harness](https://github.com/viswatejam702-tech/llm-eval-harness)
- **Key Source Files:**
  - [`aegis_lab/workers/runner.py`](https://github.com/viswatejam702-tech/llm-eval-harness/blob/main/aegis_lab/workers/runner.py)
  - [`aegis_lab/api/router.py`](https://github.com/viswatejam702-tech/llm-eval-harness/blob/main/aegis_lab/api/router.py)
  - [`aegis_lab/storage/models.py`](https://github.com/viswatejam702-tech/llm-eval-harness/blob/main/aegis_lab/storage/models.py)

## 1. What Makes This Code Technically Complex
`aegis_lab/workers/runner.py` (469 lines) coordinates multi-step LLM evaluation runs against remote and local model adapters while maintaining strict reproducibility, crash recovery, and tenant isolation:
- Captures runtime provenance (`git_commit`, `lockfile_sha256`, Python/PyTorch versions, CPU/CUDA device specs) via `capture_environment_metadata()` cached with `@lru_cache(maxsize=1)`.
- Implements lease-based crash recovery (`recover_orphaned_runs()`) so interrupted `RUNNING` jobs are safely re-queued instead of hanging indefinitely.
- Coordinates SQLAlchemy ORM state (`EvalRunRecord`, `ExperimentRecord`, `WorkerHeartbeatRecord`, `AuditLogRecord`) alongside columnar Parquet analytics (`ParquetAnalyticsStore`).

## 2. How Asynchronous Execution Works
- FastAPI request handlers in `aegis_lab/api/router.py` enqueue idempotent evaluation jobs rather than blocking HTTP connections during slow model inference.
- `WorkerPool` executes async evaluation tasks concurrently with bounded limits, heartbeat updates, and graceful shutdown/recovery hooks.

## 3. Error Handling & Reproducibility
- External calls (`git rev-parse`, model adapter invocations, optional `torch` inspection) are wrapped defensively so missing optional dependencies report `"not_installed"` or `"unknown"` instead of crashing the worker.
- Every experiment links to immutable configuration hashes, dataset hashes, and SHA-256 lockfile digests so evaluations can be audited and reproduced.
