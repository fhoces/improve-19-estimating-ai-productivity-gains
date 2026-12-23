# Improvement of "Estimating AI productivity gains from Claude conversations" (Tamkin and McCrory)

Anthropic, November 2025.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the note
by the census project, that turns time savings by task into the implied yearly gain in US labor productivity (1.8 percent a year in the note).
The authors published neither their time savings by task nor their time shares, so later files of the same publisher stand in for both. The chain
runs and misses: 2.15 percent a year. The code was written and checked by models made by Anthropic, the study's publisher. Everything is in
`improved/`. It holds none of the authors' materials and no input data, apart from numbers printed in the note, for the comparison.

## Where to get the original materials

- **The note**: https://www.anthropic.com/research/estimating-productivity-gains, with a PDF edition whose pages the report cites. The authors
  published no code and no data for it. Section 2 of the report lists the places searched.
- **Stand-in for the time savings** (January 2026 release of the same publisher, CC BY): the dataset
  https://huggingface.co/datasets/Anthropic/EconomicIndex, folder `release_2026_01_15`.
- **Stand-in for the time shares** (another study of the same publisher, September 2026, CC BY): `robot_exposure/robot_exposure_tasks.csv` in the
  same dataset.
- **O*NET 20.1 task statements and the crosswalk to 27.2**: files of the same dataset (addresses in `improved/inputs/SOURCES.tsv`).
- **Wages and employment**: Bureau of Labor Statistics, Occupational Employment and Wage Statistics, May 2024, national,
  https://www.bls.gov/oes/tables.htm. Download in a browser, because the site refuses scripts.
- **The 100,000 conversations, the time estimates by task and the time shares of the note**: not public.

## Running

Python 3.11 with pandas and numpy. About 200 MB of inputs. From `improved/`:

    python3 code/00_fetch.py inputs        # four public files, sha256 checked; the wage file is added by hand
    python3 test/test_chain.py             # made-up tables with known answers
    python3 code/run.py inputs out         # the main number and its variants
    python3 code/compare.py inputs out     # against the values the note prints

The full list of commands is in `improved/README.md`.
