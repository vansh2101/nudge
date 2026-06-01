from pathlib import Path

# Agents
HARVEST_AGENT = "harvest"
MINER_AGENT = "miner"
EDITOR_AGENT = "editor"
WRITER_AGENT = "writer"
DISRUPTOR_AGENT = "disruptor"

# Paths
_ROOT = Path(__file__).parent.parent
_BRAIN = _ROOT / "brain"

DATABASE_PATH = _BRAIN / "nudge.db"
MEMORY_DIR = _BRAIN / "memory"
NOTEPADS_DIR = _BRAIN / "notepads"
VOICE_DIR = _BRAIN / "voice"

MCP_CONFIG_PATH = _ROOT / "mcp_config.json"

# Miscellaneous
DEFAULT_TIMEZONE = "Asia/Kolkata"
