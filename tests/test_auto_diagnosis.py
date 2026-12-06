from pathlib import Path

import pytest

from core.obd_client import OBDClient
from services.auto_diagnosis import AutoDiagnosisManager
from services.telemetry_logger import TelemetryLogger
from tests.test_ui import FakeOBDConnection


@pytest.fixture
def fake_obd():
    return OBDClient(connection=FakeOBDConnection(dtc=[]))


@pytest.fixture
def telemetry_logger(tmp_path: Path):
    return TelemetryLogger(db_path=tmp_path / "test_auto_diag.db")


@pytest.fixture
def auto_diag(fake_obd, telemetry_logger):
    return AutoDiagnosisManager(obd_client=fake_obd, telemetry_logger=telemetry_logger)


def test_auto_diagnosis_initial_state(auto_diag: AutoDiagnosisManager):
    """Początkowy stan: brak znanych DTC, auto_scan wyłączone."""
    status = auto_diag.get_status_summary()

    assert status["auto_scan_enabled"] is False
    assert status["known_dtcs_count"] == 0
    assert status["known_dtcs"] == []


def test_auto_diagnosis_start_stop(auto_diag: AutoDiagnosisManager):
    """Start/stop auto-scan zmienia stan."""
    auto_diag.start_auto_scan()
    assert auto_diag.auto_scan_enabled is True

    auto_diag.stop_auto_scan()
    assert auto_diag.auto_scan_enabled is False


def test_auto_diagnosis_scan_no_connection(auto_diag: AutoDiagnosisManager):
    """Skan bez połączenia zwraca puste wyniki."""
    result = auto_diag.scan_and_detect_changes()

    assert result["new_codes"] == []
    assert result["cleared_codes"] == []
    assert result["alert_message"] is None


def test_auto_diagnosis_scan_new_dtc(auto_diag: AutoDiagnosisManager, fake_obd):
    """Skan wykrywa nowe DTC."""
    # Symuluj nowe DTC
    fake_obd.connection.dtc = ["P0128", "P0442"]

    result = auto_diag.scan_and_detect_changes()

    assert "P0128" in result["new_codes"]
    assert "P0442" in result["new_codes"]
    assert result["alert_message"] is not None
    assert "P0128" in result["alert_message"]


def test_auto_diagnosis_scan_cleared_dtc(auto_diag: AutoDiagnosisManager, fake_obd):
    """Skan wykryje skasowane DTC (po wcześniejszym zarejestrowaniu)."""
    # Pierwszy skan - zarejestruj DTC
    fake_obd.connection.dtc = ["P0128"]
    auto_diag.scan_and_detect_changes()

    # Drugi skan - DTC zniknęły
    fake_obd.connection.dtc = []
    result = auto_diag.scan_and_detect_changes()

    assert "P0128" in result["cleared_codes"]


def test_auto_diagnosis_scan_unchanged(auto_diag: AutoDiagnosisManager, fake_obd):
    """Skan bez zmian zwraca unchanged."""
    fake_obd.connection.dtc = ["P0128"]

    # Pierwszy skan
    auto_diag.scan_and_detect_changes()
    # Drugi skan - te same DTC
    result = auto_diag.scan_and_detect_changes()

    assert "P0128" in result["unchanged"]
    assert result["new_codes"] == []


def test_auto_diagnosis_scan_with_session_logging(auto_diag: AutoDiagnosisManager, telemetry_logger, fake_obd):
    """Skan z session_id zapisuje zmiany do audit log."""
    session_id = telemetry_logger.start_session(vehicle_name="Test Auto Diag")

    fake_obd.connection.dtc = ["P0128"]
    auto_diag.scan_and_detect_changes(session_id=session_id)

    # Sprawdź czy wpis został zapisany
    events = telemetry_logger.get_audit_events(session_id)
    assert len(events) >= 1
    assert events[0]["event_type"] == "auto_diagnosis_scan"
    assert "P0128" in events[0]["details"]


def test_auto_diagnosis_speak_alert_no_speech_service(auto_diag: AutoDiagnosisManager):
    """TTS bez serwisu mowy zwraca False."""
    result = auto_diag.speak_alert("Test alert")

    assert result is False


def test_auto_diagnosis_status_summary(auto_diag: AutoDiagnosisManager, fake_obd):
    """Status summary zawiera aktualne DTC."""
    fake_obd.connection.dtc = ["P0128", "P0442"]
    auto_diag.scan_and_detect_changes()

    status = auto_diag.get_status_summary()

    assert status["known_dtcs_count"] == 2
    assert "P0128" in status["known_dtcs"]
    assert "P0442" in status["known_dtcs"]


def test_auto_diagnosis_multiple_scans(auto_diag: AutoDiagnosisManager, fake_obd):
    """Wielokrotne skanie aktualizują stan."""
    # Pierwszy skan
    fake_obd.connection.dtc = ["P0128"]
    auto_diag.scan_and_detect_changes()

    # Drugi skan - dodaj nowy kod
    fake_obd.connection.dtc = ["P0128", "P0442"]
    result = auto_diag.scan_and_detect_changes()

    assert "P0442" in result["new_codes"]
    assert "P0128" not in result["new_codes"]  # Był już znany


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
