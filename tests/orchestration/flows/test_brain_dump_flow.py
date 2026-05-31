import pytest

from memory.service import MemoryService
from orchestration.flows.brain_dump import BrainDumpFlow
from orchestration.models import Status


EXISTING = (
    "---\ndate: 01-06-2026\nsources: [slack]\n---\n\n## Daily Brief\nsome brief\n"
)


@pytest.fixture
def flow(tmp_path):
    f = BrainDumpFlow.__new__(BrainDumpFlow)
    svc = MemoryService.__new__(MemoryService)
    svc.daily_dir = tmp_path / "daily"
    svc.archive_dir = tmp_path / "archive"
    svc.notepads_dir = tmp_path / "notepads"
    svc.voice_dir = tmp_path / "voice"
    f.memory_service = svc
    return f


def _write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)


def _read(flow, date):
    return (flow.memory_service.daily_dir / f"{date}.md").read_text()


class TestBrainDumpFlowInvoke:
    @staticmethod
    def test_creates_file_when_no_memory_exists(flow):
        flow.invoke("my notes", "01-06-2026")
        content = _read(flow, "01-06-2026")
        assert "## Brain Dump\nmy notes" in content
        assert "brain_dump: true" in content

    @staticmethod
    def test_adds_section_to_existing_file(flow):
        _write(flow.memory_service.daily_dir / "01-06-2026.md", EXISTING)
        flow.invoke("my notes", "01-06-2026")
        content = _read(flow, "01-06-2026")
        assert "## Brain Dump\nmy notes" in content
        assert "## Daily Brief\nsome brief" in content

    @staticmethod
    def test_replaces_existing_brain_dump_section(flow):
        _write(
            flow.memory_service.daily_dir / "01-06-2026.md",
            EXISTING + "\n## Brain Dump\nold notes",
        )
        flow.invoke("new notes", "01-06-2026")
        content = _read(flow, "01-06-2026")
        assert "new notes" in content
        assert "old notes" not in content

    @staticmethod
    def test_sets_brain_dump_flag_when_missing(flow):
        _write(flow.memory_service.daily_dir / "01-06-2026.md", EXISTING)
        flow.invoke("my notes", "01-06-2026")
        assert "brain_dump: true" in _read(flow, "01-06-2026")

    @staticmethod
    def test_preserves_sections_after_brain_dump(flow):
        existing = EXISTING + "\n## Brain Dump\nold\n\n## Other Section\nkeep me"
        _write(flow.memory_service.daily_dir / "01-06-2026.md", existing)
        flow.invoke("new notes", "01-06-2026")
        assert "## Other Section\nkeep me" in _read(flow, "01-06-2026")

    @staticmethod
    def test_returns_success_result(flow):
        result = flow.invoke("notes", "01-06-2026")
        assert result.status == Status.SUCCESS
