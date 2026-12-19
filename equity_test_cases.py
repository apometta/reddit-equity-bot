"""Inputs for run_equity_tests.py.

AI-generated initial draft — pending human review.

Every VALID_CASE runs through the real parser.make_reply() -> poker.get_equity()
-> OMPEval path. Expected values are reserved for deterministic, fully known
showdowns; other cases are checked using general equity invariants.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class EquityCase:
    name: str
    text: str
    exact_equities: tuple[float, ...] | None = None  # Percent, e.g. (100.0, 0.0)
    clear_winner: int | None = None  # Zero-based player index; no near-ties here.
    normalized_ranges: tuple[str, ...] | None = None


@dataclass(frozen=True)
class ErrorCase:
    name: str
    text: str
    expected_code: str


# Standard hand classes and combinations
VALID_CASES = [
    EquityCase("AA versus KK", "{AA} {KK}", clear_winner=0),
    EquityCase("22 versus 33", "{22} {33}", clear_winner=1),
    EquityCase("AK suited against QQ+", "{AKs} {QQ+}"),
    EquityCase("AK offsuit against JJ", "{AKo} {JJ}"),
    EquityCase("AK both suits against TT+", "{AK} {TT+}"),
    EquityCase("All pocket pairs against ace suited range", "{22+} {A2s+}"),
    EquityCase("Exact aces against exact kings", "{AsAh} {KcKd}", clear_winner=0),
    EquityCase("Exact mixed suits", "{AsKd} {QcQh}"),
    EquityCase("Several starting hands", "{AA,KK} {QQ,JJ}"),
    EquityCase("Complex stove ranges", "{99+,ATs+,KQs+} {66+,A2s+,K6s+,Q9s+,J9s+}"),
    EquityCase("Identical suited class", "{AKs} {AKs}"),
    EquityCase("King queen offsuit vs ace two suited", "{KQo} {A2s}"),
    EquityCase("A5 suited versus kings", "{A5s} {KK}"),
    EquityCase("A5 offsuit versus kings", "{A5o} {KK}"),
    EquityCase("Low suited king plus", "{K2s+} {QQ}"),
    EquityCase("Queen nine offsuit plus", "{Q9o+} {AKs}"),
    EquityCase("Ten nine suited", "{T9s} {AA}"),
    EquityCase("Jack nine offsuit plus", "{J9o+} {KK}"),
    EquityCase("Range versus another broad range", "{A9s+,AJo+,99+} {66+,KTs+,QJo}"),
    EquityCase("AK versus AQ", "{AK} {AQ}"),
    EquityCase("Suited versus offsuit AK", "{AKs} {AKo}"),
    EquityCase("Pocket pair offsuit alias", "{AAo} {KK}"),
    EquityCase("Pocket pair offsuit plus", "{QQo+} {99}"),
    EquityCase("Mixed offsuit pair and suited range", "{AAo+,KQs} {KK}"),
    EquityCase("Multiple gap suited hands", "{J8s,T8s,98s} {AJo,KQo}"),
    EquityCase("All suits variant", "{KQ} {A2o+}"),
    EquityCase("Broadway connected cards", "{KJs+,QJs,JTs} {88+}"),
    EquityCase("Small pocket pairs", "{22,33,44,55} {A5s+,K9s+}"),

    # Player counts and simultaneous multiway equity
    EquityCase("Three pairs", "{AA} {KK} {QQ}"),
    EquityCase("Four pairs", "{AA} {KK} {QQ} {JJ}"),
    EquityCase("Five pairs", "{AA} {KK} {QQ} {JJ} {TT}"),
    EquityCase("Six pairs", "{AA} {KK} {QQ} {JJ} {TT} {99}"),
    EquityCase("Three broadway ranges", "{AKs} {AQs} {AJs}"),
    EquityCase("Four different ranges", "{99+,ATs+} {77+,AJs+} {66+,KQs+} {AJo+}"),
    EquityCase("Three fixed two-card hands", "{AsAh} {KcKd} {QcQh}"),
    EquityCase("Six fixed two-card hands", "{AsAh} {KcKd} {QcQh} {JsJh} {TcTd} {9s9h}"),
    EquityCase("Six ranges with a flop", "{AA} {KK} {QQ} {JJ} {TT} {99} {b:2h3d4s}"),
    EquityCase("Three players with four hearts on board", "{AhKh} {QcQd} {JsJc} {b:2h3h4h5h}"),
    EquityCase("Six ranges with dead cards", "{AA} {KK} {QQ} {JJ} {TT} {99} {d:2h3d4c}"),
    EquityCase("Three players with broad random", "{random} {ATC} {AA}"),
    EquityCase("Six all-random players", "{ATC} {ATC} {ATC} {ATC} {ATC} {ATC}"),
    EquityCase("Three high pocket pairs versus Broadway", "{JJ+} {AKs+,AQo+} {77+}"),
    EquityCase("Four-way with random", "{99+} {ATC} {AJs+} {QJo+}"),
    EquityCase("Five-way with percent and random", "{AA} {KK} {15%} {random} {AJs+}"),
    EquityCase("Six fixed non-overlapping ranges", "{AhAd} {KsKd} {QcQh} {JcJd} {TsTd} {9c9d}"),

    # Complete, partial and split board/dead card inputs
    EquityCase("One board card", "{AsAh} {KcKd} {b:2h}"),
    EquityCase("Two board cards", "{AsKd} {QcQh} {b:2c3d}"),
    EquityCase("Three-card flop", "{AsAh} {KcKd} {b:2h3d4c}"),
    EquityCase("Four-card turn", "{AsAh} {KcKd} {b:2h3d4c5s}"),
    EquityCase("Five-card river: wheel straight", "{AsAh} {KcKd} {b:2c3d4h5s9c}", exact_equities=(100.0, 0.0)),
    EquityCase("Five-card river: aces with quads", "{AsAh} {KcKd} {b:2c2d2h2s9c}", exact_equities=(100.0, 0.0)),
    EquityCase("Five-card river: four aces", "{AsAh} {KcKd} {b:AcAd2h3s4c}", exact_equities=(100.0, 0.0)),
    EquityCase("River straight flush beats aces", "{7s8s} {AhAd} {b:9sTsJs2c3d}", exact_equities=(100.0, 0.0)),
    EquityCase("Royal flush on board: tie", "{2c2d} {3c3d} {b:AsKsQsJsTs}", exact_equities=(50.0, 50.0)),
    EquityCase("Six-high straight on board: tie", "{AsAh} {KcKd} {b:2c3d4h5s6c}", exact_equities=(50.0, 50.0)),
    EquityCase("All-heart board: nut flush", "{AhKh} {QcQd} {b:2h3h4h5h9h}", exact_equities=(100.0, 0.0)),
    EquityCase("Three-way royal board tie", "{2c2d} {3c3d} {4c4d} {b:AsKsQsJsTs}", exact_equities=(33.333333, 33.333333, 33.333333)),
    EquityCase("Flop plus one dead card", "{AhKh} {QcQd} {b:2h3h4s} {d:5c}"),
    EquityCase("Flop plus two dead cards", "{AhKh} {QcQd} {b:2h3h4s} {d:5c6s}"),
    EquityCase("One dead card, no board", "{AsAh} {KcKd} {d:2c}"),
    EquityCase("Several dead cards", "{AsAh} {KcKd} {d:2c3d4h5s6c}"),
    EquityCase("Dead cards after flop", "{AsAh} {KcKd} {b:2c3d4h} {d:5s6c7d8h9sTs}"),
    EquityCase("Two board segments", "{AsAh} {KcKd} {b:2c3d4h} {b:5s9c}", exact_equities=(100.0, 0.0)),
    EquityCase("Two dead segments", "{AsAh} {KcKd} {d:2c} {d:3d}"),
    EquityCase("Two dead segments after flop", "{AsAh} {KcKd} {b:2c3d4h} {d:5s} {d:6c}"),
    EquityCase("Board with spaces", "{AA} {KK} {b:2h 3d 4c}"),
    EquityCase("Board without spaces", "{AA} {KK} {b:2h3d4c}"),
    EquityCase("Board and dead labels capitalized", "{AA} {KK} {B:2h 3d 4c} {D:5s}"),
    EquityCase("Exact cards with late-turn board", "{AhKh} {QcQd} {b:2h3h4s5d}"),
    EquityCase("Board before ranges", "{b:2c3d4h} {AsAh} {KcKd}"),
    EquityCase("Dead cards before ranges", "{d:2c3d} {AsAh} {KcKd}"),
    EquityCase("Board and dead interleaved", "{AA} {b:2h3d4s} {KK} {d:5c}"),
    EquityCase("Five-card board before ranges", "{b:2c3d4h5s9c} {AsAh} {KcKd}", exact_equities=(100.0, 0.0)),
    EquityCase("Dead cards between players", "{AA} {d:2h3d} {KK}"),
    EquityCase("Small suited connectors on flop", "{8h9h} {TcTd} {b:6h7hKh}"),

    # Percentages: always the stored two-opponent ranking regardless of players
    EquityCase("Small percentage", "{0.5%} {KK}"),
    EquityCase("One-percent range", "{1%} {QQ}"),
    EquityCase("Three-percent range", "{3%} {TT}"),
    EquityCase("Decimal percentage", "{10.5%} {AA}"),
    EquityCase("Leading-decimal percentage", "{.5%} {KK}"),
    EquityCase("Ten-percent range", "{10%} {AA}"),
    EquityCase("Twenty-five percent", "{25%} {JJ+}"),
    EquityCase("Half the deck", "{50%} {AKs,JJ+}"),
    EquityCase("Seventy-five percent", "{75%} {QQ}"),
    EquityCase("High percentage", "{99.5%} {AA}"),
    EquityCase("One hundred percent", "{100%} {AA}"),
    EquityCase("Percent versus percent", "{50%} {25%}"),
    EquityCase("Percent versus random", "{3.1%} {random}"),
    EquityCase("Percentages with three players", "{10%} {20%} {30%}"),
    EquityCase("Percentages with six players", "{5%} {10%} {20%} {30%} {50%} {75%}"),
    EquityCase("Percent and exact hands", "{AhKh} {25%} {QcQd}"),
    EquityCase("Mixed three-way with percent", "{AA} {50%} {random}"),
    EquityCase("100 percent versus ATC", "{100%} {ATC}"),
    EquityCase("Percentage with flop", "{50%} {AA} {b:2c3d4h}"),
    EquityCase("Percentage, random and flop", "{atc} {25%} {b:2c3d4h}"),
    EquityCase("Percentage on turn", "{AKs,KK+} {50%} {b:2h3d4c5s}"),
    EquityCase("Percentage with dead cards", "{75%} {QQ} {d:2c3d4h}"),

    # Aliases and case preservation
    EquityCase("ATC versus aces", "{ATC} {AA}"),
    EquityCase("random versus aces", "{random} {AA}"),
    EquityCase("Mixed case random", "{RaNdOm} {AK}"),
    EquityCase("Lowercase atc", "{atc} {kk}"),
    EquityCase("ATC versus ATC", "{ATC} {atc}"),
    EquityCase("Preserve lowercase pair case", "{aa} {kk}", normalized_ranges=("aa", "kk"), clear_winner=0),
    EquityCase("Preserve mixed case", "{aKs} {Qq}", normalized_ranges=("aKs", "Qq")),
    EquityCase("Preserve full exact-hand case", "{asah} {kckd}", normalized_ranges=("asah", "kckd")),

    # Formatting and typo recovery
    EquityCase("Embedded in prose", "Who wins? {AA} versus {KK}"),
    EquityCase("Adjacent braces", "{AA}{KK}"),
    EquityCase("Extra commas", "{,AA,,KK,} {QQ}", normalized_ranges=("AA,KK", "QQ")),
    EquityCase("Trailing comma", "{AA,KK,} {QQ}", normalized_ranges=("AA,KK", "QQ")),
    EquityCase("Excess leading commas", "{,,AA} {KK}"),
    EquityCase("Whitespace around comma", "{AKs, AQs, AJs} {TT+, JJ+}", normalized_ranges=("AKs,AQs,AJs", "TT+,JJ+")),
    EquityCase("Newline between player ranges", "{AA}\n{KK}"),
    EquityCase("Extra closing brace", "{AA}} {KK}"),
    EquityCase("Unclosed final brace", "{AA} {KK"),
    EquityCase("Unclosed first brace", "{AA {KK}"),
    EquityCase("Double opening brace", "{{AA}} {KK}"),
    EquityCase("Missing board closing brace", "{AA} {KK} {b:2h3d4c"),
    EquityCase("Repeated harmless brace", "{{AA} {KK}"),
    EquityCase("Narrative Reddit message", "Let's see the equity. If {JJ+,AQs+} faces {66+,A9s+,KTs+,QJs,AQo+} and a limper has {ATC}, with flop {b:Jd6h6c}, who wins?"),
    EquityCase("Lowercase board and exact hands", "{asah} {kckd} {b:2H 3d 4C}"),
    EquityCase("Longer multiway prose", "On this board {b:2c 3d 4h}, compare {AKs,JJ+}, {75%}, and {random}; dead cards {d:5s6c}."),
]

# These are deliberately invalid inputs, separate from the valid equity cases.
# Most fail in parser.py before reaching OMPEval; conflict checks delegate to it.
ERROR_CASES = [
    ErrorCase("One player", "{AA}", "TOO_FEW_PLAYERS"),
    ErrorCase("Seven players", "{AA} {KK} {QQ} {JJ} {TT} {99} {88}", "TOO_MANY_PLAYERS"),
    ErrorCase("Unknown rank", "{ZZ} {KK}", "INVALID_RANGE"),
    ErrorCase("Missing second rank", "{A} {KK}", "INVALID_RANGE"),
    ErrorCase("Invalid suit qualifier", "{AKx} {QQ}", "INVALID_RANGE"),
    ErrorCase("Unsupported dash notation", "{99-JJ} {AA}", "INVALID_RANGE"),
    ErrorCase("Mixed percentage within range", "{AKs,50%} {AA}", "INVALID_RANGE"),
    ErrorCase("Mixed percentage first", "{75%,JJ+} {KK}", "INVALID_RANGE"),
    ErrorCase("Zero percent", "{0%} {AA}", "INVALID_RANGE"),
    ErrorCase("More than 100 percent", "{101%} {AA}", "INVALID_RANGE"),
    ErrorCase("Less than one combination", "{0.01%} {AA}", "INVALID_RANGE"),
    ErrorCase("Only commas", "{,,,} {AA}", "INVALID_RANGE"),
    ErrorCase("Suited pocket pair", "{AAs} {KK}", "INVALID_RANGE"),
    ErrorCase("Forced board and player conflict", "{AhKh} {QcQd} {b:Ah2s3c}", "CARD_CONFLICT"),
    ErrorCase("Forced dead-card conflict", "{AhKh} {QcQd} {d:Kh}", "CARD_CONFLICT"),
    ErrorCase("Forced overlap between players", "{AhKh} {AhQh}", "CARD_CONFLICT"),
    ErrorCase("Too many curly sections", "{b:2h}" * 33 + "{AA}{KK}", "MALFORMED_REQUEST"),
]

# No request should be interpreted in these messages; OMPEval is not called.
IGNORED_CASES = [
    ("No braces", "Just wondering whether aces are good."),
    ("Unrelated Reddit message", "Thanks for the reply!"),
]
