import pytest

from memory.service import MemoryService


@pytest.fixture
def svc(tmp_path):
    service = MemoryService.__new__(MemoryService)
    service.daily_dir = tmp_path / "daily"
    service.archive_dir = tmp_path / "archive"
    service.notepads_dir = tmp_path / "notepads"
    service.voice_dir = tmp_path / "voice"
    return service


# ---------------------------------------------------------------------------
# Helpers


def _write(path, content="content"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)


# ---------------------------------------------------------------------------


class TestReadMemory:
    @staticmethod
    def test_returns_none_when_missing(svc):
        assert svc.read_memory("01-01-2026") is None

    @staticmethod
    def test_returns_content_when_present(svc):
        _write(svc.daily_dir / "01-01-2026.md", "hello")
        assert svc.read_memory("01-01-2026") == "hello"


class TestSaveMemory:
    @staticmethod
    def test_creates_file(svc):
        svc.save_memory("data", "02-01-2026")
        assert (svc.daily_dir / "02-01-2026.md").read_text() == "data"

    @staticmethod
    def test_creates_parent_dirs(svc):
        assert not svc.daily_dir.exists()
        svc.save_memory("data", "03-01-2026")
        assert svc.daily_dir.exists()

    @staticmethod
    def test_overwrites_existing(svc):
        svc.save_memory("old", "04-01-2026")
        svc.save_memory("new", "04-01-2026")
        assert (svc.daily_dir / "04-01-2026.md").read_text() == "new"


class TestMoveToArchive:
    @staticmethod
    def test_moves_file(svc):
        _write(svc.daily_dir / "05-01-2026.md", "ctx")
        svc.move_to_archive("05-01-2026")
        assert not (svc.daily_dir / "05-01-2026.md").exists()
        assert (svc.archive_dir / "05-01-2026.md").read_text() == "ctx"

    @staticmethod
    def test_raises_when_source_missing(svc):
        with pytest.raises(FileNotFoundError):
            svc.move_to_archive("06-01-2026")


class TestGetUnprocessedMemories:
    @staticmethod
    def test_empty_when_daily_missing(svc):
        assert svc.get_unprocessed_memories() == []

    @staticmethod
    def test_returns_sorted_paths(svc):
        _write(svc.daily_dir / "10-01-2026.md")
        _write(svc.daily_dir / "08-01-2026.md")
        _write(svc.daily_dir / "09-01-2026.md")
        paths = svc.get_unprocessed_memories()
        assert [p.name for p in paths] == [
            "08-01-2026.md",
            "09-01-2026.md",
            "10-01-2026.md",
        ]

    @staticmethod
    def test_ignores_non_md_files(svc):
        _write(svc.daily_dir / "11-01-2026.md")
        _write(svc.daily_dir / "notes.txt")
        paths = svc.get_unprocessed_memories()
        assert len(paths) == 1
        assert paths[0].name == "11-01-2026.md"


class TestReadNotepad:
    @staticmethod
    def test_returns_none_when_missing(svc):
        assert svc.read_notepad("mining_notepad") is None

    @staticmethod
    def test_returns_content_when_present(svc):
        _write(svc.notepads_dir / "mining_notepad.md", "notes")
        assert svc.read_notepad("mining_notepad") == "notes"


class TestSaveNotepad:
    @staticmethod
    def test_creates_notepad(svc):
        svc.save_notepad("mining_notepad", "draft notes")
        assert (svc.notepads_dir / "mining_notepad.md").read_text() == "draft notes"

    @staticmethod
    def test_overwrites_existing(svc):
        svc.save_notepad("mining_notepad", "v1")
        svc.save_notepad("mining_notepad", "v2")
        assert (svc.notepads_dir / "mining_notepad.md").read_text() == "v2"


