# Local equity integration tests

**AI-generated initial draft — pending human review.**

This package contains a final-draft offline test suite written for the current
`main` branch of the Reddit equity bot (reviewed November 20, 2026).

## Files and placement

Copy these two Python files into the root of the bot repository, beside
`parser.py`, `poker.py`, `errors.py`, and `percentage_strings.py`:

- **`run_equity_tests.py`** — the only test entry point. Calls `parser.make_reply()`
  with real OMPEval. No command-line options are needed.
- **`equity_test_cases.py`** — inputs and expected conditions. Edit this to add
  cases; the runner will automatically pick them up.

No application file needs replacing. You do not need `bot.py`, `praw.ini`, or an
active Reddit account to run these tests.

## Run

From PowerShell in `reddit-equity-bot`:

```powershell
.\.venv\Scripts\python.exe run_equity_tests.py
```

Or, after activating your virtual environment:

```powershell
python run_equity_tests.py
```

The runner prints every case, its *actual calculated* equity percentages,
PASS/FAIL status and the final summary. It returns a nonzero process exit code
if a test fails. **No percentages are generated or faked in the shipped runner.**

## Coverage

- **121 valid requests:** two to six players, exact cards, class ranges,
  `+` notation, redundant commas, `AAo`, lowercase preservation,
  `random`/`ATC`, percentage range expansions (including mixed player
  representations), 1–5 board cards, dead cards, split board/dead sections,
  missing/extra braces and free-form prose.
- **17 expected error cases:** malformed syntax, unacceptable percentage mixes,
  player limits, missing card combinations and several forced conflicts.
- **2 ignored messages:** no bracketed ranges.

All 121 valid cases go through `parser.make_reply()` -> `poker.get_equity()` ->
compiled OMPEval. The forced-conflict cases also use the real evaluator.

The runner verifies the resulting Markdown table, number of rows, range labels,
0–100% equities, an equity total near 100%, and any explicit known winner or
mathematically determined result for full-board cases. The numeric thresholds
allow the table's two-decimal output rounding; cases without known exact
outcomes are deliberately not compared to invented expected probabilities.

## Notes

- OMPEval is allowed up to five seconds per calculation by the current
  `poker.py` settings, so the complete run can take several minutes.
- Results from Monte Carlo sampling can differ slightly between runs.
  The suite asserts *exact* numerical equity only for known forced outcomes.
- If a test fails, the script prints its name, original input and traceback,
  then continues to the remaining cases.
- The script imports `parser` and local dependencies **only**. It never
  imports or launches `bot.py`, PRAW, or Reddit login.
- These integration tests complement unit tests for parsing and logging;
  they do not test Reddit API behavior.

## Verification status

The Python runner and data were compiled and checked against the shared parser
logic using a test double in the creation environment. The complete real
OMPEval integration test suite **has not yet been executed here**, because the
native extension is not installed in that environment. Run it in your project's
`.venv` to establish actual passing results before committing it as verified.
