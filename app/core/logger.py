import datetime as dt
import json
import logging
import sys
from contextlib import suppress
from typing import Self

logger = logging.getLogger()


class JsonFormatter(logging.Formatter):
    def format(self: Self, record: logging.LogRecord) -> str:
        fmt_record = {
            "name": record.name,
            "level": record.levelname,
            "datetime": dt.datetime.fromtimestamp(record.created).strftime("%Y-%m-%d %H:%M:%S.%f"),  # noqa: DTZ006
            "message": record.getMessage(),
            "source": f"{record.module}:{record.funcName}:{record.lineno}",
        }
        if record.exc_info:
            fmt_record["exc"] = self.formatException(record.exc_info)

        return json.dumps(fmt_record, ensure_ascii=False)


def init_loggers(title: str, level: str, local: bool = False) -> logging.Logger:
    """Перенастроить вывод логгеров в консоль в формат JSON."""
    global logger  # noqa: PLW0602

    logger.name = title

    console_handler = logging.StreamHandler(stream=sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(
        (logging.Formatter("%(asctime)s [%(levelname)s] %(message)s") if local else JsonFormatter()),
    )

    logger.addHandler(console_handler)
    logger.setLevel(level)
    repeat_loggers = set()
    for log in logging.root.manager.loggerDict.values():
        if not isinstance(log, logging.Logger):
            continue

        for handler in log.handlers.copy():
            if log.name in repeat_loggers:
                break  # pragma: no cover
            with suppress(ValueError):
                log.removeHandler(handler)

            repeat_loggers.add(log.name)

        if log.name == title or level == logging.DEBUG:
            log.setLevel(level)
        else:
            log.setLevel(logging.WARNING)

    return logger
