"""独立入口：运行安全版博客."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import app  # noqa: E402


if __name__ == "__main__":
    app.run(debug=True, port=5000)




