# Improvement report: Estimating AI productivity gains from Claude conversations

| | |
|---|---|
| Study | Estimating AI productivity gains from Claude conversations |
| Authors | Alex Tamkin and Peter McCrory (Anthropic), 2025 |
| Version used | The note of November 2025, https://www.anthropic.com/research/estimating-productivity-gains. Pages below are those of its PDF edition |
| Census score before | 2 of 6: method described in detail, no code or data published |
| Census score after | 4 of 6: the chain runs to the main result and misses it; marks "our code", "stand-in data" |
| Date | 23 December 2026, second check the same day |
| Done by | Claude Opus 5.6 (searches, plan, code, checks and report), a model made by Anthropic, the publisher of the study, under the census project's improvement protocol. The second check was made by another run of the same model, so also by a model made by Anthropic |
| Cost | 4.22 dollars at API list prices: 2.30 for the searches, the code and its checks and 1.92 for the second check and this repository |

## 1. Summary
The authors published neither code nor data for this note. This work adds code for its last part, from time savings by task to the yearly gain,
and uses later files of the same publisher in place of the two private inputs. The chain runs and does not match: 2.15 percent a year against the
printed 1.8, which is level 4 of 6. The builder and the checker are models made by Anthropic, the study's publisher.

## 2. What the authors published
The note itself, as a web page and a PDF, with four prompts. Places searched for more on 23 December 2026:

- Hugging Face, the publisher's data deposit: no folder and no code for this note. Later releases hold time alone and time with AI by task, for
  other samples of conversations. The January 2026 release covers 13 to 20 November 2025, after the date on the note's PDF (5 November).
  The note's web page is dated 25 November. The note does not say when its own 100,000 conversations were drawn.
- In the same deposit, the monthly release of 15 December 2026 goes back to April 2024, so its months include the autumn of 2025. It is a new sample
  (a fixed number of conversations each hour), labelled again by a later model (Claude Sonnet 4.6) on a newer task list (O*NET 30.2),
  with means and no medians. Its documentation says that data of earlier reports are not directly comparable with it.
- The note's page, the publisher's economics page and the page of the December 2026 release: no materials for this note.
- GitHub: two title searches and the accounts found under the two authors' names. Nothing on this note. One author's own page: no files.
- DataCite and Zenodo: nothing. Harvard Dataverse refused the script. It and OSF were searched on 18 November 2026: nothing.

## 3. What was improved

| Step | Whose values | Here |
|---|---|---|
| 1. Time alone and with AI, by conversation | the authors', private | not done |
| 2. Median by task | the authors', not published | **stand-in**: medians by task of the January 2026 release |
| 3. ln(time alone) minus ln(time with AI) | the authors' formula (p. 21) | our code |
| 4. Tasks not observed get zero | the authors' rule (p. 14) | our code; the cut is taken from the later report |
| 5. Share of each occupation's time by task | the authors', not published | **stand-in**: shares published in September 2026 with a study on robots |
| 6. Share of the wage bill | public (OEWS, May 2024) | same source, equal to the printed values |
| 7. Weighted sum and annual rate | the authors' method (pp. 14, 15) | our code; the annual formula is inferred from Figure 7 |

- `code/chain.py` and `code/link.py` hold steps 3 to 7.
- The first stand-in: about 1 million Claude.ai conversations. The two time prompts are the note's, with one line added that rules out
  AI tools for the time alone.
- The second stand-in: also Claude's guess of weekly hours by task, from a later model, another prompt and a newer task list (O*NET 29.3).
- `code/compare.py` sets both against the values printed in Figures 4, 7 and 9.

## 4. How it was checked
The agent that wrote the code ran the checks on 23 December 2026. A second run repeated them in a separate copy, with the same outputs, corrected one
comparison (below) and added three checks. Both are the same model, made by Anthropic. The pairs of numbers are in `out/checks.txt`.

- **Main result: failed.** Rule: rounds to 1.8, or within 4 percent of 1.80.

| Percent a year | Printed | Here | |
|---|---|---|---|
| Default: tasks with at least 0.015 percent of conversations | 1.8 | 2.15 | misses, 19 percent too high |
| Tasks with at least 0.02 percent | 1.8 | 1.82 | circular, not a match |
| Every task in the file | "roughly 5" (later report) | 5.07 | agrees |

  The default decides. The second row is not a match and does not count as one. The authors of the later report chose 0.02 percent because it gives
  1.8 on this same file (its note 6, p. 52). Getting 1.8 back with it shows only that this code does nearly what theirs does.
