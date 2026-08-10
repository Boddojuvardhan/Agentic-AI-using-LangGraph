"""
run.py — One-click project launcher.

Usage:
    python run.py
"""
from __future__ import annotations

import sys
import threading
import time
import webbrowser
from pathlib import Path

BANNER = r"""
 ╔══════════════════════════════════════════════════════╗
 ║   Agentic AI Studio                                 ║
 ║   Powered by LangGraph · FastAPI · Python           ║
 ╠══════════════════════════════════════════════════════╣
 ║   Multi-Agent StateGraph │ Human-in-the-Loop (HITL) ║
 ║   Reflection Loops       │ MemorySaver Checkpoints  ║
 ╚══════════════════════════════════════════════════════╝
"""

REQUIRED = {
    "fastapi":  "fastapi",
    "uvicorn":  "uvicorn",
    "langgraph": "langgraph",
    "pydantic": "pydantic",
    "dotenv":   "python-dotenv",
}


def _check_deps() -> list[str]:
    missing = []
    for imp_name, pip_name in REQUIRED.items():
        try:
            __import__(imp_name)
        except ImportError:
            missing.append(pip_name)
    return missing


def _open_browser(url: str, delay: float = 1.5) -> None:
    time.sleep(delay)
    webbrowser.open(url)


def main() -> None:
    print(BANNER)

    # Make sure the project root is on sys.path
    root = Path(__file__).resolve().parent
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    # Dependency check
    missing = _check_deps()
    if missing:
        print(f"  ⚠  Missing packages: {', '.join(missing)}")
        print("     Run:  pip install -r requirements.txt\n")

    from app.core.config import settings  # noqa: E402  (late import after path fix)
    import uvicorn  # noqa: E402

    url = f"http://{settings.HOST}:{settings.PORT}"
    print(f"  →  Server      : {url}")
    print(f"  →  Mock mode   : {settings.MOCK_MODE}")
    print(f"  →  Auto-reload : on")
    print(f"  →  Opening browser in ~2 s …\n")

    threading.Thread(target=_open_browser, args=(url,), daemon=True).start()

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True,
        log_level="info",
    )


if __name__ == "__main__":
    main()
