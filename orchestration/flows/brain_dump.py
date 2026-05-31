import re

from memory import MemoryService
from orchestration.flows.base import BaseFlow
from orchestration.models import FlowResult, Status
from orchestration.logger import logger
from shared.utils import resolve_date


class BrainDumpFlow(BaseFlow):
    def __init__(self):
        self.memory_service = MemoryService()

    def invoke(self, notes: str, date: str | None = None) -> FlowResult:
        date_str = resolve_date(date)
        content = self.memory_service.read_memory(date_str)

        if content is None:
            content = f"---\ndate: {date_str}\nbrain_dump: true\n---\n\n## Brain Dump\n{notes}"

            self.memory_service.save_memory(content, date_str)
            logger.info("Brain dump saved for %s", date_str)
            return FlowResult(
                status=Status.SUCCESS, message="Brain dump saved successfully"
            )

        if content.startswith("---"):
            _, fm, body = content.split("---", 2)
            if "brain_dump:" in fm:
                fm = re.sub(r"brain_dump:.*", "brain_dump: true", fm)
            else:
                fm = fm.rstrip("\n") + "\nbrain_dump: true\n"
            content = f"---{fm}---{body}"

        MARKER = "\n## Brain Dump\n"
        if MARKER in content:
            before, after = content.split(MARKER, 1)
            next_section = re.search(r"\n## ", after)
            tail = after[next_section.start() :] if next_section else ""
            content = before + MARKER + notes + tail
        else:
            content = content.rstrip("\n") + f"\n\n## Brain Dump\n{notes}"

        self.memory_service.save_memory(content, date_str)

        logger.info("Brain dump saved for %s", date_str)
        return FlowResult(
            status=Status.SUCCESS, message="Brain dump saved successfully"
        )
