from __future__ import annotations

import sys
from pathlib import Path

# Zapewnienie dostępności modułów projektu niezależnie od katalogu uruchomienia (np. Android / p4a)
_PROJECT_ROOT = str(Path(__file__).resolve().parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)


def main() -> None:
    """Punkt wejścia aplikacji Kivy (desktop oraz Android Buildozer)."""
    from ui.main import AIDoctorApp

    AIDoctorApp().run()


if __name__ == "__main__":
    main()
