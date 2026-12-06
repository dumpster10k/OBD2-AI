# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI Car Doctor — mobilna aplikacja diagnostyczna OBD-II (Python 3.12+, Kivy 2.3+). Odczyt telemetrii przez adapter ELM327, lokalne modele AI (offline-first), asystent głosowy STT/TTS. Zasady workflow (branching, commity, PR, coverage gate) → `AGENTS.md`.

## Architecture

Trzy warstwy: `ui/main.py` (Kivy UI + `DashboardController`) → `services/` (logika biznesowa, ~20 modułów) → `core/obd_client.py` (komunikacja z ELM327).

**`DashboardController`** (ui/main.py) jest centrum: łączy OBDClient, AIEngine, telemetrię i preferencje; zarządza sesjami SQLite i trybami agenta (LIVE / POST_TRIP_ECO / ASK_USER); obsługuje alarmy krytyczne i predykcyjne z TTS.

Mapa modułów serwisowych (szukaj po nazwie, nie tu): `diagnostic_ai.py` (triage DTC), `agent_advisor.py` (doradca telemetrii), `predictive_analyzer.py` (DPF soot / LTFT1 drift), `auto_diagnosis.py` (skan DTC w ruchu), `anomaly_report.py` (raport anomalii + CSV), `telemetry_logger.py` (SQLite), `speech_service.py` (STT/TTS offline).

## Development Commands

```bash
# Bramka przed commitem: testy + coverage ≥80% + lint + format
PYTHONPATH=. python -m pytest --cov=core --cov=services --cov=ui --cov-report=term-missing --cov-fail-under=80
uvx ruff check . && uvx ruff format --check .

# Pojedynczy test / szybszy przebieg bez coverage
KIVY_NO_ARGS=1 PYTHONPATH=. python -m pytest tests/test_ui.py::test_name -xvs
KIVY_NO_ARGS=1 PYTHONPATH=. python -m pytest -q

# Android APK (buildozer.spec + .github/workflows/android.yml, target arm64-v8a)
buildozer android debug
```

Środowisko testowe: `/tmp/obd2-venv/bin/python` (Python 3.14, wszystkie zależności). Zawsze `KIVY_NO_ARGS=1` — bez tego Kivy otwiera okno i testy wiszą. Ruff nie jest zainstalowany globalnie — używaj `uvx ruff`.

Pliki w `.agents/skills/` łamią `ruff format --check .` — są celowo nie-commitowane; bramkę uruchamiaj na kodzie Pythona, nie na całym drzewie z tymi plikami.

## Key Patterns

**FakeOBDConnection** (`tests/test_ui.py`) — fake połączenia OBD bez sprzętu; setiap test DashboardController idzie przez ten fixture:

```python
from tests.test_ui import FakeOBDConnection
controller = DashboardController(obd_client=OBDClient(connection=FakeOBDConnection(dtc=[])), ...)
```

**WidgetStub** (ui/main.py) — atrapa widgetów Kivy dla środowisk bez GUI; UI testuje się przez `DashboardController`, nie przez renderowanie.

**Ścieżka próbki telemetrii:** `start_telemetry_logging()` → sesja SQLite → `TelemetryHarvester` (1s, lub 5s w battery saver) → callback `_on_harvester_sample()` (aktualizacja UI + analiza) → `end_session()`. Predykcyjne ostrzeżenia i auto-skan DTC hookują się w ten sam callback.

**Safety (AGENTS.md pkt 7, źródłem prawdy jest AGENTS.md):** kasowanie DTC wyłącznie przy `speed == 0` z ręcznym potwierdzeniem; analizy AI = hipotezy do weryfikacji warsztatowej; VIN/dane osobowe/klucze maskowane w logach.

## Testing Conventions

- Testy jednostkowe odizolowane od sprzętu (mocki, fake connections); integracyjne testują `DashboardController` z realnymi serwisami i fake OBD.
- SQLite przez fixture `tmp_path` — bez stanów współdzielonych między testami.
- Coverage ≥80% dla `core`, `services`, `ui` (brama w CI i lokalnie).

## Git Workflow Tips

**Po merge'u PR do `development`:**
```bash
git checkout development && git pull origin development
git checkout -b feature/<next-task>  # nowa gałąź z aktualnego development
```

**Tworzenie PR:** zawsze `gh pr create --base development` (domyślnie byłby master).

**Rozwiązywanie konfliktów merge:**
```bash
git checkout feature/<branch> && git merge origin/development
# rozwiąż konflikty w plikach (Edit tool), potem:
git add <resolved_files>
git commit -m "Merge origin/development into feature/<branch>"
git push origin feature/<branch>
gh pr merge <PR_NR> --merge
```

## Referencje modułowe

- `docs/diagnostic_ai.md` — reguły triage'u i poziomy pilności
- `docs/ai_models.md` — specyfikacja modeli LLM (GGUF) i mowy (Whisper/Piper)
- `docs/ui_dashboard.md` — architektura DashboardController i protokół kasowania DTC
- `.agents/skills/obd2-*/SKILL.md` — pisanie czujników, interpretacja logów ECU, wykresy/wskaźniki, testy aktuatorów