class TestReadBrainDumps:
    DUMP_CONTENT = "---\ndate: 2026-01-15\nbrain_dump: true\n---\n\nnotes"
    PLAIN_CONTENT = "---\ndate: 2026-01-16\n---\n\nbriefing only"

    @staticmethod
    def test_skips_files_without_brain_dump_flag(svc):
        _write(svc.daily_dir / "16-01-2026.md", TestReadBrainDumps.PLAIN_CONTENT)
        assert svc.read_brain_dumps(days=30) == []

    @staticmethod
    def test_includes_files_from_daily(svc):
        _write(svc.daily_dir / "15-01-2026.md", TestReadBrainDumps.DUMP_CONTENT)
        result = svc.read_brain_dumps(days=365)
        assert result == [TestReadBrainDumps.DUMP_CONTENT]

    @staticmethod
    def test_includes_files_from_archive(svc):
        _write(svc.archive_dir / "15-01-2026.md", TestReadBrainDumps.DUMP_CONTENT)
        result = svc.read_brain_dumps(days=365)
        assert result == [TestReadBrainDumps.DUMP_CONTENT]

    @staticmethod
    def test_respects_days_cutoff(svc):
        # 15-01-2026 is well in the past; days=1 should exclude it
        _write(svc.daily_dir / "15-01-2026.md", TestReadBrainDumps.DUMP_CONTENT)
        assert svc.read_brain_dumps(days=1) == []

    @staticmethod
    def test_returns_oldest_first(svc):
        content_a = "---\nbrain_dump: true\n---\nA"
        content_b = "---\nbrain_dump: true\n---\nB"
        _write(svc.daily_dir / "20-01-2026.md", content_b)
        _write(svc.archive_dir / "18-01-2026.md", content_a)
        result = svc.read_brain_dumps(days=365)
        assert result == [content_a, content_b]

    @staticmethod
    def test_ignores_files_with_unparseable_names(svc):
        _write(svc.daily_dir / "bad-name.md", TestReadBrainDumps.DUMP_CONTENT)
        # should not raise, just skip
        assert svc.read_brain_dumps(days=365) == []


class TestSaveBrainDump:
    EXISTING = (
        "---\ndate: 01-06-2026\nsources: [slack]\n---\n\n## Daily Brief\nsome brief\n"
    )

    @staticmethod
    def test_creates_file_when_none_exists(svc):
        svc.save_brain_dump("my notes", "01-06-2026")
        content = (svc.daily_dir / "01-06-2026.md").read_text()
        assert "## Brain Dump\nmy notes" in content
        assert "brain_dump: true" in content

    @staticmethod
    def test_adds_section_to_existing_file(svc):
        _write(svc.daily_dir / "01-06-2026.md", TestSaveBrainDump.EXISTING)
        svc.save_brain_dump("my notes", "01-06-2026")
        content = (svc.daily_dir / "01-06-2026.md").read_text()
        assert "## Brain Dump\nmy notes" in content
        assert "## Daily Brief\nsome brief" in content

    @staticmethod
    def test_replaces_existing_brain_dump_section(svc):
        existing = TestSaveBrainDump.EXISTING + "\n## Brain Dump\nold notes"
        _write(svc.daily_dir / "01-06-2026.md", existing)
        svc.save_brain_dump("new notes", "01-06-2026")
        content = (svc.daily_dir / "01-06-2026.md").read_text()
        assert "new notes" in content
        assert "old notes" not in content

    @staticmethod
    def test_sets_brain_dump_flag_when_missing(svc):
        _write(svc.daily_dir / "01-06-2026.md", TestSaveBrainDump.EXISTING)
        svc.save_brain_dump("my notes", "01-06-2026")
        content = (svc.daily_dir / "01-06-2026.md").read_text()
        assert "brain_dump: true" in content

    @staticmethod
    def test_preserves_section_after_brain_dump(svc):
        existing = (
            TestSaveBrainDump.EXISTING
            + "\n## Brain Dump\nold\n\n## Other Section\nkeep me"
        )
        _write(svc.daily_dir / "01-06-2026.md", existing)
        svc.save_brain_dump("new notes", "01-06-2026")
        content = (svc.daily_dir / "01-06-2026.md").read_text()
        assert "## Other Section\nkeep me" in content
