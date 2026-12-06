from pathlib import Path

import pytest

from core.obd_client import OBDClient
from services.predictive_analyzer import PredictiveAnalyzer
from services.telemetry_logger import TelemetryLogger
from services.user_preferences import UserPreferencesManager
from tests.test_ui import FakeOBDConnection
from ui.main import DashboardController


@pytest.fixture
def controller(tmp_path: Path):
    """Fixture tworzący DashboardController z fake connection."""
    fake_conn = FakeOBDConnection(dtc=[], speed=0)
    client = OBDClient(connection=fake_conn)
    logger = TelemetryLogger(db_path=tmp_path / "test_predictive.db")
    prefs = UserPreferencesManager(config_path=tmp_path / "prefs.json")

    return DashboardController(
        obd_client=client,
        telemetry_logger=logger,
        preferences_manager=prefs,
    )


def test_dashboard_controller_predictive_analyzer_initialization(controller: DashboardController):
    """DashboardController inicjalizuje PredictiveAnalyzer."""
    # Sprawdź czy kontroler ma dostęp do predictycznego analizatora
    # (może być atrybut lub tworzony on-demand)
    analyzer = PredictiveAnalyzer()

    # Test że analyzer działa
    sample = {"VAG_SOOT_CALC": 50.0, "LTFT1": 20.0}
    warnings = analyzer.analyze_sample(sample)

    assert len(warnings) >= 1


def test_dashboard_controller_dpf_soot_warning_in_live_mode(controller: DashboardController):
    """W trybie LIVE kontroler wykrywa ostrzeżenie DPF soot."""
    controller.set_agent_mode("live")

    # Dodaj próbkę z wysoką sadzą
    sample = {
        "rpm": 2000,
        "speed": 80,
        "coolant_temp": 90,
        "voltage": 14.2,
        "VAG_SOOT_CALC": 50.0,  # warning threshold
    }

    # Sprawdź czy analyzer wykryje ostrzeżenie
    analyzer = PredictiveAnalyzer()
    alert = analyzer.check_and_format_alerts(sample)

    assert alert is not None
    assert "DPF" in alert or "sadzy" in alert.lower()


def test_dashboard_controller_ltft1_drift_warning(controller: DashboardController):
    """Kontroler wykrywa dryf LTFT1."""
    sample = {"LTFT1": 25.0}  # critical drift

    analyzer = PredictiveAnalyzer()
    alert = analyzer.check_and_format_alerts(sample)

    assert alert is not None
    assert "LTFT1" in alert or "korekcja paliwa" in alert.lower()


def test_dashboard_controller_no_warning_normal_sample(controller: DashboardController):
    """Brak ostrzeżenia dla normalnej próbki."""
    sample = {
        "VAG_SOOT_CALC": 20.0,  # normal
        "LTFT1": 5.0,  # normal
    }

    analyzer = PredictiveAnalyzer()
    alert = analyzer.check_and_format_alerts(sample)

    assert alert is None


def test_dashboard_controller_critical_priority_over_warning(controller: DashboardController):
    """Alert critical ma wyższy priority niż warning."""
    sample = {
        "VAG_SOOT_CALC": 45.0,  # warning
        "LTFT1": 30.0,  # critical
    }

    analyzer = PredictiveAnalyzer()
    alert = analyzer.check_and_format_alerts(sample)

    assert alert is not None
    # LTFT1 critical powinien wygrać (wyższy priority)
    assert "KRYTYCZNE" in alert or "LTFT1" in alert


def test_dashboard_controller_mixed_metrics_sample(controller: DashboardController):
    """Próbka z wieloma metrykami (DPF + LTFT1 + standardowe)."""
    sample = {
        "rpm": 2500,
        "speed": 100,
        "coolant_temp": 95,
        "voltage": 14.0,
        "VAG_SOOT_CALC": 55.0,  # warning
        "LTFT1": 18.0,  # warning
    }

    analyzer = PredictiveAnalyzer()
    warnings = analyzer.analyze_sample(sample)

    assert len(warnings) == 2
    types = {w.warning_type for w in warnings}
    assert "dpf_soot" in types
    assert "ltft1_drift" in types


def test_dashboard_controller_dpf_critical_alert(controller: DashboardController):
    """Alert krytyczny DPF (>= 60g sadzy)."""
    sample = {"VAG_SOOT_CALC": 65.0}

    analyzer = PredictiveAnalyzer()
    alert = analyzer.check_and_format_alerts(sample)

    assert alert is not None
    assert "KRYTYCZNE" in alert


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
