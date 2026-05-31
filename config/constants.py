import os

# Agents
HARVEST_AGENT = "harvest"
MINER_AGENT = "miner"
EDITOR_AGENT = "editor"
WRITER_AGENT = "writer"
DISRUPTOR_AGENT = "disruptor"

# Paths
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATABASE_PATH = os.path.join(_ROOT, "brain/nudge.db")

# Miscellaneous
DEFAULT_TIMEZONE = "Asia/Kolkata"
