# TrustChain AI Development Log

## Day 1 (Dec 1)

### Completed
- Architecture, domain (loan approval) and stack finalised
- Environment, folders and git set up
- German Credit dataset downloaded and prepared (80/20 split)
- Random Forest and Logistic Regression trained
- Engine v0 predicts probability of default per applicant
- Read official SNH'26 rules, submission form and PPT format

### Results
- Logistic Regression: accuracy 0.775, AUC 0.799
- Random Forest: accuracy 0.785, AUC 0.790 (models essentially tied)
- Confidence >= 0.4: 104 applicants at 0.91 accuracy
- Confidence < 0.4: 96 applicants at about 0.65 accuracy
- Weakness: only 27 of 60 bad applicants caught (33 wrongly approved)

### Submission checklist data (AI track)
- Models: Random Forest (300 trees), Logistic Regression baseline
- Provider: scikit-learn (open source), no external AI API
- Dataset: German Credit (UCI, via OpenML), 1000 rows
- Fine-tuning: none, models trained from scratch
- Training time: 0.37 s
- Prediction latency: 11.9 ms per applicant (CPU only; re-measure with SHAP on Day 3)
- Hardware: 12-core Intel CPU, no GPU
- Token usage: not applicable (no LLM used)

### Decisions
- Dropped personal_status and foreign_worker (fairness choice)
- Random Forest chosen as main model (works with SHAP)
- Streamlit + SQLite, no separate backend

### Rules compliance notes
- Build phase Dec 1-6; submit on the evening of Dec 5 or early Dec 6, not last minute
- Disclose: German Credit dataset, scikit-learn, SHAP, Streamlit, pandas
- Evidence-source records (bank statements etc.) are SIMULATED: label them
  clearly everywhere (app, README, deck, video)
- Be able to explain every module in my own words
- Submission needs: GitHub repo (accessible), demo video (max 5 min),
  Google Drive PPT/PDF (anyone with link can view), Registration ID, Project ID
- PPT must follow the official 5-section format plus the AI checklist
- Judging: technical 25, innovation 20, impact 20, UX 15, scalability 10, presentation 10

### Pending
- Day 2: evidence sources, provenance, conflict detection
- Day 3: SHAP explanations, confidence score, missing info,
  decision threshold tuning
- Day 4: audit trail, outcome feedback
- Day 5: frontend, testing; add a short "how this scales" section
- Day 6: README, demo video, deck, final submission