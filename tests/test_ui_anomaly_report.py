from pathlib import Path

import pytest

from core.obd_client import OBDClient
from services.telemetry_logger import TelemetryLogger
from services.user_preferences import UserPreferencesManager
from tests.test_ui import FakeOBDConnection
from ui.main import DashboardController


@pytest.fixture
def controller(tmp_path: Path):
    """Fixture tworzący DashboardController z fake connection."""
    fake_conn = FakeOBDConnection(dtc=[], speed=0)
    client = OBDClient(connection=fake_conn)
    logger = TelemetryLogger(db_path=tmp_path / "test_ui_anomaly.db")
    prefs = UserPreferencesManager(config_path=tmp_path / "prefs.json")

    return DashboardController(
        obd_client=client,
        telemetry_logger=logger,
        preferences_manager=prefs,
    )


def test_dashboard_controller_generate_anomaly_report_no_session(controller: DashboardController):
    """Generowanie raportu bez sesji zwraca błąd."""
    result = controller.generate_anomaly_report()

    assert result["success"] is False
    assert "Brak zarejestrowanych sesji" in result["message"]
    assert result["report"] is None


def test_dashboard_controller_generate_anomaly_report_empty_session(controller: DashboardController, tmp_path: Path):
    """Generowanie raportu dla pustej sesji zwraca pustą strukturę."""
    session_id = controller.telemetry_logger.start_session(vehicle_name="Test UI")

    result = controller.generate_anomaly_report(session_id=session_id)

    assert result["success"] is True
    assert result["report"]["total_samples"] == 0
    assert len(result["report"]["anomalies"]) == 0


def test_dashboard_controller_generate_anomaly_report_with_anomalies(controller: DashboardController, tmp_path: Path):
    """Generowanie raportu z anomaliami działa poprawnie."""
    session_id = controller.telemetry_logger.start_session(vehicle_name="Test UI Anomalies")

    # Dodaj normalne próbki
    for i in range(5):
        controller.telemetry_logger.log_sample(
            session_id,
            {"rpm": 1500.0 + i * 50, "speed": 60.0, "coolant_temp": 90.0, "voltage": 14.2},
        )

    # Dodaj anomalię krytyczną
    controller.telemetry_logger.log_sample(
        session_id,
        {"rpm": 3000, "speed": 80, "coolant_temp": 120, "voltage": 14.2},
    )

    result = controller.generate_anomaly_report(session_id=session_id)

    assert result["success"] is True
    report = result["report"]
    assert report["total_samples"] == 6
    assert len(report["anomalies"]) >= 1
    assert report["summary"]["critical_count"] >= 1


def test_dashboard_controller_generate_anomaly_report_uses_last_session(
    controller: DashboardController, tmp_path: Path
):
    """Generowanie raportu bez session_id używa ostatniej sesji."""
    # Utwórz sesję i ustaw jako current
    session_id = controller.telemetry_logger.start_session(vehicle_name="Test Last Session")
    controller.current_session_id = session_id

    # Dodaj anomalię
    controller.telemetry_logger.log_sample(
        session_id,
        {"rpm": 1500, "speed": 60, "coolant_temp": 125, "voltage": 14.2},
    )

    result = controller.generate_anomaly_report()  # Bez session_id

    assert result["success"] is True
    assert result["session_id"] == session_id
    assert len(result["report"]["anomalies"]) >= 1


def test_dashboard_controller_export_anomaly_report_csv(controller: DashboardController, tmp_path: Path):
    """Eksport raportu anomalii do CSV działa poprawnie."""
    session_id = controller.telemetry_logger.start_session(vehicle_name="Test Export")

    # Dodaj anomalię
    controller.telemetry_logger.log_sample(
        session_id,
        {"rpm": 1500, "speed": 60, "coolant_temp": 130, "voltage": 14.2},
    )

    # Generuj raport
    report_result = controller.generate_anomaly_report(session_id=session_id)
    assert report_result["success"] is True

    # Eksportuj do CSV
    csv_path = tmp_path / "anomaly_export.csv"
    export_result = controller.export_anomaly_report_csv(report_data=report_result["report"], output_path=str(csv_path))

    assert export_result["success"] is True
    assert Path(export_result["path"]).exists()

    # Sprawdź zawartość CSV
    csv_content = Path(export_result["path"]).read_text(encoding="utf-8")
    assert "priority" in csv_content
    assert "critical" in csv_content


def test_dashboard_controller_generate_anomaly_report_mixed_severity(controller: DashboardController, tmp_path: Path):
    """Raport zawiera anomalie o różnym poziomie poważności."""
    session_id = controller.telemetry_logger.start_session(vehicle_name="Test Mixed Severity")

    # Różne poziomy anomali
    controller.telemetry_logger.log_sample(
        session_id,
        {
            "rpm": 6800,  # critical RPM
            "speed": 150,  # warning speed
            "coolant_temp": 120,  # critical coolant
            "voltage": 10.2,  # critical voltage
        },
    )

    result = controller.generate_anomaly_report(session_id=session_id)

    assert result["success"] is True
    report = result["report"]

    # Sprawdź czy są różne poziomy
    summary = report["summary"]
    assert summary["critical_count"] >= 1
    assert summary["warning_count"] >= 1


def test_dashboard_controller_anomaly_report_sorting(controller: DashboardController, tmp_path: Path):
    """Raport jest sortowany wg priority (critical > warning > info)."""
    session_id = controller.telemetry_logger.start_session(vehicle_name="Test Sorting")

    # Mieszanka anomalii
    controller.telemetry_logger.log_sample(
        session_id, {"rpm": 1500, "speed": 60, "coolant_temp": 90, "voltage": 14.2}
    )  # OK
    controller.telemetry_logger.log_sample(
        session_id, {"rpm": 1500, "speed": 60, "coolant_temp": 120, "voltage": 14.2}
    )  # critical
    controller.telemetry_logger.log_sample(
        session_id, {"rpm": 1500, "speed": 60, "coolant_temp": 90, "voltage": 11.5}
    )  # warning

    result = controller.generate_anomaly_report(session_id=session_id)
    anomalies = result["report"]["anomalies"]

    assert len(anomalies) >= 2

    # Pierwsza anomalia powinna mieć highest priority (najniższy numer)
    assert anomalies[0]["priority"] <= anomalies[-1]["priority"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
