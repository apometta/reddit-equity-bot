"""Process Reddit inbox items and write rotating application logs."""

import logging
import json
from time import perf_counter
from logging.handlers import RotatingFileHandler
from pathlib import Path

from errors import RangeInputError
from parser import make_reply

LOGGER = logging.getLogger(__name__)

# Size-based logging; the active file and backups remain beside bot.py.
LOG_FILE_NAME = "bot.log"
LOG_FILE_MAX_BYTES = 5 * 1024 * 1024  # 5 MiB per file
LOG_FILE_BACKUP_COUNT = 5
# Save the full original query as a one-line JSON string for bug reproduction.
# NOTE: This can include personal information in Reddit messages. Disable if needed.
LOG_REQUEST_BODIES = True


def process_item(item) -> None:
    item_id = getattr(item, "id", "unknown")
    stage = "generating reply"
    started = perf_counter()
    try:
        # One log entry per request allows a bug report to include the exact
        # comment text, including original whitespace and brace mistakes.
        if LOG_REQUEST_BODIES and "{" in item.body:
            LOGGER.info("Request item %s body_json=%s", item_id, json.dumps(item.body, ensure_ascii=True))
        input_error = None
        try:
            reply = make_reply(item.body)
        except RangeInputError as exc:
            reply = str(exc)
            input_error = exc.code.name

        if reply is not None:
            stage = "posting reply"
            item.reply(reply)
            if input_error is None:
                LOGGER.info("Replied to inbox item %s (equity result; %.3fs)", item_id, perf_counter() - started)
            else:
                LOGGER.info("Replied to inbox item %s (input error: %s; %.3fs)", item_id, input_error, perf_counter() - started)

        stage = "marking item read"
        item.mark_read()
    except Exception:
        LOGGER.exception("Failed to process inbox item %s during %s (%.3fs)", item_id, stage, perf_counter() - started)
        raise


def configure_logging() -> None:
    """Log to the console and to a size-based rotating file."""
    log_path = Path(__file__).resolve().with_name(LOG_FILE_NAME)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        handlers=[
            logging.StreamHandler(),
            RotatingFileHandler(
                log_path,
                maxBytes=LOG_FILE_MAX_BYTES,
                backupCount=LOG_FILE_BACKUP_COUNT,
                encoding="utf-8",
            ),
        ],
        force=True,
    )


# New inbox items only; previously received messages are skipped at startup.
def main() -> None:
    configure_logging()
    try:
        import praw
        reddit = praw.Reddit("equity_bot")
        LOGGER.info("Connected to Reddit as u/%s", reddit.user.me())
        for item in reddit.inbox.stream(skip_existing=True):
            try:
                process_item(item)
            except Exception:
                # process_item already logged the failure with its traceback.
                continue
    except Exception:
        LOGGER.exception("Reddit login or inbox stream failed")
        raise


if __name__ == "__main__":
    main()
