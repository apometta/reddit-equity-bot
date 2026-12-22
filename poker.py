"""OMPEval adapter for the Reddit equity bot."""

from math import isfinite
import re

TIME_LIMIT_SECONDS = 5.0
STANDARD_ERROR_TARGET = 0.0025

# Shape detection for a performance optimization, NOT card validation.
# A player has at most six combos (one exact hand or one pocket-pair class).
_SMALL_HAND = re.compile(r"(?:[2-9TJQKA][shdc][2-9TJQKA][shdc]|([2-9TJQKA])\1o?)\Z", re.I)


# OMPEval determines which assignments of physical cards are legal.
def get_equity(ranges: list[str] | tuple[str, ...], board: str = "", dead: str = "") -> tuple[list[float], bool, float]:
    import ompeval as omp
    calculator = omp.EquityCalculator()
    calculator.set_hand_limit(0)  # No hand limit.
    calculator.set_time_limit(TIME_LIMIT_SECONDS)

    # On a full board, small exact/pocket-pair classes have few possible deals.
    # Enumerating those is usually faster than Monte Carlo waiting for its
    # stopping condition. Leave bigger ranges on the existing Monte Carlo path.
    exact_showdown = len(board) == 10 and all(_SMALL_HAND.fullmatch(hand) for hand in ranges)
    calculator.start(
        hand_ranges=[omp.CardRange(value) for value in ranges],
        board_cards=omp.CardRange.getCardMask(board),
        dead_cards=omp.CardRange.getCardMask(dead),
        enumerate_all=exact_showdown,
        stdev_target=STANDARD_ERROR_TARGET,
    )
    calculator.wait()
    result = calculator.get_results()
    equities = [float(x) for x in result.equity[:len(ranges)]]
    if any(not isfinite(value) or value < 0 or value > 1 for value in equities):
        raise RuntimeError("OMPEval returned an invalid equity value")

    return equities, result.finished, float(result.stdev)
