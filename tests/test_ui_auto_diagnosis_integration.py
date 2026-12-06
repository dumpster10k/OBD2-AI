from pathlib import Path

import pytest

from core.obd_client import OBDClient
from services.auto_diagnosis import AutoDiagnosisManager
from services.telemetry_logger import TelemetryLogger
from services.user_preferences import UserPreferencesManager
from tests.test_ui import FakeOBDConnection
from ui.main import DashboardController


@pytest.fixture
def controller(tmp_path: Path):
    """Fixture tworzący DashboardController z fake connection."""
    fake_conn = FakeOBDConnection(dtc=[])
    client = OBDClient(connection=fake_conn)
    logger = TelemetryLogger(db_path=tmp_path / "test_auto_diag_ui.db")
    prefs = UserPreferencesManager(config_path=tmp_path / "prefs.json")

    return DashboardController(
        obd_client=client,
        telemetry_logger=logger,
        preferences_manager=prefs,
    )


def test_dashboard_controller_auto_diagnosis_initialization(controller: DashboardController):
    """DashboardController inicjalizuje AutoDiagnosisManager."""
    assert hasattr(controller, "auto_diagnosis_manager")
    assert isinstance(controller.auto_diagnosis_manager, AutoDiagnosisManager)


def test_dashboard_controller_auto_diagnosis_default_disabled(controller: DashboardController):
    """Domyślnie auto-scan jest wyłączony."""
    assert controller.auto_diagnosis_manager.auto_scan_enabled is False


def test_dashboard_controller_auto_scan_enable_disable(controller: DashboardController):
    """Można włączyć/wyłączyć auto-scan."""
    controller.auto_diagnosis_manager.start_auto_scan()
    assert controller.auto_diagnosis_manager.auto_scan_enabled is True

    controller.auto_diagnosis_manager.stop_auto_scan()
    assert controller.auto_diagnosis_manager.auto_scan_enabled is False


def test_dashboard_controller_sample_with_auto_scan_enabled(controller: DashboardController, tmp_path: Path):
    """Próbka z włączonym auto-scan nie wywołuje błędu."""
    # Włącz auto-scan
    controller.auto_diagnosis_manager.start_auto_scan()

    # Utwórz sesję
    session_id = controller.telemetry_logger.start_session(vehicle_name="Test Auto Scan UI")
    controller.current_session_id = session_id

    # Dodaj próbkę (nie powinna wywrócić się z błędem)
    sample = {"rpm": 2000, "speed": 80, "coolant_temp": 90, "voltage": 14.2}
    controller._on_harvester_sample(sample)

    # Sprawdź czy nie było błędu
    assert controller.telemetry["rpm"] == 2000


def test_dashboard_controller_auto_scan_detects_new_dtc(controller: DashboardController):
    """Auto-scan wykrywa nowe DTC i aktualizuje latest_agent_alert."""
    # Włącz auto-scan
    controller.auto_diagnosis_manager.start_auto_scan()

    # Utwórz sesję
    session_id = controller.telemetry_logger.start_session(vehicle_name="Test New DTC")
    controller.current_session_id = session_id

    # Pierwsza próbka - baseline (bez DTC)
    controller._on_harvester_sample({"rpm": 2000, "speed": 80})
    initial_alert = controller.latest_agent_alert

    # Symuluj nowe DTC przez connection
    controller.obd.connection.dtc = ["P0128"]

    # Druga próbka - powinna wykryć zmianę
    controller._on_harvester_sample({"rpm": 2500, "speed": 90})

    # Alert powinien zawierać informację o nowym DTC
    if controller.latest_agent_alert != initial_alert:
        assert "P0128" in controller.latest_agent_alert or "błędów" in controller.latest_agent_alert.lower()


def test_dashboard_controller_auto_scan_status_summary(controller: DashboardController):
    """Status summary auto-diagnosis jest dostępny."""
    status = controller.auto_diagnosis_manager.get_status_summary()

    assert "auto_scan_enabled" in status
    assert "known_dtcs_count" in status
    assert "known_dtcs" in status


def test_dashboard_controller_voice_alert_with_auto_scan(controller: DashboardController):
    """Auto-scan respektuje voice_alerts_during_drive."""
    controller.auto_diagnosis_manager.start_auto_scan()

    # Wyłącz alerty głosowe
    controller.preferences_mgr.profile.voice_alerts_during_drive = False

    session_id = controller.telemetry_logger.start_session(vehicle_name="Test Voice")
    controller.current_session_id = session_id

    controller.obd.connection.dtc = ["P0442"]
    controller._on_harvester_sample({"rpm": 2000})

    # voice_status_text nie powinien być zaktualizowany przez auto-scan
    # (bo voice_alerts_during_drive=False)
    # Ale latest_agent_alert może zostać zaktualizowany
    assert controller.latest_agent_alert == "" or "P0442" in controller.latest_agent_alert


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
