import logging
import time
from functools import wraps
from typing import Any, Callable

logger = logging.getLogger(__name__)


def time_logger(func: Callable[..., Any]) -> Callable[..., Any]:
    """関数の実行時間を計測してログ出力するデコレータ"""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start_time = time.perf_counter()

        result = func(*args, **kwargs)

        end_time = time.perf_counter()
        process_time = end_time - start_time
        logger.info("[%s] 実行時間: %.6f 秒", func.__name__, process_time)
        return result

    return wrapper


def action_logger(func: Callable[..., Any]) -> Callable[..., Any]:
    """関数の開始と終了を華やかにログ出力するデコレータ"""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.info("★ [%s] の処理を開始します", func.__name__)

        result = func(*args, **kwargs)

        logger.info("☆ [%s] の処理が終了しました", func.__name__)
        return result

    return wrapper
