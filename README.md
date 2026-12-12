# Urban Company discovery engine

An AI-assisted pipeline that reads public Urban Company reviews, finds what customers talk about, counts it fairly and checks itself against hand labels. Built for a product management case on the share of customers who book again within 90 days.

**Try it and see the results:** https://uc-home-gaps.vercel.app/engine
**Prototype built from the findings:** https://uc-home-gaps.vercel.app

## Pipeline
| Step | Script | What it does |
|---|---|---|
| Profile | `profile_reviews.py`, `profile_periods.py` | Checks the review file: columns, dates, ratings |
| Clean | `make_clean.py` | Keeps reviews from Jan 2025 to Nov 2026 (9,014 of 35,000) |
| Protect | `mask_pii.py` | Masks personal details before any AI sees the text |
| Sample | `make_samples.py` | Inside each of 23 months, shuffles at random (seed 42): 13 per month to Sample A (299), the next 65 to Sample B (1,495). No overlap. Saves month sizes for weighting |
| App Store | `fetch_appstore.py` | 450 reviews from Apple's public reviews feed (India) |
| Golden set | `make_golden.py` | 20 items for hand labelling before any AI output |
| Pass 1 | `pass1.py`, `prompts/pass1.txt` | Open reading with no themes given: 299 reviews gave 464 topics |
| Codebook | (by a person) | 14 themes plus "no clear point". Theme 13 widened after a gap found while labelling the golden set |
| Pass 2 | `pass2.py`, `prompts/pass2.txt` | Tags each topic with theme, sentiment and service category. Code checks every quote word for word and drops any it cannot find. Resumes after busy-server errors |

Model: Gemini 3.5 Flash Lite, temperature 0, free tier. Key and model name in `.env` (see `.env.example`).

## Results (summary)
- Play Store Sample B: 1,494 reviews, weighted by month. App Store: 450 reviews (about 6 weeks). The two stores agree on the order of the main themes: job quality, getting help, general praise, price.
- Theme 13 (booking again, other jobs, going elsewhere): about 11% on both stores. All 170 Play Store rows were relabelled by hand: only 4 of 40 "going elsewhere" reviews say the person actually used someone else, and people who say they are leaving almost always describe something going wrong first.
- In open reading, only 1 of 464 topics was about booking again. Reviews cannot see quiet non-returners, so the survey and interviews cover them.

## Quality
- Golden set: main theme found in 18 of 20 (exact same set of themes in 9 of 20).
- Consistency: three runs on the same 17 items scored 15, 15 and 16.
- Invented quotes: all dropped by code (Sample B 11 of 2,444; App Store 2 of 688).

## Data
The raw review files are not in this repository. They are public reviews, but I do not republish them. They stay on my laptop. `data/` is git-ignored.

## Who wrote what
Code and prompt drafts written with Claude (Anthropic) and run by me. The codebook, the 20 golden labels and the hand-labelled theme 13 rows are mine.