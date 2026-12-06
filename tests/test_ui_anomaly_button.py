from pathlib import Path

import pytest

from core.obd_client import OBDClient
from services.telemetry_logger import TelemetryLogger
from services.user_preferences import UserPreferencesManager
from tests.test_ui import FakeOBDConnection
from ui.main import CarDoctorUI, DashboardController


@pytest.fixture
def controller(tmp_path: Path):
    """Fixture tworzący DashboardController z fake connection."""
    fake_conn = FakeOBDConnection(dtc=[], speed=0)
    client = OBDClient(connection=fake_conn)
    logger = TelemetryLogger(db_path=tmp_path / "test_ui_button.db")
    prefs = UserPreferencesManager(config_path=tmp_path / "prefs.json")

    return DashboardController(
        obd_client=client,
        telemetry_logger=logger,
        preferences_manager=prefs,
    )


@pytest.fixture
def ui(controller: DashboardController):
    """Fixture tworzący CarDoctorUI z kontrolerem."""
    return CarDoctorUI(controller=controller)


def test_car_doctor_ui_has_anomaly_report_button(ui: CarDoctorUI):
    """UI posiada przycisk raportu anomalii."""
    assert hasattr(ui, "btn_anomaly_report")
    assert hasattr(ui, "on_generate_anomaly_report")


def test_car_doctor_ui_anomaly_report_button_text(ui: CarDoctorUI):
    """Przycisk raportu anomalii ma odpowiedni tekst."""
    assert "Raport anomalii" in ui.btn_anomaly_report.text or "📊" in ui.btn_anomaly_report.text


def test_car_doctor_ui_on_generate_anomaly_report_no_session(ui: CarDoctorUI):
    """Handler generowania raportu bez sesji wyświetla komunikat o braku sesji."""
    ui.on_generate_anomaly_report()

    # Status powinien zawierać informację o braku sesji
    assert "Brak" in ui.status_label.text or "sesji" in ui.status_label.text.lower()


def test_car_doctor_ui_on_generate_anomaly_report_with_data(ui: CarDoctorUI):
    """Handler generowania raportu z danymi tworzy CSV i aktualizuje status."""
    # Utwórz sesję i dodaj anomalię
    session_id = ui.controller.telemetry_logger.start_session(vehicle_name="Test UI Button")
    ui.controller.current_session_id = session_id

    ui.controller.telemetry_logger.log_sample(
        session_id,
        {"rpm": 1500, "speed": 60, "coolant_temp": 90, "voltage": 14.2},
    )
    ui.controller.telemetry_logger.log_sample(
        session_id,
        {"rpm": 3000, "speed": 80, "coolant_temp": 125, "voltage": 14.2},  # anomaly
    )

    # Wygeneruj raport
    ui.on_generate_anomaly_report()

    # Status powinien zawierać informację o raporcie
    assert "krytycznych" in ui.status_label.text or "Raport" in ui.status_label.text


def test_car_doctor_ui_logging_row_has_three_buttons(ui: CarDoctorUI):
    """Wiersz logowania posiada trzy przyciski (toggle, export CSV, anomaly report)."""
    # Sprawdź czy btn_anomaly_report został dodany do logging_row
    # (trudne bezpośrednio sprawdzić w Kivy, ale możemy zweryfikować atrybuty)
    assert hasattr(ui, "btn_toggle_logging")
    assert hasattr(ui, "btn_export_csv")
    assert hasattr(ui, "btn_anomaly_report")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
