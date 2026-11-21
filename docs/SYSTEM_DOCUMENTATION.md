# System documentation

## Document chat: modes, model and upload time

**Settings (.env).** `RAG_MODE` = baseline | ladder | summaries | both (chosen: both). `RAG_LLM` = nvidia | ollama (chosen: nvidia, for the document chat only; other agents stay on Ollama). NVIDIA settings: `NVIDIA_API_KEYS` (comma-separated, tried in turn), `NVIDIA_MODEL`. The chat falls back to Ollama if the hosted API returns nothing.

**Modes.**
- baseline: search once; refuse if the best match is weak.
- ladder: on a weak first search, reword the question and search again, read excerpts from across the document, run a yes/partly/no sufficiency check, then answer or refuse.
- summaries: at upload, summaries are written per section, per group of sections and for the whole document, and searched together with the text. Documents under 8 chunks get none.
- both: summaries and the ladder.

**Upload flow.** The file is read, split and indexed; the upload returns and chat works on the text. Summaries are then written in the background. Measured (hosted model, one run): 1 to 2.5 minutes per document, about 5.5 minutes for the three test PDFs (134 s reading, 101 s indexing, 95 s summaries). Summaries are not shown as "building" or "ready" in the app yet. With local gemma they would take hours.

**Why this choice.** On 39 questions over 3 PDFs, summaries lifted whole-document coverage from about 0.5 to 0.73 when the router was right, and the ladder stopped refusals (21% to 0%) when it was wrong; only "both" worked in both cases. Local gemma3:4b answered about as well as the hosted model but took about 31 s per question against 2.4 s. Results and answers are on the Evaluations page (Chat modes and Chat models tabs); reasoning is in learnings.md.

**Known gaps.** The router can send a document question to chat (for example "difference between a 301 and a 302 redirect"); a weak passage can pass the relevance gate and produce a made-up answer; summaries can push out the exact passage on some questions.

## Due diligence: settings and saved runs

**Settings (.env).** `DILIGENCE_LLM` = nvidia | ollama (chosen: nvidia; the filing's text is sent to the hosted service, so use `ollama` for private documents). It uses the same `NVIDIA_API_KEYS` and `NVIDIA_MODEL` as the document chat and falls back to Ollama if the hosted call returns nothing.

**Saved runs.** Every analysis is saved as one JSON file in `backend/diligence_data` and listed on the Due Diligence page (filename, date, risks, focus text, verdict). A run can be opened later or deleted after a confirmation. A failed save never loses the analysis.

## Compliance: settings and saved runs

**Settings (.env).** `COMPLIANCE_LLM` = nvidia | ollama (chosen: nvidia; the policy text is sent to the hosted service). Same `NVIDIA_API_KEYS` and `NVIDIA_MODEL` as the other features, with a fallback to Ollama if the hosted call returns nothing. A 4B local model is far weaker at this task and was not tested.

**How a check runs.** A policy is read once by the model (one call per regulation) with a verbatim quote per item; the quote must be found in the policy text; two differently worded questions judge each quote on its own; items that are not verified are searched for again from the closest passages. About 30 to 60 seconds per policy for GDPR and CCPA together. Items: 14 for GDPR Article 13 and 14 for the CCPA, defined in `backend/agents/compliance_items.py` (change a prompt there, then rerun the compliance suite on the Evaluations page).

**Saved runs.** Every check is saved as one JSON file in `backend/compliance_data` (the quotes are in it; the uploaded policy is not) and listed on the Compliance page; a run can be opened or deleted after a confirmation.

**Evaluation data.** `backend/evals/data/compliance/` holds `labels.json`, the answer key (one reviewer), and a `policies/` folder for 11 real privacy policies (7 used to write the prompts: anthropic, appian, atlassian, groq, leetcode, nvidia, stripe; 4 added after they were frozen: dropbox, github, spotify, zoom). The policies are not committed to git. To rerun the suite, save each policy's text as `policies/<name>.txt` (the file names are the keys in `labels.json`); the answer key was made against the versions read in November 2026, so a later version of a policy can differ. The suite then reruns the pipeline live and takes about 10 minutes.

## Sample data

Everything used to try or test the app, kept apart from the data the app writes (`backend/rag_data`, `backend/kg_data`, `backend/diligence_data`, `backend/compliance_data`) and from the eval fixtures (`backend/evals/data`):

- `backend/sample_data/knowledge-graph/` three short press-release style text files for the knowledge graph.
- `backend/sample_data/compliance/` seven real privacy policies (Anthropic, Appian, Atlassian, Groq, LeetCode, NVIDIA, Stripe) as text, to upload to the Compliance page. Not committed to git: they are other companies' texts.
- `backend/sample_data/diligence/filings/` 170 company annual reports (PDF) from the UDA TatHybrid benchmark, for trying due diligence and for the annual-report question benchmark.
- `backend/sample_data/diligence/tat_qa.csv` the benchmark's questions and answers for those reports.

Nothing in the code reads these folders; they are inputs to upload or to point an eval at.