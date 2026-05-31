import re
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from config.constants import DEFAULT_TIMEZONE, MEMORY_DIR, NOTEPADS_DIR, VOICE_DIR
from memory.logger import logger


class MemoryService:
    def __init__(self):
        self.daily_dir = MEMORY_DIR / "daily"
        self.archive_dir = MEMORY_DIR / "archive"
        self.notepads_dir = NOTEPADS_DIR
        self.voice_dir = VOICE_DIR
        logger.info("MemoryService initialized")

    def _resolve_date(self, date: str | None = None) -> str:
        if date:
            return date
        tz = ZoneInfo(DEFAULT_TIMEZONE)
        return datetime.now(tz).strftime("%d-%m-%Y")

    def read_memory(self, date: str | None = None) -> str | None:
        path = self.daily_dir / f"{self._resolve_date(date)}.md"
        if not path.exists():
            return None
        return path.read_text()

    def save_memory(self, content: str, date: str | None = None) -> None:
        path = self.daily_dir / f"{self._resolve_date(date)}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        logger.info("Memory saved for %s", self._resolve_date(date))

    def move_to_archive(self, date: str | None = None) -> None:
        date_str = self._resolve_date(date)
        src = self.daily_dir / f"{date_str}.md"

        if not src.exists():
            raise FileNotFoundError(f"No daily memory found for {date_str}")

        dst = self.archive_dir / f"{date_str}.md"
        dst.parent.mkdir(parents=True, exist_ok=True)
        src.rename(dst)
        logger.info("Archived memory for %s", date_str)

    def get_unprocessed_memories(self) -> list[Path]:
        if not self.daily_dir.exists():
            return []
        return sorted(p for p in self.daily_dir.iterdir() if p.suffix == ".md")

    def read_notepad(self, name: str) -> str | None:
        path = self.notepads_dir / f"{name}.md"
        if not path.exists():
            return None
        return path.read_text()

    def save_notepad(self, name: str, content: str) -> None:
        path = self.notepads_dir / f"{name}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        logger.info("Notepad '%s' saved", name)

    def save_brain_dump(self, notes: str, date: str | None = None) -> None:
        date_str = self._resolve_date(date)
        content = self.read_memory(date_str)

        if content is None:
            content = f"---\ndate: {date_str}\nbrain_dump: true\n---\n\n## Brain Dump\n{notes}"

            self.save_memory(content, date_str)
            logger.info("Brain dump saved for %s", date_str)
            return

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

        self.save_memory(content, date_str)
        logger.info("Brain dump saved for %s", date_str)

    def read_brain_dumps(self, days: int) -> list[str]:
        tz = ZoneInfo(DEFAULT_TIMEZONE)
        cutoff = datetime.now(tz).date() - timedelta(days=days)

        results: list[tuple[datetime, str]] = []
        for directory in (self.daily_dir, self.archive_dir):
            if not directory.exists():
                continue
            for path in directory.iterdir():
                if path.suffix != ".md":
                    continue

                try:
                    file_date = datetime.strptime(path.stem, "%d-%m-%Y").date()
                except ValueError:
                    continue

                if file_date < cutoff:
                    continue

                content = path.read_text()
                if "brain_dump: true" in content:
                    results.append((file_date, content))

        results.sort(key=lambda x: x[0])
        return [content for _, content in results]