- **The authors' last step on their own printed values: passed.** Jobs, wage bill and yearly part of all ten occupations of Figure 7 come out as
  printed. These ten hold 45 percent of the total. The others are not printed, so the 1.8 cannot be computed from the note alone.
- **Time shares: close.** Twelve printed shares differ by 2.0 points on average.
- **Time savings: too high.** The median over tasks is 89 percent here and 81 in the note. Of 17 printed savings, 15 are higher here.
- **Occupations: in part.** The gain by occupation is 0.73 to 1.78 times the printed one. Of five printed parts
  of the total (p. 17), two agree: general managers 6.4 percent (about 6 printed) and customer service 4.2 (4). Software developers have
  20.5 (19), market research 3.1 (5) and secondary teachers 3.5 (3). The first version divided ten-year sums and showed 19.0 for software developers.
  The note divides yearly rates. That is corrected and has a test. The main result does not use it.
- **Hourly wages: passed.** All 22 major groups equal the table on p. 11, in whole dollars.
- **Code: passed.** Eight tests on made-up tables, a second implementation with the same totals, and at the second check a third one for the tasks
  linked by exact text.

The likely reason for the miss is the first stand-in. A saving of 89 percent instead of 81 makes the gain of a task about a third larger. This is an
indication, not a proof.

## 5. What it does not do
- It does not show an error in the note. Both private inputs are replaced.
- It does not start from conversations, and it runs no model.
- It does not test whether Claude's time estimates are right, or whether 1.8 is a good forecast.

## 6. Choices the paper does not state
The full list is in `out/choices.tsv`. The total of a related chain (1.97, with 0.02 percent and division by ten) was known before these
choices were made. Each one therefore rests on values the authors print.

- Tasks observed: 0.015 percent of conversations, the threshold the later report gives for the note's own sample.
- Annual rate: compounded. The note does not state its rule, so this is inferred. The first row of Figure 7 prints a total of 0.196 and 1.80 percent a year.
  Compounding gives 1.80 for any total from 0.1955 to 0.1959. Division by ten would give 1.96. The later report does not state the rule either.
- Wage bill: the occupations with a published annual mean wage, which give the printed totals.
- Tasks are linked across O*NET editions by text, punctuation, task number and the publisher's crosswalk: 672 of 711 tasks. Exact text only gives 1.76.
- O*NET occupations that share one wage row split it equally. Giving it to the first one gives 2.21.
- Occupations without a task list (1.2 percent of the wage bill) get no gain. Leaving them out gives 2.17.
- The monthly file for October 2025, in place of the first stand-in, gives 1.36. It has means only.

## 7. How to get the data
The repository holds no data, apart from values printed in the note (`printed/`).

- Usage file, time shares, O*NET statements and crosswalk: public, fetched by `code/00_fetch.py` at a fixed revision with hashes checked.
- Occupational employment and wages, May 2024: public, from the Bureau of Labor Statistics (www.bls.gov/oes/tables.htm), in a browser. This run
  used a copy posted by a third party. It gives every value of Figure 7.
- The authors' time savings and time shares: not published. The data page gives econ-research@anthropic.com for questions.

## 8. How to run it
Python 3.11 with pandas and numpy. With the inputs in place it takes under a minute.
From the folder `improved/`:

    python3 code/00_fetch.py inputs
    python3 test/test_chain.py
    python3 code/run.py inputs out
    python3 code/compare.py inputs out
    python3 code/second.py inputs
    python3 code/third.py inputs
    python3 code/monthly.py inputs out

The last one needs the monthly file (`python3 code/00_fetch.py inputs monthly`, a download of 1.9 GB of which 31 MB are kept).

## 9. Files
- `code/`, `test/`: the scripts and the tests. `printed/`: values read from the note. `inputs/SOURCES.tsv`: addresses and hashes.
- `README.md`: what each script does and the input layout.
- `out/`: `results.csv` (all variants), `run.txt`, `occupations.csv`, `compare.txt`, `tasks_compared.csv`, `monthly.txt`, `second.txt`, `third.txt`,
  `checks.txt`, `choices.tsv`.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
