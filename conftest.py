# conftest.py — pytest configuration for StadiumMate
#
# Adds the project root to sys.path so that `app.*` imports
# resolve correctly from within the tests/ directory.

import sys
from pathlib import Path

# Insert project root (parent of this file) at the front of sys.path
sys.path.insert(0, str(Path(__file__).parent))
