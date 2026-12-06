import pytest

from services.predictive_analyzer import PredictiveAnalyzer


@pytest.fixture
def analyzer():
    return PredictiveAnalyzer()


def test_dpf_soot_none_value(analyzer: PredictiveAnalyzer):
    """Brak wartości sadzy -> brak ostrzeżenia."""
    result = analyzer.analyze_dpf_soot(None)
    assert result is None


def test_dpf_soot_normal_value(analyzer: PredictiveAnalyzer):
    """Normalna wartość sadzy (< 40g) -> brak ostrzeżenia."""
    result = analyzer.analyze_dpf_soot(25.0)
    assert result is None


def test_dpf_soot_warning_threshold(analyzer: PredictiveAnalyzer):
    """Wartość sadzy >= 40g -> ostrzeżenie warning."""
    result = analyzer.analyze_dpf_soot(45.0)

    assert result is not None
    assert result.warning_type == "dpf_soot"
    assert result.severity == "warning"
    assert "Ostrzeżenie" in result.message
    assert "40g" in result.message


def test_dpf_soot_critical_threshold(analyzer: PredictiveAnalyzer):
    """Wartość sadzy >= 60g -> ostrzeżenie critical."""
    result = analyzer.analyze_dpf_soot(65.0)

    assert result is not None
    assert result.warning_type == "dpf_soot"
    assert result.severity == "critical"
    assert "KRYTYCZNE" in result.message


def test_ltft1_normal_value(analyzer: PredictiveAnalyzer):
    """Normalna wartość LTFT1 (< 15% dryf) -> brak ostrzeżenia."""
    result = analyzer.analyze_ltft1_drift(5.0)
    assert result is None


def test_ltft1_warning_drift(analyzer: PredictiveAnalyzer):
    """LTFT1 >= 15% dryf -> ostrzeżenie warning."""
    result = analyzer.analyze_ltft1_drift(20.0)

    assert result is not None
    assert result.warning_type == "ltft1_drift"
    assert result.severity == "warning"
    assert "Ostrzeżenie" in result.message


def test_ltft1_critical_drift(analyzer: PredictiveAnalyzer):
    """LTFT1 >= 25% dryf -> ostrzeżenie critical."""
    result = analyzer.analyze_ltft1_drift(30.0)

    assert result is not None
    assert result.warning_type == "ltft1_drift"
    assert result.severity == "critical"
    assert "KRYTYCZNE" in result.message


def test_ltft1_negative_drift(analyzer: PredictiveAnalyzer):
    """Ujemny dryf LTFT1 (-20%) też generuje ostrzeżenie."""
    result = analyzer.analyze_ltft1_drift(-20.0)

    assert result is not None
    assert result.severity == "warning"


def test_ltft1_trend_analysis(analyzer: PredictiveAnalyzer):
    """Analiza trendu LTFT1 z historią próbek."""
    baseline = [5.0, 6.0, 7.0]  # Średnia ~6%
    current = 20.0  # Duży skok (+14% od średniej)

    result = analyzer.analyze_ltft1_drift(current, baseline_samples=baseline)

    # Powinno wykryć dryf >= 15% (względem nominalnego 0%)
    assert result is not None
    assert result.severity == "warning"


def test_analyze_sample_dpf_and_ltft1(analyzer: PredictiveAnalyzer):
    """Analiza próbki z obiema metrykami (DPF + LTFT1)."""
    sample = {
        "VAG_SOOT_CALC": 50.0,  # warning DPF
        "LTFT1": 18.0,  # warning LTFT1
    }

    warnings = analyzer.analyze_sample(sample)

    assert len(warnings) == 2
    types = {w.warning_type for w in warnings}
    assert "dpf_soot" in types
    assert "ltft1_drift" in types


def test_analyze_sample_only_dpf(analyzer: PredictiveAnalyzer):
    """Analiza próbki tylko z DPF."""
    sample = {"VAG_SOOT_CALC": 45.0}

    warnings = analyzer.analyze_sample(sample)

    assert len(warnings) == 1
    assert warnings[0].warning_type == "dpf_soot"


def test_analyze_sample_only_ltft1(analyzer: PredictiveAnalyzer):
    """Analiza próbki tylko z LTFT1."""
    sample = {"LTFT1": 25.0}

    warnings = analyzer.analyze_sample(sample)

    assert len(warnings) == 1
    assert warnings[0].warning_type == "ltft1_drift"


def test_analyze_sample_no_warnings(analyzer: PredictiveAnalyzer):
    """Analiza próbki bez anomalii."""
    sample = {
        "VAG_SOOT_CALC": 20.0,
        "LTFT1": 5.0,
    }

    warnings = analyzer.analyze_sample(sample)

    assert len(warnings) == 0


def test_check_and_format_alerts_critical_priority(analyzer: PredictiveAnalyzer):
    """Komunikat alertu ma najwyższy priority (critical > warning)."""
    sample = {
        "VAG_SOOT_CALC": 45.0,  # warning
        "LTFT1": 30.0,  # critical
    }

    alert = analyzer.check_and_format_alerts(sample)

    assert alert is not None
    assert "KRYTYCZNE" in alert  # LTFT1 critical powinien wygrać


def test_check_and_format_alerts_none(analyzer: PredictiveAnalyzer):
    """Brak anomalii -> None."""
    sample = {
        "VAG_SOOT_CALC": 20.0,
        "LTFT1": 5.0,
    }

    alert = analyzer.check_and_format_alerts(sample)

    assert alert is None


def test_invalid_numeric_values(analyzer: PredictiveAnalyzer):
    """Nieprawidłowe wartości liczbowe są ignorowane."""
    sample = {
        "VAG_SOOT_CALC": "invalid",
        "LTFT1": None,
    }

    warnings = analyzer.analyze_sample(sample)

    assert len(warnings) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
