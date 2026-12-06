from __future__ import annotations

import csv
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from services.telemetry_logger import TelemetryLogger
from services.telemetry_metrics import STANDARD_METRIC_THRESHOLDS


@dataclass(frozen=True)
class Anomaly:
    """Reprezentuje pojedynczą anomalię w telemetrii."""

    metric: str
    timestamp: str
    value: float
    status: str  # critical/warning/info
    priority: int  # 1-3 (1 = najwyższy priorytet)
    threshold: str  # opis progu


class AnomalyReportGenerator:
    """Generator raportów anomalii dla sesji telemetrii z rankingiem wg poważności."""

    def __init__(self, telemetry_logger: TelemetryLogger):
        self.logger = telemetry_logger

    def generate(self, session_id: str) -> dict[str, Any]:
        """Generuje pełny raport anomalii dla sesji.

        Returns:
            dict z kluczami: session_id, total_samples, anomalies (lista posortowana wg priority), summary
        """
        samples = self.logger.get_samples(session_id)
        if not samples:
            return {
                "session_id": session_id,
                "total_samples": 0,
                "anomalies": [],
                "summary": {"critical_count": 0, "warning_count": 0, "info_count": 0},
            }

        anomalies = self._analyze_samples(samples)
        sorted_anomalies = sorted(anomalies, key=lambda a: (a.priority, -a.value))  # malejąco wg priorytetu

        critical_count = sum(1 for a in sorted_anomalies if a.status == "critical")
        warning_count = sum(1 for a in sorted_anomalies if a.status == "warning")
        info_count = sum(1 for a in sorted_anomalies if a.status == "info")

        return {
            "session_id": session_id,
            "total_samples": len(samples),
            "anomalies": [asdict(a) for a in sorted_anomalies],
            "summary": {
                "critical_count": critical_count,
                "warning_count": warning_count,
                "info_count": info_count,
            },
        }

    def _analyze_samples(self, samples: list[dict[str, Any]]) -> list[Anomaly]:
        """Analizuje próbki i identyfikuje anomalie wg progów z STANDARD_METRIC_THRESHOLDS."""
        anomalies: list[Anomaly] = []

        for sample in samples:
            timestamp = sample.get("timestamp", "")

            # Sprawdzenie każdej metryki mającej progi
            for metric_key, thresholds in STANDARD_METRIC_THRESHOLDS.items():
                raw_value = sample.get(metric_key)
                if raw_value is None:
                    continue

                try:
                    value = float(raw_value)
                except (TypeError, ValueError):
                    continue

                status = thresholds.evaluate(value)
                if status == "optimal":
                    continue

                # Ustal priorytet na podstawie statusu
                priority_map = {"critical": 1, "warning": 2}
                priority = priority_map.get(status, 3)

                # Opis progu dla user-friendly komunikatu
                threshold_desc = self._describe_threshold(thresholds, value, status)

                anomalies.append(
                    Anomaly(
                        metric=thresholds.name,
                        timestamp=timestamp,
                        value=value,
                        status=status,
                        priority=priority,
                        threshold=threshold_desc,
                    )
                )

        return anomalies

    def _describe_threshold(self, thresholds: Any, value: float, status: str) -> str:
        """Generuje czytelny opis progu dla anomalii."""
        if thresholds.critical_high is not None and value >= thresholds.critical_high:
            return f">= {thresholds.critical_high}{thresholds.unit} (krytyczne)"
        if thresholds.critical_low is not None and value <= thresholds.critical_low:
            return f"<= {thresholds.critical_low}{thresholds.unit} (krytyczne)"
        if thresholds.warning_high is not None and value >= thresholds.warning_high:
            return f">= {thresholds.warning_high}{thresholds.unit} (ostrzeżenie)"
        if thresholds.warning_low is not None and value <= thresholds.warning_low:
            return f"<= {thresholds.warning_low}{thresholds.unit} (ostrzeżenie)"

        opt_min, opt_max = thresholds.optimal_range
        return f"Pozostało poza optymalnym ({opt_min}-{opt_max}{thresholds.unit})"

    def export_to_csv(self, report_data: dict[str, Any], output_path: str | Path) -> Path:
        """Eksportuje raport anomalii do pliku CSV."""
        out = Path(output_path)
        if out.parent and not out.parent.exists():
            out.parent.mkdir(parents=True, exist_ok=True)

        fieldnames = ["priority", "status", "metric", "timestamp", "value", "threshold"]

        with open(out, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for anomaly in report_data.get("anomalies", []):
                writer.writerow(anomaly)

        return out

    def generate_with_export(self, session_id: str, output_path: str | Path) -> tuple[dict[str, Any], Path]:
        """Generuje raport i eksportuje go do CSV w jednym kroku."""
        report = self.generate(session_id)
        csv_path = self.export_to_csv(report, output_path)
        return report, csv_path
