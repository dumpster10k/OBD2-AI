from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional


@dataclass(frozen=True)
class PredictiveWarning:
    """Reprezentuje predykcyjne ostrzeżenie o potencjalnym problemie."""

    warning_type: str  # "dpf_soot" / "ltft1_drift"
    severity: str  # "info" / "warning" / "critical"
    message: str
    value: float
    threshold: float


class PredictiveAnalyzer:
    """Analizator predykcyjny wykrywający zanimnioność problemów (DPF soot, LTFT1 drift)."""

    def __init__(self):
        self.dpf_soot_warning_threshold = 40.0  # g - ostrzeżenie
        self.dpf_soot_critical_threshold = 60.0  # g - krytyczne
        self.ltft1_drift_threshold = 15.0  # % - drift od nominalnego
        self.ltft1_nominal = 0.0  # % - nominalna wartość

    def analyze_dpf_soot(self, soot_mass_g: Optional[float]) -> Optional[PredictiveWarning]:
        """Analizuje masę sadzy w DPF i generuje ostrzeżenie predykcyjne.

        Args:
            soot_mass_g: Masa sadzy w gramach (z PID 2010 VAG_SOOT_CALC)

        Returns:
            PredictiveWarning jeśli wykryto problem, None jeśli OK
        """
        if soot_mass_g is None:
            return None

        try:
            soot = float(soot_mass_g)
        except (TypeError, ValueError):
            return None

        # Sprawdź progi krytyczne i ostrzegawcze
        if soot >= self.dpf_soot_critical_threshold:
            return PredictiveWarning(
                warning_type="dpf_soot",
                severity="critical",
                message=f"KRYTYCZNE: Masa sadzy w DPF = {soot:.1f}g (próg krytyczny: {self.dpf_soot_critical_threshold:.0f}g). "
                f"Wymagana natychmiastowa regeneracja filtra lub wizyta w warsztacie!",
                value=soot,
                threshold=self.dpf_soot_critical_threshold,
            )

        if soot >= self.dpf_soot_warning_threshold:
            return PredictiveWarning(
                warning_type="dpf_soot",
                severity="warning",
                message=f"Ostrzeżenie: Masa sadzy w DPF = {soot:.1f}g (próg ostrzegawczy: {self.dpf_soot_warning_threshold:.0f}g). "
                f"Zalecana wczesna regeneracja lub dłuższa trasa autostradowa.",
                value=soot,
                threshold=self.dpf_soot_warning_threshold,
            )

        return None

    def analyze_ltft1_drift(
        self, ltft1_value: Optional[float], baseline_samples: Optional[list[float]] = None
    ) -> Optional[PredictiveWarning]:
        """Analizuje dryf długoterminowej korekty paliwa (LTFT1).

        LTFT1 > ±15% może wskazywać na problemy z:
        - Nieszczelnościami w układzie dolotowym
        - Uszkodzonym czujnikiem MAF
        - Problemami z wtryskiwaczami
        - Układem wydechowym

        Args:
            ltft1_value: Wartość LTFT1 w % (z PID 07)
            baseline_samples: Lista poprzednich wartości LTFT1 do porównania (opcjonalne)

        Returns:
            PredictiveWarning jeśli wykryto dryf, None jeśli OK
        """
        if ltft1_value is None:
            return None

        try:
            ltft1 = float(ltft1_value)
        except (TypeError, ValueError):
            return None

        # Sprawdź dryf względem nominalnego
        drift = abs(ltft1 - self.ltft1_nominal)

        if drift >= 25.0:
            return PredictiveWarning(
                warning_type="ltft1_drift",
                severity="critical",
                message=f"KRYTYCZNE: LTFT1 = {ltft1:+.1f}% (dryf {drift:.1f}% od nominalnego). "
                f"Poważny problem z układem paliwowym lub dolotowym. Wymagana diagnostyka!",
                value=ltft1,
                threshold=self.ltft1_drift_threshold,
            )

        if drift >= self.ltft1_drift_threshold:
            return PredictiveWarning(
                warning_type="ltft1_drift",
                severity="warning",
                message=f"Ostrzeżenie: LTFT1 = {ltft1:+.1f}% (dryf {drift:.1f}% od nominalnego). "
                f"Możliwe nieszczelności dolotu, uszkodzony MAF lub problem z wtryskiwaczami.",
                value=ltft1,
                threshold=self.ltft1_drift_threshold,
            )

        # Sprawdź trend jeśli są poprzednie próbki
        if baseline_samples and len(baseline_samples) >= 3:
            avg_baseline = sum(baseline_samples) / len(baseline_samples)
            trend_drift = ltft1 - avg_baseline

            if abs(trend_drift) >= 10.0:
                direction = "rośnie" if trend_drift > 0 else "spada"
                return PredictiveWarning(
                    warning_type="ltft1_drift",
                    severity="warning",
                    message=f"Ostrzeżenie: LTFT1 {direction} (trend: {trend_drift:+.1f}% od średniej {avg_baseline:+.1f}%). "
                    f"Monitoruj układ paliwowy - możliwy początek problemu.",
                    value=ltft1,
                    threshold=self.ltft1_drift_threshold,
                )

        return None

    def analyze_sample(
        self,
        sample: dict[str, Any],
        ltft1_history: Optional[list[float]] = None,
    ) -> list[PredictiveWarning]:
        """Analizuje próbkę telemetrii pod kątem ostrzeżeń predykcyjnych.

        Args:
            sample: Słownik z próbką telemetrii (może zawierać VAG_SOOT_CALC, LTFT1)
            ltft1_history: Lista poprzednich wartości LTFT1 do analizy trendu

        Returns:
            Lista wykrytych ostrzeżeń predykcyjnych (może być pusta)
        """
        warnings: list[PredictiveWarning] = []

        # Analiza DPF soot
        soot_mass = sample.get("VAG_SOOT_CALC") or sample.get("dpf_soot_mass")
        dpf_warning = self.analyze_dpf_soot(soot_mass)
        if dpf_warning:
            warnings.append(dpf_warning)

        # Analiza LTFT1 drift
        ltft1_value = sample.get("LTFT1") or sample.get("fuel_trim_bank1")
        ltft1_warning = self.analyze_ltft1_drift(ltft1_value, baseline_samples=ltft1_history)
        if ltft1_warning:
            warnings.append(ltft1_warning)

        return warnings

    def check_and_format_alerts(
        self,
        sample: dict[str, Any],
        ltft1_history: Optional[list[float]] = None,
    ) -> Optional[str]:
        """Sprawdza próbkę i zwraca sformatowany komunikat alertu (jeśli są ostrzeżenia).

        Args:
            sample: Próbka telemetrii
            ltft1_history: Historia LTFT1 do analizy trendu

        Returns:
            Sformatowany string z ostrzeżeniami lub None jeśli brak
        """
        warnings = self.analyze_sample(sample, ltft1_history=ltft1_history)

        if not warnings:
            return None

        # Posortuj wg severity (critical > warning > info)
        severity_order = {"critical": 0, "warning": 1, "info": 2}
        sorted_warnings = sorted(warnings, key=lambda w: severity_order.get(w.severity, 3))

        # Zwróć najwyższy severity alert
        top_warning = sorted_warnings[0]
        return top_warning.message
