# Implied labor productivity gain in "Estimating AI productivity gains from Claude conversations"

Code written for a census of analyses of AI and the US economy. It rebuilds the main result of the note by Alex Tamkin
and Peter McCrory (Anthropic, November 2025): current AI models could raise US labor productivity growth by 1.8 percent a
year over ten years. It is not the authors' code. The two private inputs, time savings by task and time shares, are
replaced by later files of the same publisher. The result does not match: 2.15 against 1.8. See
[the report](../IMPROVEMENT-REPORT.md).

## Scripts
- `code/00_fetch.py` downloads the public files at one fixed revision and checks their sha256. With `monthly` it also
  reads the 1.9 GB monthly file and keeps three months of world totals.
- `code/chain.py` holds the steps: task gain, tasks observed, occupation gain, wage weights, sum, annual rate.
  `code/link.py` links task names across O*NET editions.
- `code/run.py` runs the default and the variants. `code/compare.py` compares with every value the note prints that the
  inputs can give. Its part A uses the authors' printed values only. `code/monthly.py` runs the monthly file.
- `code/second.py` computes the total again and shares no code with the rest.
- `code/third.py` computes a part of the total a third way (added at the second check).
- `test/test_chain.py` runs the functions on made-up tables with known answers. It writes passed or failed only.

## Data (not in this repository, except `printed/`)
`printed/` holds the values read from the note: Figures 4, 7 and 9, the wages on p. 11 and the parts on p. 17.

    inputs/aei/, inputs/timeshare/, inputs/onet/      fetched by 00_fetch.py
    inputs/oews/national_M2024_dl.csv or .xlsx        by hand: BLS, OEWS tables, May 2024, National
    inputs/monthly/                                   optional, 00_fetch.py inputs monthly

The Bureau of Labor Statistics refuses scripts, so its file is downloaded in a browser (www.bls.gov/oes/tables.htm).

## Run
Python 3.11, pandas, numpy (openpyxl too, for the .xlsx). About 200 MB of data, under a minute.

    python3 code/00_fetch.py inputs
    python3 test/test_chain.py
    python3 code/run.py inputs out
    python3 code/compare.py inputs out
    python3 code/second.py inputs        # needs the .csv form of the OEWS file
    python3 code/third.py inputs         # the same
    python3 code/monthly.py inputs out   # optional

Every choice the note leaves open is in `out/choices.tsv`. Every comparison is in `out/checks.txt`.
