# TrustChain AI: Submission Text

## One-line pitch
Verify the Evidence. Explain the Decision. Audit the Outcome.

## Short description (about 50 words)
TrustChain AI is an evidence-driven, explainable and self-auditing decision engine for loan applications. It checks applicant claims against supporting evidence, flags conflicts and missing details, estimates confidence, explains its reasoning, and keeps a traceable audit record of every decision. All evidence in this demo is simulated.

## Problem
Loan AI usually trusts whatever an applicant states, gives a score with little explanation, and leaves no clear record of why a decision was made.

## Solution
A Random Forest predicts the probability of default from the stated data. Three simulated sources (bank statement, employer record, credit bureau) verify four stated fields. Confidence combines model certainty with evidence reliability, consistency and completeness. Contradicted or insufficient evidence goes to a human reviewer. Every decision is saved with its evidence, reasoning and confidence, and later compared with the actual outcome.

## Key features
- Evidence verification of four claimed fields, with source and provenance for every record
- Conflict detection (VERIFIED, PARTIAL, CONFLICTING, INSUFFICIENT)
- Confidence estimation from reliability, consistency and completeness
- Explainability: SHAP factors plus per-field evidence in plain language
- Missing-information detection with what would resolve each gap
- Automatic routing of doubtful cases to MANUAL REVIEW
- Audit trail with a unique ID and timestamp, downloadable as JSON
- Outcome feedback and performance evaluation
- Streamlit app: dashboard, decision, evidence, AI analysis and audit trail pages

## Technology stack
Python, scikit-learn (Random Forest, Logistic Regression baseline), SHAP, pandas, Streamlit, SQLite. Dataset: German Credit (UCI, via OpenML), 1000 rows. No external AI API and no LLM. CPU only.

## Results (200 held-out test applicants)
180 decided automatically, 20 sent to manual review. Accuracy on automated decisions 0.80. Accuracy by confidence: HIGH 0.894, MEDIUM 0.717, LOW 0.667. 35 automated tests pass.

## Honest limitations
Evidence is simulated and conflicts are random, so the evidence layer demonstrates the mechanism and does not improve accuracy. Only about half of bad applicants are caught; threshold tuning is future work. The app shows decisions for the stored test applicants and does not score new applicants live.

## Links (fill in)
- GitHub repo: https://github.com/RuchithaPR/trustchain-ai
- Demo video: (add link)
- PPT / PDF on Google Drive: (add link)
- Registration ID: (add)
- Project ID: (add)