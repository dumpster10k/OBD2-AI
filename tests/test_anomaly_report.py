from pathlib import Path

import pytest

from services.anomaly_report import AnomalyReportGenerator
from services.telemetry_logger import TelemetryLogger


@pytest.fixture
def logger(tmp_path: Path):
    return TelemetryLogger(db_path=tmp_path / "test_telemetry.db")


def test_anomaly_report_empty_session(logger: TelemetryLogger, tmp_path: Path):
    """Raport dla sesji bez próbek zwraca pustą strukturę."""
    session_id = logger.start_session(vehicle_name="Test Pojazd")
    generator = AnomalyReportGenerator(telemetry_logger=logger)

    report = generator.generate(session_id)

    assert report["session_id"] == session_id
    assert report["total_samples"] == 0
    assert report["anomalies"] == []
    assert report["summary"]["critical_count"] == 0


def test_anomaly_report_normal_samples(logger: TelemetryLogger, tmp_path: Path):
    """Raport dla sesji z normalnymi wartościami - brak anomalii."""
    session_id = logger.start_session(vehicle_name="Test Pojazd")

    # Dodaj próbki w optymalnym zakresie
    for i in range(10):
        logger.log_sample(
            session_id,
            {
                "rpm": 1500.0 + i * 50,
                "speed": 60.0 + i * 2,
                "coolant_temp": 90.0,
                "voltage": 14.2,
            },
        )

    generator = AnomalyReportGenerator(telemetry_logger=logger)
    report = generator.generate(session_id)

    assert report["total_samples"] == 10
    # Wszystkie próbki w optymalnym zakresie - brak anomalii
    assert len(report["anomalies"]) == 0
    assert report["summary"]["critical_count"] == 0


def test_anomaly_report_critical_anomaly(logger: TelemetryLogger, tmp_path: Path):
    """Raport identyfikuje anomalię krytyczną (np. przegrzanie)."""
    session_id = logger.start_session(vehicle_name="Test Pojazd")

    # Normalna próbka
    logger.log_sample(session_id, {"rpm": 1500, "speed": 60, "coolant_temp": 90, "voltage": 14.2})
    # Krytyczna próbka - przegrzanie (> 115°C)
    logger.log_sample(session_id, {"rpm": 3000, "speed": 80, "coolant_temp": 118, "voltage": 14.2})

    generator = AnomalyReportGenerator(telemetry_logger=logger)
    report = generator.generate(session_id)

    assert report["total_samples"] == 2
    assert len(report["anomalies"]) >= 1

    # Znajdź anomalię krytyczną dla temperatury
    critical_anomalies = [a for a in report["anomalies"] if a["status"] == "critical"]
    assert len(critical_anomalies) >= 1
    coolant_critical = [a for a in critical_anomalies if "Temperatura" in a["metric"]]
    assert len(coolant_critical) >= 1
    assert coolant_critical[0]["value"] == 118.0


def test_anomaly_report_warning_anomaly(logger: TelemetryLogger, tmp_path: Path):
    """Raport identyfikuje anomalię ostrzegawczą (np. niskie napięcie)."""
    session_id = logger.start_session(vehicle_name="Test Pojazd")

    # Normalna próbka
    logger.log_sample(session_id, {"rpm": 1500, "speed": 60, "coolant_temp": 90, "voltage": 14.2})
    # Ostrzegawcza próbka - niskie napięcie (< 11.8V)
    logger.log_sample(session_id, {"rpm": 2000, "speed": 50, "coolant_temp": 88, "voltage": 11.5})

    generator = AnomalyReportGenerator(telemetry_logger=logger)
    report = generator.generate(session_id)

    assert report["total_samples"] == 2
    # Znajdź anomalię ostrzegawczą dla napięcia
    warning_anomalies = [a for a in report["anomalies"] if a["status"] == "warning"]
    voltage_warning = [a for a in warning_anomalies if "Napięcie" in a["metric"]]
    assert len(voltage_warning) >= 1


