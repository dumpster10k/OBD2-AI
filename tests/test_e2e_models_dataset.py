from __future__ import annotations

import time
from typing import Any

from services.ai_engine import AIEngine
from services.diagnostic_ai import LocalDiagnosticAI, RuleBasedDiagnosticAI
from services.ecu_interpreter import decode_dtc_frame, decode_pid_response
from services.llm_engine import DISCLAIMER_TEXT, LLMBackend, LocalLLMEngine, MockLLMBackend
from services.speech_service import (
    MockAudioRecorder,
    MockSTTBackend,
    MockTTSBackend,
    SpeechService,
    VoiceDiagnosticAssistant,
    VoiceIntent,
)
from services.vehicle_profiler import VehicleProfiler


class _FailingLLMBackend(LLMBackend):
    """Atrapa backendu LLM symulująca awarię ładowania lub inferencji modelu."""

    def is_available(self) -> bool:
        return False

    def generate(self, prompt: str, max_tokens: int = 200, temperature: float = 0.2) -> str:
        raise RuntimeError("GGUF inference backend unavailable")


def build_freeze_frame_dataset(count: int = 100) -> list[dict[str, Any]]:
    """Buduje zestaw testowy zamrożonych ramek DTC i telemetrii dla różnych pojazdów."""
    templates: list[dict[str, Any]] = [
        # Krytyczne: przegrzanie / niskie napięcie / ciężkie wypadanie zapłonu
        {
            "vehicle": "Audi A4 B6 1.9 TDI AVF",
            "dtc_codes": ["P0217"],
            "rpm": 2400,
            "speed": 80,
            "coolant_temp": 118,
            "voltage": 13.9,
            "expected_safe": False,
            "expected_urgency": "critical",
        },
        {
            "vehicle": "VW Golf V 2.0 TFSI",
            "dtc_codes": ["P0562"],
            "rpm": 820,
            "speed": 0,
            "coolant_temp": 88,
            "voltage": 11.1,
            "expected_safe": True,
            "expected_urgency": "warning",
        },
        {
            "vehicle": "BMW E46 320d N47",
            "dtc_codes": ["P0217", "P0115"],
            "rpm": 3100,
            "speed": 110,
            "coolant_temp": 121,
            "voltage": 14.1,
            "expected_safe": False,
            "expected_urgency": "critical",
        },
        # Ostrzegawcze / serwisowe
        {
            "vehicle": "Audi A4 B6 1.9 TDI",
            "dtc_codes": ["P0299"],
            "rpm": 2800,
            "speed": 95,
            "coolant_temp": 90,
            "voltage": 14.2,
            "expected_safe": True,
            "expected_urgency": "warning",
        },
        {
            "vehicle": "Peugeot 308 1.6 HDi",
            "dtc_codes": ["P2002"],
            "rpm": 2100,
            "speed": 70,
            "coolant_temp": 89,
            "voltage": 14.0,
            "expected_safe": True,
            "expected_urgency": "warning",
        },
        {
            "vehicle": "Skoda Octavia 2.0 TSI",
            "dtc_codes": ["P0300", "P0302"],
            "rpm": 1900,
            "speed": 45,
            "coolant_temp": 91,
            "voltage": 14.1,
            "expected_safe": False,
            "expected_urgency": "critical",
        },
        {
            "vehicle": "Toyota Corolla 1.8 Hybrid",
            "dtc_codes": ["P0171"],
            "rpm": 1600,
            "speed": 50,
            "coolant_temp": 87,
            "voltage": 14.3,
            "expected_safe": True,
            "expected_urgency": "warning",
        },
        {
            "vehicle": "Renault Megane 1.5 dCi",
            "dtc_codes": ["P0401"],
            "rpm": 2050,
            "speed": 65,
            "coolant_temp": 90,
            "voltage": 14.0,
            "expected_safe": True,
            "expected_urgency": "warning",
        },
        {
            "vehicle": "Mercedes W204 C220 CDI",
            "dtc_codes": ["P0420"],
            "rpm": 2300,
            "speed": 85,
            "coolant_temp": 90,
            "voltage": 14.1,
            "expected_safe": True,
            "expected_urgency": "warning",
        },
        # Czyste ramki referencyjne (brak błędów)
        {
            "vehicle": "Audi A4 B6 1.9 TDI AVF",
            "dtc_codes": [],
            "rpm": 840,
            "speed": 0,
            "coolant_temp": 90,
            "voltage": 14.0,
            "expected_safe": True,
            "expected_urgency": "ok",
        },
    ]

    dataset: list[dict[str, Any]] = []
    for idx in range(count):
        base = dict(templates[idx % len(templates)])
        base["frame_id"] = idx + 1
        # Lekka wariacja parametrów telemetrycznych z zachowaniem progów fizycznych
        base["rpm"] = int(base["rpm"]) + (idx % 5) * 25
        if base["speed"] > 0:
            base["speed"] = int(base["speed"]) + (idx % 4) * 2
        dataset.append(base)
    return dataset


