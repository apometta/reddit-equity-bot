# Reddit Texas Hold'em Equity Bot

A Reddit bot that compares the equity of two to six Texas Hold'em hand ranges. It replies with a Markdown table of estimated equities or a message describing invalid input.

## Using the bot

Mention **u/equity_bot** in a Reddit comment, reply to the bot, or send it a message. Include two to six ranges in braces. Use PokerStove-style notation (`+` is supported; dash ranges are not).

```text
{ATs+,KTs+,QJs,66+,AJo+,KQo,A5s} {AdJc}
```

```text
If {JJ+,AQs+} faces {66+,A9s+,KTs+,QJs,AQo+} and {ATC},
with {b: Jd6h6c} and exposed cards {d: 9hTc}, what's the equity?
```

**Quick reference:** `{AhKh}` means two specific cards; `{AKs}` means suited AK; `{TT+}` means tens or better; `{random}` and `{ATC}` allow any two cards. Use `{b: ...}` for board cards and `{d: ...}` for dead cards. A standalone percentage such as `{20%}` uses a predefined preflop ranking based on two opponents; it is not a situation-specific optimal range.

The bot does not calculate requests received while it is offline because the inbox stream skips existing items at startup.

## Development

The application has three main modules: `bot.py` handles Reddit and rotating logs, `parser.py` interprets requests and formats replies, and `poker.py` calls the [OMPEval](https://github.com/zekyll/OMPEval) Python wrapper. `percentage_strings.py` contains the fixed percentage ranking, and `errors.py` contains user-facing errors.

### Local setup (Windows PowerShell)

Use **64-bit Python 3.12** and a compatible C++ build environment for the OMPEval wrapper. Keep the wrapper's source directory next to this repository:

```text
coding/
├── reddit-equity-bot/
└── OMPEval_py_wrapper/
```

In `reddit-equity-bot/`:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install ..\OMPEval_py_wrapper
```

Build the native wrapper from a **64-bit developer command prompt** if your compiler defaults to 32-bit. Verify the import with:

```powershell
.\.venv\Scripts\python.exe -c "import ompeval; print('OMPEval available')"
```

`requirements.txt` lists the normal Python dependencies. OMPEval is installed separately from its source checkout; it is **not** `pyrust-poker`.

### Local testing

Install the test dependency:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

Run quick parsing, formatting, and bot-unit tests (no Reddit login or native equity calculation):

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Run real OMPEval integration tests using the same request cases:

```powershell
.\.venv\Scripts\python.exe -m pytest -q -m equity
```

Use `-k "AA"` to select matching tests. All tests run locally without connecting to Reddit. Full equity tests can take several minutes depending on the requested ranges and the configured time limit. GitHub Actions runs the fast tests on pushes and pull requests; real OMPEval tests remain a separate local check.

See [docs/TESTING.md](docs/TESTING.md) for adding cases and reproducing bugs.

### Running the Reddit bot

Copy `praw.ini.example` to `praw.ini` and configure the `[equity_bot]` account with your own credentials. Never commit `praw.ini` or publish those credentials.

```powershell
.\.venv\Scripts\python.exe bot.py
```

This command **does** connect to Reddit and process new inbox items. Stop it with Ctrl+C. The parser and test commands above do not start the bot.

The bot writes rotating logs beside `bot.py`. Set `LOG_REQUEST_BODIES` in `bot.py` to capture the original text for reproducing reported bugs. **Request-body logging may record private messages and personal information**; treat these logs as sensitive and redact them before sharing. Log files and backups should be excluded from Git.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). A minimal reproducible input and an accompanying test case are especially helpful for parser bugs.

## License

The project is licensed under [Apache License 2.0](LICENSE). OMPEval, its wrapper, and PRAW have their own license terms.
