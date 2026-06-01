import sys
from pathlib import Path

# Add skill scripts dir to sys.path so generate_cockpit/generate_staff_call are importable
sys.path.insert(0, str(Path(__file__).parent / ".claude" / "skills" / "weekly-summary" / "scripts"))
