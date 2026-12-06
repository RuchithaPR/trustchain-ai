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
- Prediction latency: 11.9 ms per applicant (CPU only); re-measured with SHAP on Day 3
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

## Day 2 (Dec 2)

### Completed
- Chose design B: the model predicts from stated data, and a separate evidence layer verifies the claims
- Four fields checked: employment, savings_status, checking_status, existing_credits
- Three SIMULATED sources: bank statement, employer record, credit bureau (src/evidence_sources.py)
- Simulated evidence generator, 15% conflict rate, fixed seed (src/evidence_generator.py)
- Provenance per record: evidence ID, source, simulated:// origin, timestamp, reliability (src/provenance.py)
- Reliability scoring: credibility = 0.5 x prior trust + 0.5 x observed agreement (src/reliability.py)
- Conflict detection: VERIFIED / PARTIAL / CONFLICTING verdict and severity per applicant (src/conflict_detection.py)
- Integration with the Day 1 model: CONFLICTING cases go to MANUAL REVIEW (src/decision.py)
- 7 scenario tests, all passing (tests/test_evidence.py)

### Results
- 4000 evidence records (1000 applicants x 4 fields), all SIMULATED
- 593 conflicts (15%)
- Verdicts across all applicants: VERIFIED 524, PARTIAL 369, CONFLICTING 107
- Of 200 test applicants, 23 went to MANUAL REVIEW

### Decisions
- Evidence does not change the model's probability; it lowers confidence or routes to a human
- The 15% conflict rate and the 50/50 reliability blend are our own assumptions, not real data

### Honest limitations
- All evidence is simulated, so it does not make the model more accurate
- Conflicts are random and unrelated to who actually defaults, so this demonstrates the mechanism only
- Every simulated source uses the same conflict rate, so observed agreement is similar across
  sources and the ranking mostly comes from our prior trust values

## Day 3 (Dec 3)

### Completed
- Explainable AI: SHAP values summed back to the original fields, plus per-field
  evidence status (VERIFIED / CONTRADICTED / NO RESULT) (src/explain.py)
- Confidence estimation: evidence score = 0.2 x reliability + 0.5 x consistency
  + 0.3 x completeness; final confidence = model certainty x evidence score (src/confidence.py)
- Missing information detection: lists missing and contradicted fields and the
  action that would resolve each (src/missing_info.py)
- Integration: decide_all() returns decision, confidence level, missing info and
  explanation in one call (src/decision.py)
- Evidence generator now simulates missing evidence (10% rate, our assumption)
- New INSUFFICIENT verdict (fewer than 2 of 4 fields available) routes to MANUAL REVIEW
- Bug found and fixed: reliability.py was scoring only one source, which made
  consistency and reliability collapse to 0/1. The tests did not catch it
  because they never read credibility.
- 21 tests passing (10 evidence, 11 Day 3)

### Results (200 test applicants)
- Decisions: APPROVE 145, REJECT 35, MANUAL REVIEW 20
- Confidence levels: HIGH 104 (accuracy 0.904), MEDIUM 57 (0.684), LOW 39 (0.615)
- Full-dataset verdicts with missing evidence: VERIFIED 553, PARTIAL 361, CONFLICTING 84, INSUFFICIENT 2
- Latency: prediction 12.4 ms, prediction + SHAP 48.4 ms per applicant (CPU only)

### Decisions
- Evidence still does not change the model's probability; it lowers confidence or routes to a human
- Weights (0.2 / 0.5 / 0.3), the 10% missing rate, MIN_AVAILABLE = 2 and the
  HIGH/MEDIUM cut-offs (0.35 / 0.15) are our own assumptions. Cut-offs were
  chosen by inspecting the test distribution, not tuned for accuracy.

### Honest limitations
- Evidence is simulated and conflicts are random, so the HIGH/LOW accuracy gap
  comes mostly from model certainty, not from the evidence layer
- Reliability barely varies between applicants (credibility is per source)
- MEDIUM vs LOW accuracy (0.684 vs 0.615) is within noise at this sample size

## Day 4 (Dec 4): Audit trail and outcome feedback