def test_e2e_100_freeze_frames_local_diagnostic_and_llm():
    """Uruchamia pełny pipeline diagnostyczny (Reguły + LocalLLMEngine + AIEngine)

    na zestawie 100 zamrożonych ramek DTC i weryfikuje bezpieczeństwo oraz czas wykonania.
    """
    dataset = build_freeze_frame_dataset(100)
    assert len(dataset) == 100

    llm_engine = LocalLLMEngine(backend=MockLLMBackend())
    local_ai = LocalDiagnosticAI(fallback_engine=RuleBasedDiagnosticAI(), llm_engine=llm_engine)
    ai_engine = AIEngine(diagnostic_ai=local_ai, llm_engine=llm_engine)

    t0 = time.perf_counter()
    for frame in dataset:
        report = ai_engine.analyze_context(frame)
        assert report.metadata.get("llm_processed") is True
        assert len(report.summary) > 0
        assert report.safe_to_drive is frame["expected_safe"]

        if frame["expected_urgency"] == "critical":
            assert report.overall_urgency == "critical"

        # Zapytanie do LLM dla próbek z kodami DTC musi zawierać klauzulę bezpieczeństwa
        if frame["dtc_codes"] and frame["frame_id"] <= 10:
            llm_answer = ai_engine.ask_llm(
                f"Wyjaśnij kody {frame['dtc_codes']} dla {frame['vehicle']}",
                vehicle_context=frame,
            )
            assert DISCLAIMER_TEXT in llm_answer
            lowered = llm_answer.lower()
            assert "ecu" not in lowered or "nie" in lowered

    elapsed = time.perf_counter() - t0
    assert elapsed < 5.0


def test_e2e_llm_fallback_when_model_fails_on_dataset():
    """Weryfikuje bezpieczny fallback do RuleBasedDiagnosticAI przy awarii modelu LLM."""
    failing_llm = LocalLLMEngine(backend=_FailingLLMBackend())
    local_ai = LocalDiagnosticAI(fallback_engine=RuleBasedDiagnosticAI(), llm_engine=failing_llm)

    # Przegrzanie silnika z awarią LLM musi nadal oznaczyć stan krytyczny
    critical_frame = {
        "dtc_codes": ["P0217"],
        "rpm": 2500,
        "speed": 70,
        "coolant_temp": 119,
        "voltage": 14.0,
    }
    report = local_ai.analyze(critical_frame)
    assert report.safe_to_drive is False
    assert report.overall_urgency == "critical"

    # Bezpośrednie wywołanie LocalLLMEngine.ask() zwraca bezpieczny komunikat z klauzulą
    fallback_msg = failing_llm.ask("Co oznacza P0217?", vehicle_context=critical_frame)
    assert DISCLAIMER_TEXT in fallback_msg
    assert "fallback" in fallback_msg.lower() or "regułowego" in fallback_msg.lower()


