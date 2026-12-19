# Reddit Texas Hold'em Equity Bot

A bot to run equity analysis for Texas Hold'em hand positions on Reddit, and reply to comments with the relevant results.

This bot examines Reddit comments for any username mention, comment reply, or direct message.  Should it see one conforming to a request for equity analysis, this bot will perform said equity analysis and reply with the results formatted in a table.  If the equity analysis has an error, either in the form of a misstated request or a logical impossibility, it reports said error in a reply instead.

## Instructions for End Users (Reddit commenters)

Invoke the bot in any post/comment with a username mention to u/equity_bot.  You can also reply to a comment from the bot, or direct message it.  In the post, make sure you have at least 2 and at most 6 poker ranges surrounded in {braces}.  You can also add board or dead cards manually by prefixing the range with `b:` for board cards or `d:` for dead cards.  Range strings are in Pokerstove format, meaning it supports plus (+) notation but **not** dash (-) notation.

A lone percentage can also be input.  Range strings are approximate; they are taken from an example against two preflop opponents with deep stacks.  If you want different percentages or do not think the percentage aligns correctly with your scenario, input a manual range string instead.

## Example requests

```text
{ATs+,KTs+,QJs,66+,AJo+,KQo,A5s} {AdJc}
```

```text
Let's see the raw equity.  If {JJ+,AQs+} goes up against the range {66+,A9s+,KTs+,QJs,AQo+} and some bozo limps into the hand with {ATC}.  Then the board comes {b: Jd6h6c}, what's my equity?  Also a guy tabled {d: 9hTc} on accident before the action.
```

## Range syntax

Ranges are done in Pokerstove format.  This means + notation is supported, but - notation from Equilabs is **not** supported.  This means you can input exact card combos or linear ranges of combos for offsuit, suited, and pair combinations.  Numbers except for 10 are input as their digit, ten is input as T, and face cards are input as their first letter.  For some examples:

`text {A9s+,AJo+,KQo,88+,KTs+,QTs+,Js9s` - this will encompass a range of any suited ace with a 9 or above, any suited king with a ten or above, Any offsuit pairing of king and queen, any suited pairing with a queen and ten or above, any pocket pair of rank 8 or above, and the specific combination of Jack of spades and 9 of spades.  Note that `text s` can correspond to "suited" or "spades" depending on the context in the string.

`text {20%}` - this corresponds to a range string that is equivalent to `text {'55+,A4s+,K8s+,Q9s+,JTs,A8o+,KTo+,QTo+'}`.

`text {random} {atc}` - both of these ranges correspond to 100%, or any two cards.

## Features

- Compare 2–6 Texas Hold'em ranges, including exact hands and standard `+` notation.
- Optional board (`b:`) and dead (`d:`) cards, including partial boards.
- Reddit-friendly formatting for ease of results.
- 5 second cap on equity calculations for speed

## Running the bot

Once the appropriate `praw.ini` has been configured (do **NOT** push or publicly post a `praw.ini` with private credentials) and the relevant libraries and utilities have been installed, simply run `python bot.py` to start the bot.  Make sure the virtual environment is set up to run Python 3.12.  The bot processes incoming inbox items, which include private messages, comment/post replies, and username mentions.  Cancel the process within the terminal to stop the program; the bot does not respond to comments given while the bot was offline.

```bash
./.venv/Scripts/activate
py bot.py
```

If using windows, use `activate.ps1` instead of `activate`.

## Project structure

```text
coding/
├── reddit-equity-bot/
│   ├── .venv/
│   ├── bot.py
│   ├── poker.py
│   ├── errors.py
│   └── percentage_strings.py
└── OMPEval_py_wrapper/
```

- `bot.py` — handles inbox stream, unread item marking, and replying.
- `parser.py` - parsing comment body, forming and formatting reply
- `poker.py` — OMPEval calculation.
- `errors.py` — error codes and user-facing messages.
- `percentage_strings.py` — precomputed ranked range strings.
- `test.py` - version for performing local testing (see **TESTING.md**)
- `test_cases.py` - collection of test cases used in `test.py`
- `OMPEVAL_py_wrapper/` - the OMPEval python wrapper used for poker equity analysis, and all its subcontents

## Testing

See **TESTING.md**.

## Contributing

See **CONTRIBUTING.md**.

## License

The repository currently includes an [Apache License 2.0](LICENSE) file. The OMPEval project, its wrapper, and PRAW have their own licenses; review their terms and attribution requirements independently.