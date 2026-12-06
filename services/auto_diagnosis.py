from __future__ import annotations

import logging
from typing import Any, Optional

logger = logging.getLogger(__name__)


class AutoDiagnosisManager:
    """Zarządza automatyczną diagnostyką w ruchu z TTS przy zmianie statusu DTC."""

    def __init__(self, obd_client, telemetry_logger, speech_service=None):
        self.obd = obd_client
        self.logger = telemetry_logger
        self.speech = speech_service  # Opcjonalny serwis TTS
        self.last_known_dtcs: set[str] = set()
        self.auto_scan_enabled: bool = False

    def start_auto_scan(self) -> None:
        """Rozpoczyna automatyczne skanowanie DTC w tle."""
        self.auto_scan_enabled = True
        logger.info("Auto-diagnosis: rozpoczęto automatyczne skanowanie DTC")

    def stop_auto_scan(self) -> None:
        """Zatrzymuje automatyczne skanowanie DTC."""
        self.auto_scan_enabled = False
        logger.info("Auto-diagnosis: zatrzymano automatyczne skanowanie DTC")

    def scan_and_detect_changes(self, session_id: Optional[str] = None) -> dict[str, Any]:
        """Skanuje DTC i wykrywa zmiany w stosunku do poprzedniego stanu.

        Returns:
            dict z kluczami: new_codes, cleared_codes, unchanged, alert_message
        """
        if not self.obd.is_connected():
            return {"new_codes": [], "cleared_codes": [], "unchanged": [], "alert_message": None}

        try:
            current_dtcs = [str(c[0] if isinstance(c, (list, tuple)) else c) for c in self.obd.get_dtc()]
        except Exception as e:
            logger.error("Błąd skanowania DTC: %s", e)
            return {"new_codes": [], "cleared_codes": [], "unchanged": [], "alert_message": None}

        current_set = set(current_dtcs)

        # Wykryj zmiany
        new_codes = current_set - self.last_known_dtcs
        cleared_codes = self.last_known_dtcs - current_set
        unchanged = current_set & self.last_known_dtcs

        # Zapisz do historii jeśli podano session_id
        if session_id and (new_codes or cleared_codes):
            changes = []
            if new_codes:
                changes.append(f"Nowe kody: {', '.join(sorted(new_codes))}")
            if cleared_codes:
                changes.append(f"Skasowane kody: {', '.join(sorted(cleared_codes))}")

            self.logger.log_audit_event(
                session_id=session_id,
                event_type="auto_diagnosis_scan",
                details="; ".join(changes),
                speed=0.0,  # Będziemy aktualizować z telemetrii
            )

        # Aktualizuj stan
        self.last_known_dtcs = current_set

        # Generuj alert jeśli są zmiany
        alert_message = None
        if new_codes:
            alert_message = f"Wykryto nowe kody błędów: {', '.join(sorted(new_codes))}"
        elif cleared_codes and session_id is None:  # Nie alertuj o skasowaniu podczas sesji
            alert_message = f"Kody błędów zniknęły: {', '.join(sorted(cleared_codes))}"

        return {
            "new_codes": sorted(new_codes),
            "cleared_codes": sorted(cleared_codes),
            "unchanged": sorted(unchanged),
            "alert_message": alert_message,
        }

    def speak_alert(self, message: str) -> bool:
        """Wypowiada alert przez TTS jeśli dostępny."""
        if not self.speech:
            logger.debug("Brak serwisu mowy - pomijam TTS")
            return False

        try:
            # Zależy od API SpeechService - może to być synthesize/speak/tts
            if hasattr(self.speech, "speak"):
                self.speech.speak(message)
            elif hasattr(self.speech, "synthesize"):
                audio = self.speech.synthesize(message)
                if audio and hasattr(self.speech, "play_audio"):
                    self.speech.play_audio(audio)
            return True
        except Exception as e:
            logger.error("Błąd TTS: %s", e)
            return False

    def get_status_summary(self) -> dict[str, Any]:
        """Zwraca podsumowanie statusu auto-diagnostyki."""
        return {
            "auto_scan_enabled": self.auto_scan_enabled,
            "known_dtcs_count": len(self.last_known_dtcs),
            "known_dtcs": sorted(self.last_known_dtcs),
        }