### Completed
- Audit trail: one record per decision with input, per-field evidence and sources,
  confidence breakdown, SHAP factors, missing info, reasoning and final decision
  (src/audit.py). The actual outcome is deliberately not stored in it.
- Decision history: SQLite table with unique audit IDs and timestamps; retrieve,
  filter and inspect functions (src/history.py)
- Outcome feedback: separate outcomes table; each decision judged CORRECT,
  INCORRECT or NOT_AUTOMATED (manual review) (src/feedback.py)
- Performance evaluation from stored feedback only (src/performance.py)
- End-to-end pipeline (src/pipeline.py) and 10 new tests (31 in total)

### Results (200 test applicants, clean database)
- Automated 180, manual review 20
- Correct 144, incorrect 36, accuracy 0.80
- Bad loans approved 27, good applicants rejected 9
- Accuracy by confidence: HIGH 0.894 (94), MEDIUM 0.717 (53), LOW 0.667 (33)
- On manual-review cases the model would have been wrong 7 of 20

### Honest limitations
- Outcomes are German Credit labels replayed as feedback, not real repayment data
- Accuracy of 0.80 is on automated decisions only and is not comparable to Day 1's
  0.785 on all 200; it is not evidence that the evidence layer improves accuracy
- Only about half of bad applicants are caught; threshold tuning is still open
- MEDIUM vs LOW and the manual-review figure (7 of 20) are small samples
- trustchain.db is git-ignored; it is rebuilt by running src/pipeline.py

## Day 5 (Dec 5): Streamlit frontend

### Completed
- Frontend architecture: Streamlit multipage app (Dashboard.py, pages/, ui/) with a shared
  data layer (ui/data.py) and reusable components (ui/components.py)
- Dashboard: headline statistics, decision summary, accuracy by confidence level,
  recent activity, "How TrustChain AI works" guide
- Decision interface: request form (applicant picker with decision filter) showing
  decision, probability of default, confidence, reasoning and applicant details
- Evidence UI: source reliability scores, conflicts and gaps by field, per-applicant
  evidence table with status, source credibility and evidence IDs
- AI Analysis: SHAP factor chart, confidence breakdown, missing-information list with suggested actions
- Audit Trail: filterable decision history, full audit record with JSON download, outcome feedback
- Backend integration: pages call the existing src/ modules through ui/data.py
  (a Python service layer, no REST API); Reset demo database button in the sidebar
- Testing: 4 UI smoke tests (tests/test_day5.py) plus a manual checklist; 35 tests in total
- Refinement: Dashboard rename, dark theme, gradient header, card-style metrics,
  simulated-evidence banner on every page, replaced deprecated use_container_width

### Decisions
- No separate backend (Day 1 decision): Streamlit calls Python modules directly
- The UI shows decisions for the 200 stored test applicants; it does not score new applicants
- Reset button rebuilds one clean batch, which avoids the doubled-counts problem from Day 4

## Day 6 (Dec 6): Final submission

### Completed
- Final testing: all suites run through run_all_tests.py; fresh-clone test (new venv,
  pip install -r requirements.txt, tests and app) passed
- README, architecture and workflow diagrams (Mermaid in README, PNGs in docs/)
- Repo cleanup: removed unused src/engine.py; .gitignore covers venv, .venv, __pycache__, *.db
- Read the official challenge (SNH-AI-05) and found two gaps; closed them:
  - src/learning.py: learned accuracy per confidence level from outcome feedback,
    and rule-based error attribution for wrong decisions
  - Shown on the Decision page and in the Audit Trail "Learning and errors" tab
- 5 new tests; 40 tests passing in total

### Results
- Learned accuracy HIGH 0.885, MEDIUM 0.709, LOW 0.657
- 36 errors by likely cause: confident model error 16, evidence gap 9,
  relied on contradicted evidence 7, near decision boundary 4

### Honest limitations
- Learned accuracy is shown, but does not change routing or retrain the model
- It is computed on the same 200 replayed outcomes, so it demonstrates the loop
- Error causes are rule-based flags, not proof of causation
- Evidence graph is not built as a graph
- Threshold tuning is still open (27 bad loans approved)

### Pending
- PPT, demo video, submission form