import json
import logging

log = logging.getLogger("library")


def setup_logging(level: str) -> None:
    logging.basicConfig(format="%(message)s")
    log.setLevel(level)


def event(name: str, **fields) -> None:
    log.info(json.dumps({"event": name, **fields}, ensure_ascii=False, default=str))
