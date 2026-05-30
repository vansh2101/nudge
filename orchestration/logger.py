import logging
from rich.logging import RichHandler

handler = RichHandler(rich_tracebacks=True)
handler.setFormatter(logging.Formatter("[%(name)s] %(message)s"))

logging.basicConfig(level=logging.INFO, handlers=[handler])
logger = logging.getLogger("orchestration")
