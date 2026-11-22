# Report Evidence & Consistency Checklist (for 08_Project_Report_Draft.docx)

Status: DRAFT, NOT COMPLETE. Student-written text and institutional facts are still missing.

## A. Section → source map
| Report part | Source |
|---|---|
| Abstract, Ch1 intro, Ch2 literature, Ch3 intro, Ch4 (4.1–4.18), Ch8 conclusion/future work | IEEE paper text, verbatim (grey "⟨paper §…⟩" tags) |
| Equations 4.1–4.21 | Paper equations (1)–(21), transcribed from the PDF |
| Fig 4.1, 4.3 | Cropped from paper PDF (Figs 1, 5) |
| Fig 4.2, 4.4–4.7 | Project figure folder (4.7 is a mock; flagged) |
| Tables 4.1, 4.2 | Paper Tables II, I |
| Table 4.3 (counts) | Code + CSV row counts |
| Ch5 | Actual src/, config/, requirements |
| Ch6 | Audit checks V1–V7 (validation, not unit tests; none exist) |
| Ch7 tables/figures | Project result CSVs and plots |
| Appendices A–E | Actual configs, code excerpts, existing summaries/diagrams |

## B. Paper vs code/CSV discrepancies (flagged in the report as CHECK:, listed P01–P23 in 05)
- Experiment counts: paper 144 / 2,304 are combinations; actual 4,964 (Track A) + 40,256 (Track B) = 45,220.
- Homomorphic branch: code rescales min–max (standard branch clips); paper Fig. 1 says "Range Clipping". Homomorphic ≈14.5 dB vs standard ≈24.5 dB.
- Paper has no results section; its Conclusion claims have no in-paper data. Stray AI note in the Conclusion omitted and flagged (P01).
- Paper author line "Tripti" → must be "Tripty" (P23).
- Lit-review: wrong "Lu et al." / "Zhao et al." names; [3] numbers; refs [5], [13]–[20] unverified.
- CNR/ENL: same fixed ROI boxes for all 17 datasets, not homogeneous; ENL–PSNR Spearman 0.98.
- MSBTD: dictionary trained on the same averaged reference → not a blind comparison; 23.49 dB (min-max) vs 26.76 dB (native /255).
- Default db4/L3/soft/bayes (25.35 dB) is below Gaussian σ=2 (26.91 dB) on 17/17 datasets; fixed-best sym8/L4/soft/sure sits on the grid edge.
- Script-drawn figures vs instructor's no-AI-diagrams rule (P22).

## C. 11-point audit
1. Paper sections represented: yes.
2. No contradiction: contradictions are flagged, not hidden.
3. Original figures: included (paper Figs 1, 5 by crop; project figures for the rest). Paper Figs 4, 8, 9 and the mock figures need your decision (P22).
4. Tables from verified CSVs: yes (generated programmatically). Spot-check against CSVs recommended.
5. Citations map to references: yes (citation_map.csv). Reference content partly unverified.
6. "Tripty Singh" in report: yes (0 "Tripti" in report and earlier deliverables except the quoted correction note).
7. Names/roll numbers: consistent but roll numbers are inferred from the paper's e-mails; confirm.
8. No fabricated institutional details: none added; gaps shown in boxes.
9. Render: 78 pages via LibreOffice, no blank pages or broken images found. Open once in Word to confirm and update the static TOC.
10. Opens as .docx: built with python-docx; LibreOffice renders it.
11. Placeholders: all are yellow "STUDENT TEXT REQUIRED" boxes. Not completed content.

## D. Still needed from you
Institutional: course name/code, guide designation, submission date, academic year, roll-number confirmation, any official template, certificate/declaration/acknowledgement text, HOD/examiner names if required.
Student-written (yellow boxes): Abstract check, all of Ch1 student boxes (motivation, problem statement, objectives, scope, contributions, organization), Table 2.1 and Ch2 subsection prose, all Ch3 sections, Ch4 explanation boxes, Ch5 explanations, Ch6 narrative, all Ch7 discussion/interpretation, Ch8 limitations/contributions, Appendix F screenshots.
Decisions: script-drawn diagrams; whether to correct the IEEE paper (see 05).
