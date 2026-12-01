from __future__ import annotations

import configparser
from pathlib import Path

import main as root_main
import ui.main as ui_main

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_root_main_launches_ai_doctor_app(monkeypatch) -> None:
    """Sprawdza, czy root main.py wywołuje AIDoctorApp().run()."""
    called = {"count": 0}

    class FakeApp:
        def run(self) -> None:
            called["count"] += 1

    monkeypatch.setattr(ui_main, "AIDoctorApp", FakeApp)
    root_main.main()
    assert called["count"] == 1


def test_buildozer_spec_contains_required_obd2_settings() -> None:
    """Weryfikuje konfigurację buildozer.spec pod kątem Kivy, OBD i uprawnień Android."""
    spec_path = REPO_ROOT / "buildozer.spec"
    assert spec_path.is_file()

    parser = configparser.ConfigParser()
    parser.read(spec_path, encoding="utf-8")

    assert parser.has_section("app")
    assert parser.get("app", "package.name") == "obd2ai"

    reqs = {item.strip() for item in parser.get("app", "requirements").split(",")}
    assert {"python3", "kivy", "obd", "pyserial", "pint", "sqlite3"}.issubset(reqs)

    exts = {item.strip() for item in parser.get("app", "source.include_exts").split(",")}
    assert {"py", "ttf", "codepoints"}.issubset(exts)

    perms = {item.strip() for item in parser.get("app", "android.permissions").split(",")}
    assert {"INTERNET", "BLUETOOTH", "BLUETOOTH_CONNECT", "BLUETOOTH_SCAN"}.issubset(perms)


def test_android_workflow_exists() -> None:
    """Sprawdza obecność workflow GitHub Actions do budowania APK."""
    workflow_path = REPO_ROOT / ".github" / "workflows" / "android.yml"
    assert workflow_path.is_file()
    content = workflow_path.read_text(encoding="utf-8")
    assert "buildozer" in content
    assert "bin/*.apk" in content
