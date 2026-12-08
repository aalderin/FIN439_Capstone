# Capstone Submission Manifest (14 Rows) — Working Checklist

**Course:** FIN 43900 (AI in Finance), Fall 2026, Purdue University  
**Canonical Repository:** https://github.com/aalderin/FIN439_Capstone  

> Confirm all links, logged-out access, video transcripts, and the Brightspace receipt before final submission.

| Row # | Manifest Item | GitHub / Submission Location | Status |
| :---: | :--- | :--- | :--- |
| **1** | **Repository URL** | [FIN439_Capstone](https://github.com/aalderin/FIN439_Capstone) & [README.md](https://github.com/aalderin/FIN439_Capstone/blob/main/README.md) | Updated; independent README cold run open |
| **2** | **Research Evolution (Editions A/B)** | *Not required for Capstone (Editions A & B kept for own comparison)* | Exempt |
| **3** | **Decision Memo** | [docs/decision-memo.md](https://github.com/aalderin/FIN439_Capstone/blob/main/docs/decision-memo.md) | Complete (attach to Brightspace) |
| **4** | **Validation & AI Use + Locked Record** | [docs/validation-and-ai-use.md](https://github.com/aalderin/FIN439_Capstone/blob/main/docs/validation-and-ai-use.md), [terminal_growth_prediction.md](https://github.com/aalderin/FIN439_Capstone/blob/main/terminal_growth_prediction.md) ([commit f6b1a2c](https://github.com/aalderin/FIN439_Capstone/commit/f6b1a2c)), [terminal_growth_test_result.md](https://github.com/aalderin/FIN439_Capstone/blob/main/terminal_growth_test_result.md) | Complete (attach `docs/validation-and-ai-use.md` to Brightspace) |
| **5** | **Video 1 — Build & AI Check ($\le$ 6:00)** | [FIN439 Capstone Video1](https://youtu.be/Hz1KgeFmuAw) | 4:47; verify access |
| **6** | **Transcript 1** | [docs/transcript-video-1.txt](docs/transcript-video-1.txt) | Draft; check against recording |
| **7** | **Video 2 — Technical Overview ($\le$ 10:00)** | [FIN439 Capstone Video2](https://youtu.be/PJdvZLV4p-o) | 7:48; verify access |
| **8** | **Transcript 2** | [docs/transcript-video-2.txt](docs/transcript-video-2.txt) | Draft; check against recording |
| **9** | **Video 3 — Committee Presentation ($\le$ 8:00)** | [FIN439 Capstone Video3](https://youtu.be/VfpvrI7SPdE) | 5:55; verify access |
| **10** | **Transcript 3** | [docs/transcript-video-3.txt](docs/transcript-video-3.txt) | Script-based draft; check against recording |
| **11** | **Repository Access & Visible Output** | Public repo; [capstone_visible_output.md](https://github.com/aalderin/FIN439_Capstone/blob/main/capstone_visible_output.md), [requirements.txt](https://github.com/aalderin/FIN439_Capstone/blob/main/requirements.txt), [evidence_graph.csv](https://github.com/aalderin/FIN439_Capstone/blob/main/evidence_graph.csv) | Upload updated files and verify logged-out |
| **12** | **Optional Deployed App** | None recorded — local Streamlit app via `README.md` (`streamlit run capstone_app.py`) | Local execution verified |
| **13** | **Launch-Post Draft (~800 words)** | [docs/launch-post.md](https://github.com/aalderin/FIN439_Capstone/blob/main/docs/launch-post.md) | Complete (attach/upload; publishing optional) |
| **14** | **AI-Component Pointer** | [capstone_ai.py](https://github.com/aalderin/FIN439_Capstone/blob/main/capstone_ai.py): `build_committee_prompt`, `build_committee_qa_prompt`, `call_purdue_genai`, `validate_ai_response`; validation in [docs/validation-and-ai-use.md](https://github.com/aalderin/FIN439_Capstone/blob/main/docs/validation-and-ai-use.md) | Complete and verified |

## Timestamped Video Evidence Index

- **Video 1:** 0:00 introduction and disclosure; 0:29 connection between the projects; 2:04 sensitivity tests; 3:02 validation and AI checks.
- **Video 2:** 0:00 introduction and architecture; 1:15 running the pipeline; 3:53 AI component and guardrails; 5:28 validation tests and limitations.
- **Video 3:** 0:00 introduction; 0:39 standalone portfolio; 3:10 concentration stress; 4:33 conditions for reopening the decision.

## Pre-Submission Checklist

- [x] `README.md`, `docs/decision-memo.md`, and `docs/launch-post.md` open with both required statements (AI disclosure + education, not investment advice).
- [x] `requirements.txt` and `.env.example` included (no real secrets or `.env` committed).
- [x] `docs/validation-and-ai-use.md` includes pre-committed Locked Changed-Input Record (`f6b1a2c`), observed Purdue GenAI Studio response + challenge, and Dec 7 matrix/guardrail verification.
- [ ] Push today's updated files (`README.md`, `requirements.txt`, `capstone_ai.py`, `capstone_app.py`, `capstone_visible_output.md`, `capstone-submission-manifest.md`, `docs/validation-and-ai-use.md`, `docs/launch-post.md`) to `FIN439_Capstone`.
- [ ] Complete independent README-only cold run in [`studio_2_cold_review.md`](studio_2_cold_review.md).
- [ ] Verify captions, logged-out access, and transcripts against the recordings.
- [ ] Attach `docs/decision-memo.md`, `docs/validation-and-ai-use.md`, `docs/launch-post.md`, and transcripts to Brightspace and verify submission receipt.