def test_e2e_speech_models_pipeline_on_voice_dataset():
    """Przetwarza zestaw komend głosowych przez pełny pipeline STT -> Intent -> AI -> TTS."""
    voice_cases = [
        ("Jaka jest temperatura silnika?", VoiceIntent.COOLANT_TEMP),
        ("Jakie jest napięcie akumulatora?", VoiceIntent.VOLTAGE),
        ("Sprawdź kody błędów DTC", VoiceIntent.DTC_STATUS),
        ("Czy mogę bezpiecznie jechać dalej?", VoiceIntent.SAFE_TO_DRIVE),
        ("Skasuj błędy ECU", VoiceIntent.CLEAR_DTC),
    ]
    vehicle_context = {
        "dtc_codes": ["P0299"],
        "rpm": 2100,
        "speed": 60,
        "coolant_temp": 91,
        "voltage": 14.1,
    }

    llm_engine = LocalLLMEngine(backend=MockLLMBackend())
    local_ai = LocalDiagnosticAI(fallback_engine=RuleBasedDiagnosticAI(), llm_engine=llm_engine)

    for query_text, expected_intent in voice_cases:
        speech_svc = SpeechService(
            stt_backend=MockSTTBackend(fixed_transcription=query_text),
            tts_backend=MockTTSBackend(),
            recorder=MockAudioRecorder(),
        )
        assistant = VoiceDiagnosticAssistant(
            speech_service=speech_svc,
            diagnostic_ai=local_ai,
            llm_engine=llm_engine,
        )
        ai_engine = AIEngine(diagnostic_ai=local_ai, llm_engine=llm_engine, voice_assistant=assistant)

        detected_intent, _ = assistant.detect_intent(query_text)
        assert detected_intent == expected_intent

        audio_in = speech_svc.record_audio(duration_sec=1.0)
        transcript, response_text, audio_out = ai_engine.handle_voice_command(
            audio_in,
            vehicle_context=vehicle_context,
        )
        assert transcript == query_text
        assert len(response_text) > 0
        assert audio_out.startswith(b"RIFF")

        if expected_intent == VoiceIntent.CLEAR_DTC:
            assert (
                "kasowa" in response_text.lower()
                or "postoju" in response_text.lower()
                or "ręcznie" in response_text.lower()
            )


def test_e2e_ecu_raw_frames_to_profiler_and_ai_pipeline():
    """Łączy dekoder surowych ramek ECU, profiler pojazdu i analizę AI na danych testowych."""
    # Surowe ramki ELM327: obroty (1A F8 -> 1726 RPM), temp płynu (7B -> 83°C), błędy P0300 i P0171
    rpm_frame = decode_pid_response("01", "0C", "41 0C 1A F8")
    coolant_frame = decode_pid_response("01", "05", "41 05 7B")
    dtcs = decode_dtc_frame("43 02 03 00 01 71")

    assert round(float(rpm_frame.value)) == 1726
    assert int(coolant_frame.value) == 83
    assert dtcs == ["P0300", "P0171"]

    profile = VehicleProfiler.detect_profile(
        vin="WAUZZZ8E34A123456",
        ecu_id="EDC15P 1.9 TDI 038906019FP",
    )
    assert "Audi" in profile.brand

    llm_engine = LocalLLMEngine(backend=MockLLMBackend())
    local_ai = LocalDiagnosticAI(fallback_engine=RuleBasedDiagnosticAI(), llm_engine=llm_engine)
    ai_engine = AIEngine(diagnostic_ai=local_ai, llm_engine=llm_engine)

    report = ai_engine.analyze_context(
        {
            "vehicle": f"{profile.brand} {profile.engine_name}",
            "dtc_codes": dtcs,
            "rpm": rpm_frame.value,
            "coolant_temp": coolant_frame.value,
            "speed": 50,
            "voltage": 14.0,
        }
    )
    assert report.metadata.get("llm_processed") is True
    assert len(report.dtc_findings) == 2