def test_anomaly_report_ranking(logger: TelemetryLogger, tmp_path: Path):
    """Raport sortuje anomalie wg priority (critical > warning > info)."""
    session_id = logger.start_session(vehicle_name="Test Pojazd")

    # Mieszanka anomalii
    logger.log_sample(session_id, {"rpm": 1500, "speed": 60, "coolant_temp": 90, "voltage": 14.2})  # OK
    logger.log_sample(session_id, {"rpm": 1500, "speed": 60, "coolant_temp": 118, "voltage": 14.2})  # critical
    logger.log_sample(session_id, {"rpm": 1500, "speed": 60, "coolant_temp": 90, "voltage": 11.5})  # warning
    logger.log_sample(session_id, {"rpm": 4000, "speed": 60, "coolant_temp": 90, "voltage": 14.2})  # warning (RPM)

    generator = AnomalyReportGenerator(telemetry_logger=logger)
    report = generator.generate(session_id)

    anomalies = report["anomalies"]
    assert len(anomalies) >= 3

    # Pierwsza anomalia powinna mieć priority=1 (critical)
    assert anomalies[0]["priority"] == 1
    assert anomalies[0]["status"] == "critical"

    # Sprawdź czy są anomalie warning
    warning_count = sum(1 for a in anomalies if a["priority"] == 2)
    assert warning_count >= 2


def test_anomaly_report_csv_export(logger: TelemetryLogger, tmp_path: Path):
    """Eksport raportu do CSV działa poprawnie."""
    session_id = logger.start_session(vehicle_name="Test Pojazd")

    # Dodaj anomalię krytyczną
    logger.log_sample(session_id, {"rpm": 1500, "speed": 60, "coolant_temp": 90, "voltage": 14.2})
    logger.log_sample(session_id, {"rpm": 3000, "speed": 80, "coolant_temp": 120, "voltage": 14.2})

    generator = AnomalyReportGenerator(telemetry_logger=logger)
    csv_path = tmp_path / "anomaly_report.csv"

    report, path = generator.generate_with_export(session_id, output_path=csv_path)

    assert path.exists()
    assert report["total_samples"] == 2
    assert len(report["anomalies"]) >= 1

    # Sprawdź zawartość CSV
    csv_content = path.read_text(encoding="utf-8")
    assert "priority" in csv_content
    assert "critical" in csv_content


def test_anomaly_report_mixed_metrics(logger: TelemetryLogger, tmp_path: Path):
    """Raport obsługuje wiele metryk jednocześnie."""
    session_id = logger.start_session(vehicle_name="Test Pojazd")

    # Różne anomalie w jednej próbce
    logger.log_sample(
        session_id,
        {
            "rpm": 6800,  # critical (> 6500)
            "speed": 150,  # warning (> 141)
            "coolant_temp": 92,  # OK
            "voltage": 10.2,  # critical (< 10.5)
        },
    )

    generator = AnomalyReportGenerator(telemetry_logger=logger)
    report = generator.generate(session_id)

    anomalies = report["anomalies"]
    assert len(anomalies) >= 3

    # Sprawdź czy są różne statusy
    statuses = {a["status"] for a in anomalies}
    assert "critical" in statuses
    assert "warning" in statuses


def test_anomaly_report_timestamps(logger: TelemetryLogger, tmp_path: Path):
    """Raport zawiera timestamps anomalii."""
    session_id = logger.start_session(vehicle_name="Test Pojazd")

    logger.log_sample(session_id, {"rpm": 1500, "speed": 60, "coolant_temp": 120, "voltage": 14.2})

    generator = AnomalyReportGenerator(telemetry_logger=logger)
    report = generator.generate(session_id)

    anomalies = report["anomalies"]
    assert len(anomalies) >= 1
    assert "timestamp" in anomalies[0]
    assert len(anomalies[0]["timestamp"]) > 0  # Niepusty timestamp


def test_anomaly_report_threshold_descriptions(logger: TelemetryLogger, tmp_path: Path):
    """Raport zawiera czytelne opisy progów."""
    session_id = logger.start_session(vehicle_name="Test Pojazd")

    logger.log_sample(session_id, {"rpm": 1500, "speed": 60, "coolant_temp": 120, "voltage": 14.2})

    generator = AnomalyReportGenerator(telemetry_logger=logger)
    report = generator.generate(session_id)

    anomalies = report["anomalies"]
    coolant_anomaly = [a for a in anomalies if "Temperatura" in a["metric"]]
    assert len(coolant_anomaly) >= 1

    # Opis progu powinien zawierać informację o krytyczności
    threshold_desc = coolant_anomaly[0]["threshold"]
    assert "115" in threshold_desc or "krytyczne" in threshold_desc.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
