# NEXUS

Local-first document intelligence. Ask questions over your own documents, check privacy policies against GDPR Article 13 and CCPA items, analyse due-diligence filings with every figure checked against the source, and explore entity graphs. Runs on your machine; the document chat, due diligence and compliance can optionally use a hosted model, set in `.env`. Every module is benchmarked.

![Overview](docs/screenshots/01-overview.png)

## What it does

| Module | Capability |
|---|---|
| **Knowledge RAG** | Hybrid retrieval (BM25 + dense vectors, RRF fusion, cross-encoder rerank). A conversation layer sits on top: one model call routes each message (chat, question, overview, multi-part), follow-ups are rewritten into standalone questions, and chat memory is saved between sessions. Answers carry numbered citations; questions the documents can't answer are refused. Four chat modes handle whole-document questions (baseline, ladder, summaries, both). |
| **Knowledge Graph** | A persistent workspace graph built from uploaded PDFs / text. Facts are typed as acquisition, investment, partnership, competition, supply, leadership or launch, with year, amount and the source sentence. Deal feed, company profiles, "what's new" per upload, filters, plain-language questions answered from graph facts, shortest-path queries, CSV / GraphML export. |
| **Due Diligence** | Upload an annual report (text layer, OCR on scanned pages). The filing is indexed by section and searched per topic; every figure and risk the model reports must carry a verbatim quote that is checked against the filing. Severity follows the quote's wording, and the summary and verdict are built by rules from verified signals (going-concern doubt, cash runway, covenants, equity). Every run is saved on the page. |
| **Compliance** | Finds what a privacy policy states for each GDPR Article 13 and CCPA item and shows the exact passage. A hosted model reads the policy and must quote it; the quote is checked against the text and judged twice, and anything not verified is searched for again. Each item ends disclosed, needs review or not found. It reports what the policy says, not what the company does. Every check is saved on the page. |
| **Evaluations** | Every module above has measured results, shown on one page where the suites can also be run. |

## Key results

| Area | Benchmark | Result |
|---|---|---|
| Retrieval | SQuAD v2 (300 questions, 1,204 paragraphs) | recall@5 **0.98**, MRR **0.94** |
| Retrieval | GDPR Q&A (300 questions, 99 articles) | article hit@5 **0.95**, MRR 0.87 |
| Reranking gain | vs. hybrid without rerank | +0.07 MRR (SQuAD), +0.13 MRR (GDPR) |
| Abstention | 6 articles held out of the index | AUROC **0.996**, balanced accuracy 0.95 |
| Answer quality | 40 questions, local 4B model | contains-gold 0.90, citation hit 0.83, faithfulness 0.60 |
| Annual-report questions | UDA TatHybrid, 303 questions over 20 reports | **41.7** (paper: GPT-4-Turbo 43.5); arithmetic questions 21.0 |
| Due diligence | 4 real annual reports, 5 key figures each | **20 of 20** correct, same verdicts on two passes (prompts were tuned on these filings) |
| Knowledge graph | text written before the fixes | 12 of 14 facts found; on three press-release files 31 of 35 facts, every kept edge useful |
| Knowledge graph | 30 labelled sentences | triple F1 0.76, entity resolution 0.92 |
| Compliance | 11 real privacy policies, 296 labelled cells | precision **0.97**, recall **0.92**; on 4 policies added after the prompts were frozen: precision 0.99, recall 0.91 |
| Test suite | pytest | 346 tests |

Retrieval ablation (MRR@10):

| | BM25 | Dense | Hybrid (RRF) | Hybrid + rerank |
|---|---|---|---|---|
| SQuAD v2 | 0.864 | 0.785 | 0.863 | **0.937** |
| GDPR | 0.796 | 0.655 | 0.744 | **0.874** |

## Architecture

![Architecture](docs/architecture.svg)

### Pipelines

![Knowledge RAG pipeline](docs/rag-pipeline.svg)

![Knowledge graph pipeline](docs/kg-pipeline.svg)

![Due diligence pipeline](docs/diligence-pipeline.svg)

![Compliance pipeline](docs/compliance-pipeline.svg)

## Tech stack

- **Backend:** Python 3.10, FastAPI, Pydantic v2, httpx
- **Retrieval:** FAISS, rank-bm25, sentence-transformers (MiniLM-L6 encoder, MS-MARCO cross-encoder)
- **NLP / ML:** spaCy, DeBERTa-v3 NLI (Transformers, PyTorch), NetworkX
- **Documents:** PyMuPDF, pdfplumber, RapidOCR for scanned pages (CPU, no extra install)
- **LLM:** Ollama (any local model) by default; an optional hosted model (NVIDIA) for the document chat, due diligence and compliance. Chosen per feature in `.env`
- **Frontend:** React 18, Vite, Recharts, react-force-graph, Lucide
- **Testing:** pytest, pytest-asyncio

## Screenshots

| Overview | Knowledge RAG |
|---|---|
| ![Overview](docs/screenshots/01-overview.png) | ![Knowledge RAG](docs/screenshots/02-knowledge-rag.png) |

| Knowledge Graph | Compliance |
|---|---|
| ![Knowledge Graph](docs/screenshots/03-knowledge-graph.png) | ![Compliance](docs/screenshots/04-compliance.png) |

| Due Diligence | Evaluations |
|---|---|
| ![Due Diligence](docs/screenshots/05-due-diligence.png) | ![Evaluations](docs/screenshots/06-evaluations.png) |

## Setup

Requires Python 3.10, Node 18+, and [Ollama](https://ollama.com) (for local generated answers and summaries).

```powershell
# 1. Config (model and Ollama settings live in .env)
copy .env.example .env

# 2. Backend
python -m venv venv
venv\Scripts\activate
cd backend
pip install -r requirements.txt

# 3. Local LLM (any model works; set OLLAMA_MODEL in .env)
ollama pull gemma3:4b

# 4. Run the API (http://localhost:8000/docs)
uvicorn main:app --port 8000

# 5. Frontend (new terminal, http://localhost:5173)
cd frontend
npm install
npm run dev
```

To use the hosted model for the document chat, due diligence or compliance, set `RAG_LLM`, `DILIGENCE_LLM` or `COMPLIANCE_LLM` to `nvidia` and add your keys in `.env`. Document text is then sent to that service. Compliance needs it: a small local model is far weaker at this task.

## Tests and evaluations

```powershell
cd backend

pytest                                   # unit + API tests (fake models)
pytest -m model                          # tests that load real models

python -m evals.fetch_data               # download SQuAD v2
python -m evals.runner                   # run every eval suite
python -m evals.runner rag_squad kg      # run selected suites
python -m evals.runner --limit 100       # smaller samples
```

Results are written to JSON and shown on the Evaluations page, where suites can also be run.
