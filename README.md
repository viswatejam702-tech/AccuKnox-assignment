# AccuKnox Assignment (Assignments 1, 2 & 3)

Clean, reproducible Python 3.11+ assignment repository covering:
- **Problem 1:** Open Library REST API retrieval → validated SQLite storage → terminal table.
- **Problem 2:** Local FastAPI student-scores API + `requests`/`pandas`/`numpy`/`matplotlib` analysis & bar chart (`outputs/student_averages.png`).
- **Problem 3:** Validated CSV import (`sample_data/users.csv`) → normalized emails → transactional SQLite storage with import summary.
- **Problem 4 & 5:** Architectural references to [Aegis Harness](https://github.com/viswatejam702-tech/llm-eval-harness) and [Verified RAG](https://github.com/viswatejam702-tech/verified-rag).
- **Assignments 2 & 3:** Interview-ready technical study draft in `documentation/assignment_2_3_research.md`.

## Architecture
```mermaid
flowchart LR
  OL["Open Library API"] --> P1["problem1/books_api.py"] --> DB[("SQLite: database/accuknox.db")]
  API["problem2/student_scores_api.py (FastAPI)"] --> P2["problem2/student_analysis.py"] --> PNG["outputs/student_averages.png"]
  CSV["sample_data/users.csv"] --> P3["problem3/csv_import.py"] --> DB
```

## Setup (Windows PowerShell)
```powershell
Set-Location "AccuKnox-assignment"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run Each Problem
### Problem 1 — Books API → SQLite
```powershell
python problem1/books_api.py --query "python programming" --limit 5
```

### Problem 2 — Student Scores API & Bar Chart
Start the API in one terminal:
```powershell
uvicorn problem2.student_scores_api:app --host 127.0.0.1 --port 8000
```
Run the analysis client in a second terminal:
```powershell
python problem2/student_analysis.py --api-url http://127.0.0.1:8000/students
```
Generated chart: `outputs/student_averages.png`.

### Problem 3 — CSV Import → SQLite
```powershell
python problem3/csv_import.py --csv sample_data/users.csv
```

## Run Automated Tests (100% Offline)
```powershell
pytest -v
```

## Database Schema (`database/schema.sql`)
- `books`: `book_id`, `source_id` (`UNIQUE`), `title`, `author`, `publication_year` (nullable), `created_at`
- `users`: `user_id`, `name`, `email` (`UNIQUE`, normalized lowercase), `created_at`

## Documentation
- [python_code_reference.md](documentation/python_code_reference.md) — Problem 4 (Aegis Harness)
- [database_code_reference.md](documentation/database_code_reference.md) — Problem 5 (Verified RAG `schema.sql`)
- [assumptions.md](documentation/assumptions.md) — Data handling & edge-case notes
- [assignment_2_3_research.md](documentation/assignment_2_3_research.md) — Assignments 2 & 3 study draft
