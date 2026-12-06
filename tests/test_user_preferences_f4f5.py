from pathlib import Path

import pytest

from services.user_preferences import UserPreferencesManager


@pytest.fixture
def prefs_manager(tmp_path: Path):
    return UserPreferencesManager(config_path=tmp_path / "prefs.json")


def test_predictive_warnings_default(prefs_manager: UserPreferencesManager):
    """Domyślnie predykcyjne ostrzeżenia są włączone."""
    assert prefs_manager.profile.predictive_warnings_enabled is True


def test_auto_dtc_scan_default(prefs_manager: UserPreferencesManager):
    """Domyślnie auto-scan DTC jest wyłączony (opt-in)."""
    assert prefs_manager.profile.auto_dtc_scan_enabled is False


def test_auto_dtc_scan_interval_default(prefs_manager: UserPreferencesManager):
    """Domyślny interwał auto-scan to 30s (optymalizacja obciążenia OBD)."""
    assert prefs_manager.profile.auto_dtc_scan_interval_sec == 30.0


def test_set_predictive_warnings_on_off(prefs_manager: UserPreferencesManager):
    """Można włączyć/wyłączyć predykcyjne ostrzeżenia."""
    prefs_manager.set_predictive_warnings(False)
    assert prefs_manager.profile.predictive_warnings_enabled is False

    prefs_manager.set_predictive_warnings(True)
    assert prefs_manager.profile.predictive_warnings_enabled is True


def test_set_auto_dtc_scan_on_off(prefs_manager: UserPreferencesManager):
    """Można włączyć/wyłączyć auto-scan DTC."""
    prefs_manager.set_auto_dtc_scan(True)
    assert prefs_manager.profile.auto_dtc_scan_enabled is True

    prefs_manager.set_auto_dtc_scan(False)
    assert prefs_manager.profile.auto_dtc_scan_enabled is False


def test_predictive_warnings_persistence(prefs_manager: UserPreferencesManager, tmp_path: Path):
    """Ustawienie predykcyjnych ostrzeżeń przetrwa restart aplikacji."""
    prefs_manager.set_predictive_warnings(False)

    # Przeładuj z pliku
    new_manager = UserPreferencesManager(config_path=tmp_path / "prefs.json")
    assert new_manager.profile.predictive_warnings_enabled is False


def test_auto_dtc_scan_persistence(prefs_manager: UserPreferencesManager, tmp_path: Path):
    """Ustawienie auto-scan przetrwa restart aplikacji."""
    prefs_manager.set_auto_dtc_scan(True)

    # Przeładuj z pliku
    new_manager = UserPreferencesManager(config_path=tmp_path / "prefs.json")
    assert new_manager.profile.auto_dtc_scan_enabled is True


def test_decision_history_logging(prefs_manager: UserPreferencesManager):
    """Zmiany ustawień są logowane w user_decision_history."""
    prefs_manager.set_predictive_warnings(False)
    prefs_manager.set_auto_dtc_scan(True)

    history = prefs_manager.profile.user_decision_history
    assert len(history) >= 2

    actions = [h["action"] for h in history]
    assert "set_predictive_warnings" in actions
    assert "set_auto_dtc_scan" in actions


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
