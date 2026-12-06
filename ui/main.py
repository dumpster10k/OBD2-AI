from __future__ import annotations

import logging
import math
import sys
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any, Optional

# Zapewnienie dostępności modułów nadrzędnych (core, services)
project_root = str(Path(__file__).resolve().parent.parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)


class WidgetStub:
    """Uniwersalna atrapa widżetów Kivy dla środowisk CI / headless / fallback."""

    def __init__(self, *args, **kwargs):
        self.children: list[Any] = []
        self.text: str = kwargs.get("text", "")
        self.color: list[float] = kwargs.get("color", [1.0, 1.0, 1.0, 1.0])
        self.size_hint_y = kwargs.get("size_hint_y", 1)
        self.size_hint_x = kwargs.get("size_hint_x", 1)
        self.height = kwargs.get("height", 100)
        self.width = kwargs.get("width", 100)
        self.pos = (0, 0)
        self.size = (100, 100)
        self.center_x = 50
        self.center_y = 50
        for k, v in kwargs.items():
            setattr(self, k, v)

    def add_widget(self, widget: Any, *args, **kwargs) -> None:
        self.children.append(widget)

    def remove_widget(self, widget: Any, *args, **kwargs) -> None:
        if widget in self.children:
            self.children.remove(widget)

    def clear_widgets(self, *args, **kwargs) -> None:
        self.children.clear()

    def bind(self, **kwargs) -> None:
        pass

    def fbind(self, *args, **kwargs) -> None:
        pass

    def unbind(self, *args, **kwargs) -> None:
        pass

    def funbind(self, *args, **kwargs) -> None:
        pass

    def setter(self, name: str) -> Any:
        def _setter(val: Any) -> None:
            setattr(self, name, val)

        return _setter


try:
    from kivy.app import App
    from kivy.core.text import LabelBase
    from kivy.core.window import Window
    from kivy.graphics import Color, Line, Rectangle, RoundedRectangle
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.button import Button
    from kivy.uix.gridlayout import GridLayout
    from kivy.uix.label import Label
    from kivy.uix.progressbar import ProgressBar
    from kivy.uix.scrollview import ScrollView
    from kivy.uix.textinput import TextInput
    from kivy.uix.widget import Widget

    _dejavu_regular = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    _dejavu_bold = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    if _dejavu_regular.exists():
        LabelBase.register(
            name="Roboto",
            fn_regular=str(_dejavu_regular),
            fn_bold=str(_dejavu_bold) if _dejavu_bold.exists() else str(_dejavu_regular),
        )

    _material_icons_path = Path(project_root) / "assets" / "fonts" / "MaterialIcons-Regular.ttf"
    MATERIAL_ICONS_AVAILABLE = _material_icons_path.exists()
    if MATERIAL_ICONS_AVAILABLE:
        LabelBase.register(name="MaterialIcons", fn_regular=str(_material_icons_path))

    KIVY_AVAILABLE = True
except ImportError:
    KIVY_AVAILABLE = False
    MATERIAL_ICONS_AVAILABLE = False

    class App:
        def build(self) -> Any:
            return None

        def run(self) -> None:
            pass

    class Widget(WidgetStub):
        pass

    class BoxLayout(WidgetStub):
        pass

    class GridLayout(WidgetStub):
        pass

    class Button(WidgetStub):
        pass

    class Label(WidgetStub):
        pass

    class ProgressBar(WidgetStub):
        value = 0
        max = 100

    class ScrollView(WidgetStub):
        pass

    class TextInput(WidgetStub):
        pass


from core.obd_client import OBDClient
from services.actuator_testing import (
    ActuatorCatalog,
    ActuatorTestCategory,
    ActuatorTestDefinition,
    ActuatorTestResult,
    ActuatorTestRunner,
)
from services.agent_advisor import AgentAdvisor
from services.ai_engine import AIEngine
from services.auto_diagnosis import AutoDiagnosisManager
from services.diagnostic_ai import DiagnosisReport
from services.diagnostic_knowledge_base import (
    DiagnosticKnowledgeBase,
    DiagnosticLookupResult,
    DiagnosticProcedure,
)
from services.llm_engine import (
    DISCLAIMER_TEXT,
    RECOMMENDED_LLM_MODELS,
    LLMModelSpec,
    LMStudioBackend,
)
from services.model_downloader import (
    HUGGINGFACE_MODEL_REGISTRY,
    ModelDownloader,
)
from services.predictive_analyzer import PredictiveAnalyzer
from services.sensor_manager import SensorManager
from services.speech_service import (
    RECOMMENDED_SPEECH_MODELS,
    PiperTTSBackend,
    SpeechModelSpec,
    play_wav_bytes_async,
)
from services.telemetry_harvester import TelemetryHarvester
from services.telemetry_logger import TelemetryLogger
from services.telemetry_metrics import (
    STANDARD_METRIC_THRESHOLDS,
    calculate_series_stats,
    evaluate_metric_status,
    value_to_gauge_angle,
)
from services.user_preferences import AgentAnalysisMode, UserPreferencesManager
from services.vehicle_profiler import VehicleProfile, VehicleProfiler

# Ikony Material Icons (codepointy z assets/fonts/MaterialIcons-Regular.ttf)
ICON_CAR = "\ue531"
ICON_SPEED = "\ue9e4"
ICON_SENSORS = "\ue51e"
ICON_CHARTS = "\ue6e1"
ICON_WARNING = "\ue002"
ICON_SETTINGS = "\ue8b8"
ICON_TUNE = "\ue429"
ICON_MIC = "\ue029"
ICON_MIC_OFF = "\ue02b"
ICON_BLUETOOTH = "\ue1a7"
ICON_BATTERY = "\ue1a3"
ICON_REFRESH = "\ue5d5"
ICON_RECORD = "\ue061"
ICON_DELETE = "\ue872"
ICON_AI = "\uf06c"
ICON_BUILD = "\ue869"


def icon_text(codepoint: str, text: str) -> str:
    """Zwraca etykietę z ikoną MaterialIcons w formacie Kivy markup."""
    if MATERIAL_ICONS_AVAILABLE:
        return f"[font=MaterialIcons]{codepoint}[/font] {text}"
    return text


logger = logging.getLogger(__name__)

# Paleta kolorów — motyw Dark Cyber Automotive
COLOR_BG = (0.06, 0.09, 0.16, 1.0)  # Głęboki grafit tła #0F172A
COLOR_CARD = (0.12, 0.16, 0.24, 1.0)  # Karty powierzchniowe #1E293B
COLOR_CARD_BORDER = (0.20, 0.25, 0.35, 1.0)  # Ramki kart #334155
COLOR_PRIMARY = (0.01, 0.52, 0.78, 1.0)  # Akcent główny (Cyan/Blue #0284C7)
COLOR_SUCCESS = (0.06, 0.72, 0.51, 1.0)  # Sukces / Bezpieczny (Emerald #10B981)
COLOR_WARNING = (0.96, 0.62, 0.14, 1.0)  # Ostrzeżenie (Amber #F59E0B)
COLOR_DANGER = (0.88, 0.11, 0.28, 1.0)  # Krytyczny / Kasowanie (Rose #E11D48)
COLOR_VOICE = (0.49, 0.23, 0.93, 1.0)  # Asystent mowy (Violet #7C3AED)
COLOR_TEXT_MUTED = (0.58, 0.64, 0.72, 1.0)  # Tekst pomocniczy #94A3B8

# Design tokens dotykowe (minimalny cel dotyczący: iOS 44pt / Android 48dp)
TOUCH_TARGET_MIN = 44  # dp/pt — minimalna wysokość elementu interaktywnego
TOUCH_SPACING_MIN = 8  # px — minimalny odstęp między celami dotykowymi (rytm 4/8dp)

# Profile połączeń z adapterem OBD (Mobile Bluetooth vs Laptop USB / Bluetooth)
CONNECTION_PROFILES: dict[str, dict[str, Any]] = {
    "mobile_bt": {
        "name": "■ Mobile Bluetooth (Android / iOS)",
        "type": "bluetooth",
        "port": "OBDII",
        "baudrate": 38400,
        "description": "Bezprzewodowy profil Bluetooth SPP dla smartfonów i tabletów.",
    },
    "laptop_usb_linux": {
        "name": "■ Laptop USB (Linux / macOS)",
        "type": "usb",
        "port": "/dev/ttyUSB0",
        "baudrate": 115200,
        "description": "Przewodowy port szeregowy USB FTDI/CH340 dla systemów Linux.",
    },
    "laptop_usb_win": {
        "name": "■ Laptop USB (Windows COM)",
        "type": "usb",
        "port": "COM3",
        "baudrate": 38400,
        "description": "Wirtualny port COM adaptera USB ELM327 pod Windows.",
    },
    "laptop_bt": {
        "name": "■ Laptop Bluetooth (RFCOMM)",
        "type": "bluetooth",
        "port": "/dev/rfcomm0",
        "baudrate": 38400,
        "description": "Powiązany port Bluetooth RFCOMM na komputerze przenośnym.",
    },
    "auto": {
        "name": "◎ Automatyczne wykrywanie",
        "type": "auto",
        "port": "",
        "baudrate": 0,
        "description": "Automatyczne skanowanie wszystkich portów USB i Bluetooth.",
    },
}

# Predefiniowane realistyczne scenariusze symulacji awarii
SIMULATION_SCENARIOS: dict[str, dict[str, Any]] = {
    "clean": {
        "name": "Normalna praca (Brak usterek)",
        "dtc": [],
        "telemetry": {"rpm": 850, "speed": 0, "coolant_temp": 89, "voltage": 14.2},
    },
    "misfire": {
        "name": "Wypadanie zapłonów (P0300, P0301)",
        "dtc": [
            ("P0300", "Losowe wypadanie zapłonów"),
            ("P0301", "Wypadanie zapłonu cylinder 1"),
        ],
        "telemetry": {"rpm": 2800, "speed": 65, "coolant_temp": 93, "voltage": 13.9},
    },
    "overheat": {
        "name": "Przegrzanie silnika (Krytyczne P0217)",
        "dtc": [("P0217", "Stan przegrzania płynu chłodzącego silnika")],
        "telemetry": {"rpm": 2200, "speed": 40, "coolant_temp": 119, "voltage": 13.4},
    },
    "lean_mix": {
        "name": "Uboga mieszanka / MAF (P0171, P0101)",
        "dtc": [
            ("P0171", "System Too Lean Bank 1"),
            ("P0101", "Mass Air Flow Sensor Range/Performance"),
        ],
        "telemetry": {"rpm": 1950, "speed": 55, "coolant_temp": 88, "voltage": 14.0},
    },
    "low_voltage": {
        "name": "Niskie napięcie akumulatora (P0562)",
        "dtc": [("P0562", "System Voltage Low")],
        "telemetry": {"rpm": 0, "speed": 0, "coolant_temp": 65, "voltage": 11.1},
    },
}


class StyledCard(BoxLayout):
    """Elegancka karta z zaokrąglonymi rogami i obramowaniem."""

    def __init__(
        self,
        bg_color: tuple[float, float, float, float] = COLOR_CARD,
        border_color: tuple[float, float, float, float] = COLOR_CARD_BORDER,
        radius: float = 12.0,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.bg_color = bg_color
        self.border_color = border_color
        self.radius = radius

        if KIVY_AVAILABLE:
            with self.canvas.before:
                self._bg_col = Color(*self.bg_color)
                self._bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self.radius])
                if self.border_color:
                    self._line_col = Color(*self.border_color)
                    self._line_rect = Line(
                        rounded_rectangle=(
                            self.x,
                            self.y,
                            self.width,
                            self.height,
                            self.radius,
                        ),
                        width=1.1,
                    )
            self.bind(pos=self._update_geometry, size=self._update_geometry)

    def _update_geometry(self, *args) -> None:
        if hasattr(self, "_bg_rect"):
            self._bg_rect.pos = self.pos
            self._bg_rect.size = self.size
        if hasattr(self, "_line_rect"):
            self._line_rect.rounded_rectangle = (
                self.x,
                self.y,
                self.width,
                self.height,
                self.radius,
            )

    def set_border_color(self, color: tuple[float, float, float, float]) -> None:
        if KIVY_AVAILABLE and hasattr(self, "_line_col"):
            self._line_col.rgba = color


class TelemetryChart(StyledCard):
    """Wykres trendu wybranego parametru telemetrycznego z historią próbkowania."""

    def __init__(self, **kwargs):
        super().__init__(
            orientation="vertical",
            size_hint_y=None,
            height=230,
            padding=[14, 12, 14, 12],
            spacing=8,
            **kwargs,
        )
        self.current_metric = "rpm"
        self.history: list[float] = [0.0]

        # 1. Pasek nagłówka z przełącznikiem metryk (cele dotykowe >= 44pt/48dp, rytm 4/8dp)
        header_box = BoxLayout(size_hint_y=None, height=TOUCH_TARGET_MIN, spacing=TOUCH_SPACING_MIN)
        self.chart_title = Label(
            text="▲ WYKRES TELEMETRII (OBROTY - RPM)",
            font_size="13sp",
            bold=True,
            color=COLOR_TEXT_MUTED,
            size_hint_x=0.45,
            halign="left",
            valign="middle",
        )
        header_box.add_widget(self.chart_title)

        self.btn_rpm = Button(
            text="RPM",
            font_size="12sp",
            bold=True,
            size_hint_x=0.13,
            size_hint_y=None,
            height=TOUCH_TARGET_MIN,
            background_normal="",
            background_color=COLOR_PRIMARY,
        )
        self.btn_rpm.bind(on_press=lambda _b: self.set_metric("rpm"))
        header_box.add_widget(self.btn_rpm)

        self.btn_speed = Button(
            text="KM/H",
            font_size="12sp",
            bold=True,
            size_hint_x=0.14,
            size_hint_y=None,
            height=TOUCH_TARGET_MIN,
            background_normal="",
            background_color=(0.18, 0.22, 0.30, 1.0),
        )
        self.btn_speed.bind(on_press=lambda _b: self.set_metric("speed"))
        header_box.add_widget(self.btn_speed)

        self.btn_temp = Button(
            text="TEMP",
            font_size="12sp",
            bold=True,
            size_hint_x=0.14,
            size_hint_y=None,
            height=TOUCH_TARGET_MIN,
            background_normal="",
            background_color=(0.18, 0.22, 0.30, 1.0),
        )
        self.btn_temp.bind(on_press=lambda _b: self.set_metric("coolant_temp"))
        header_box.add_widget(self.btn_temp)

        self.btn_volt = Button(
            text="VOLT",
            font_size="12sp",
            bold=True,
            size_hint_x=0.14,
            size_hint_y=None,
            height=TOUCH_TARGET_MIN,
            background_normal="",
            background_color=(0.18, 0.22, 0.30, 1.0),
        )
        self.btn_volt.bind(on_press=lambda _b: self.set_metric("voltage"))
        header_box.add_widget(self.btn_volt)

        self.add_widget(header_box)

        # 2. Pasek informacyjny
        self.stats_label = Label(
            text="Bieżące: 0 RPM | Min: 0 RPM | Max: 0 RPM (próbek: 1)",
            font_size="11sp",
            color=COLOR_TEXT_MUTED,
            size_hint_y=None,
            height=18,
            halign="left",
            valign="middle",
        )
        self.add_widget(self.stats_label)

        # 3. Obszar rysowania wykresu
        if KIVY_AVAILABLE:
            self.plot_area = Widget(size_hint=(1, 1))
            with self.plot_area.canvas:
                self._plot_bg_c = Color(0.07, 0.10, 0.17, 1.0)
                self._plot_bg = Rectangle(pos=self.plot_area.pos, size=self.plot_area.size)
                self._grid_c = Color(0.18, 0.22, 0.30, 0.8)
                self._grid_line_mid = Line(points=[], width=1.0)
                self._line_c = Color(0.06, 0.73, 0.85, 1.0)
                self._trend_line = Line(points=[], width=2.2)
            self.plot_area.bind(pos=self._redraw, size=self._redraw)
            self.add_widget(self.plot_area)
        else:
            self.plot_area = Widget(size_hint=(1, 1))
            self.add_widget(self.plot_area)

    def set_metric(self, metric: str) -> None:
        self.current_metric = metric
        titles = {
            "rpm": "▲ WYKRES TELEMETRII (OBROTY - RPM)",
            "speed": "▲ WYKRES TELEMETRII (PRĘDKOŚĆ - KM/H)",
            "coolant_temp": "▲ WYKRES TELEMETRII (PŁYN CHŁODZĄCY - °C)",
            "voltage": "▲ WYKRES TELEMETRII (NAPIĘCIE - V)",
        }
        self.chart_title.text = titles.get(metric, "▲ WYKRES TELEMETRII")
        btns = {
            "rpm": self.btn_rpm,
            "speed": self.btn_speed,
            "coolant_temp": self.btn_temp,
            "voltage": self.btn_volt,
        }
        for k, btn in btns.items():
            btn.background_color = COLOR_PRIMARY if k == metric else (0.18, 0.22, 0.30, 1.0)

    def update_history(self, history_data: list[float]) -> None:
        self.history = list(history_data) if history_data else [0.0]
        curr = self.history[-1] if self.history else 0.0
        min_v = min(self.history) if self.history else 0.0
        max_v = max(self.history) if self.history else 0.0

        if self.current_metric == "voltage":
            self.stats_label.text = (
                f"Bieżące: {curr:.2f} V | Min: {min_v:.2f} V | Max: {max_v:.2f} V (próbek: {len(self.history)})"
            )
        elif self.current_metric == "coolant_temp":
            self.stats_label.text = (
                f"Bieżące: {int(curr)} °C | Min: {int(min_v)} °C | Max: {int(max_v)} °C (próbek: {len(self.history)})"
            )
        elif self.current_metric == "speed":
            self.stats_label.text = f"Bieżące: {int(curr)} km/h | Min: {int(min_v)} km/h | Max: {int(max_v)} km/h (próbek: {len(self.history)})"
        else:
            self.stats_label.text = f"Bieżące: {int(curr)} RPM | Min: {int(min_v)} RPM | Max: {int(max_v)} RPM (próbek: {len(self.history)})"

        self._redraw()

    def _redraw(self, *args) -> None:
        if not KIVY_AVAILABLE or not hasattr(self, "_trend_line"):
            return

        w = self.plot_area.width
        h = self.plot_area.height
        x = self.plot_area.x
        y = self.plot_area.y

        self._plot_bg.pos = (x, y)
        self._plot_bg.size = (w, h)

        mid_y = y + h / 2.0
        self._grid_line_mid.points = [x, mid_y, x + w, mid_y]

        pts = self.history
        if len(pts) < 2:
            self._trend_line.points = []
            return

        min_val = min(pts)
        max_val = max(pts)
        val_range = max_val - min_val
        if val_range <= 1e-4:
            val_range = 1.0

        calc_points: list[float] = []
        n = len(pts)
        padding_y = 6.0
        draw_h = max(1.0, h - 2 * padding_y)

        for i, val in enumerate(pts):
            px = x + (i / (n - 1)) * w
            py = y + padding_y + ((val - min_val) / val_range) * draw_h
            calc_points.extend([px, py])

        if self.current_metric == "coolant_temp":
            self._line_c.rgba = COLOR_DANGER if pts[-1] >= 115 else (COLOR_WARNING if pts[-1] >= 105 else COLOR_SUCCESS)
        elif self.current_metric == "voltage":
            self._line_c.rgba = COLOR_WARNING if pts[-1] < 11.8 else COLOR_SUCCESS
        else:
            self._line_c.rgba = (0.06, 0.73, 0.85, 1.0)

        self._trend_line.points = calc_points


class DialGaugeWidget(StyledCard):
    """Zegar tarczowy (Circular Dial Gauge) w stylu Car Scanner z dynamiczną wskazówką i strefami."""

    def __init__(self, metric_id: str = "rpm", **kwargs):
        super().__init__(
            orientation="vertical",
            size_hint_y=None,
            height=190,
            padding=[12, 10, 12, 10],
            spacing=4,
            **kwargs,
        )
        self.metric_id = metric_id
        self.threshold = STANDARD_METRIC_THRESHOLDS.get(metric_id)
        self.current_value = 0.0
        self.gauge_angle = -135.0

        header_box = BoxLayout(size_hint_y=None, height=22)
        title_text = self.threshold.name.upper() if self.threshold else metric_id.upper()
        self.title_label = Label(
            text=f"↻ {title_text}",
            font_size="11sp",
            bold=True,
            color=COLOR_TEXT_MUTED,
            size_hint_y=None,
            height=20,
        )
        header_box.add_widget(self.title_label)
        self.add_widget(header_box)

        # Wyświetlacz cyfrowy wartości na środku
        self.value_label = Label(
            text="0 RPM",
            font_size="20sp",
            bold=True,
            color=(0.06, 0.73, 0.85, 1.0),
            size_hint_y=None,
            height=28,
        )
        self.add_widget(self.value_label)

        # Obszar tarczy (Canvas Kivy)
        if KIVY_AVAILABLE:
            self.dial_area = Widget(size_hint=(1, 1))
            with self.dial_area.canvas:
                self._arc_bg_color = Color(0.18, 0.22, 0.30, 0.7)
                self._arc_bg = Line(circle=(50, 50, 35, -135, 135), width=3.5)
                self._needle_color = Color(0.06, 0.73, 0.85, 1.0)
                self._needle_line = Line(points=[], width=2.5)
            self.dial_area.bind(pos=self._redraw, size=self._redraw)
            self.add_widget(self.dial_area)
        else:
            self.dial_area = Widget(size_hint=(1, 1))
            self.add_widget(self.dial_area)

        # Etykieta strefy statusu
        self.status_badge = Label(
            text="Status: Norma",
            font_size="11sp",
            size_hint_y=None,
            height=18,
            color=COLOR_SUCCESS,
        )
        self.add_widget(self.status_badge)

    def update_value(self, val: float) -> None:
        self.current_value = float(val)
        min_lim = self.threshold.min_limit if self.threshold else 0.0
        max_lim = self.threshold.max_limit if self.threshold else 8000.0
        unit = self.threshold.unit if self.threshold else ""
        self.gauge_angle = value_to_gauge_angle(self.current_value, min_lim, max_lim)
        if unit == "V":
            self.value_label.text = f"{self.current_value:.1f} {unit}"
        else:
            self.value_label.text = f"{int(self.current_value)} {unit}"

        status = evaluate_metric_status(self.metric_id, self.current_value)
        if status == "critical":
            self.status_badge.text = "Status: KRYTYCZNY"
            self.status_badge.color = COLOR_DANGER
            self.value_label.color = COLOR_DANGER
        elif status == "warning":
            self.status_badge.text = "Status: OSTRZEŻENIE"
            self.status_badge.color = COLOR_WARNING
            self.value_label.color = COLOR_WARNING
        else:
            self.status_badge.text = "Status: OPTYMALNY"
            self.status_badge.color = COLOR_SUCCESS
            self.value_label.color = (0.06, 0.73, 0.85, 1.0)

        self._redraw()

    def _redraw(self, *args) -> None:
        if not KIVY_AVAILABLE or not hasattr(self, "_needle_line"):
            return
        cx = self.dial_area.center_x
        cy = self.dial_area.center_y
        r = max(10.0, min(self.dial_area.width, self.dial_area.height) * 0.38)
        self._arc_bg.circle = (cx, cy, r, -135, 135)
        rad = math.radians(90.0 - self.gauge_angle)
        nx = cx + (r * 0.85 * math.cos(rad))
        ny = cy + (r * 0.85 * math.sin(rad))
        self._needle_line.points = [cx, cy, nx, ny]


class DashboardController:
    """Kontroler pulpitu diagnostycznego oddzielający logikę biznesową, symulację, konfigurację i telemetrię od Kivy."""

    def __init__(
        self,
        obd_client: Optional[OBDClient] = None,
        ai_engine: Optional[AIEngine] = None,
        telemetry_logger: Optional[TelemetryLogger] = None,
        model_downloader: Optional[ModelDownloader] = None,
        preferences_manager: Optional[UserPreferencesManager] = None,
    ):
        self.obd = obd_client or OBDClient()
        self.ai = ai_engine or AIEngine()
        self.telemetry_logger = telemetry_logger or TelemetryLogger()
        self.model_downloader = model_downloader or ModelDownloader()
        self.is_logging: bool = False
        self.current_session_id: Optional[str] = None
        self.telemetry: dict[str, Any] = {
            "rpm": 0,
            "speed": 0,
            "coolant_temp": 0,
            "voltage": 0.0,
        }
        self.current_dtcs: list[Any] = []
        self.latest_report: Optional[DiagnosisReport] = None
        self.last_voice_query: str = ""
        self.last_voice_response: str = ""
        self.last_voice_audio: bytes = b""
        self.voice_status_text: str = "Gotowy (naciśnij przycisk lub wybierz komendę)"
        self.dtc_clear_pending: bool = False
        self.session_log: list[dict[str, Any]] = []

        # Konfiguracja modelu AI
        self.available_models: list[LLMModelSpec] = list(RECOMMENDED_LLM_MODELS.values())
        self.current_model_spec: Optional[LLMModelSpec] = self.available_models[0] if self.available_models else None
        self.model_backend_status: str = "Dostępny (Mock)"

        # Konfiguracja mowy (STT/TTS)
        self.available_stt_models: list[SpeechModelSpec] = []
        self.available_tts_models: list[SpeechModelSpec] = []
        self.current_stt_model_spec: Optional[SpeechModelSpec] = None
        self.current_tts_model_spec: Optional[SpeechModelSpec] = None
        self.mic_enabled: bool = True
        self.load_available_speech_models()

        # F5: SpeechService dla auto-diagnosis TTS (lazy initialization)
        self._speech_service: Optional[Any] = None  # Będzie zainicjalizowany przy pierwszym użyciu

        # Moduł konfiguracji połączeń (Mobile BT / Laptop USB & BT)
        self.connection_config: dict[str, Any] = {
            "profile_key": "mobile_bt",
            "type": "bluetooth",
            "port": "OBDII",
            "baudrate": 38400,
        }

        # Moduł symulatora i historii trendów
        self.simulation_mode: bool = False
        self.active_scenario: str = "clean"
        self.simulated_dtc: list[Any] = []
        self.simulated_telemetry: dict[str, Any] = {
            "rpm": 0,
            "speed": 0,
            "coolant_temp": 0,
            "voltage": 0.0,
        }
        self.telemetry_history: dict[str, list[float]] = {
            "rpm": [0.0],
            "speed": [0.0],
            "coolant_temp": [0.0],
            "voltage": [0.0],
        }
        self.actuator_runner: ActuatorTestRunner = ActuatorTestRunner(
            obd_client=self.obd,
            telemetry_logger=self.telemetry_logger,
        )
        self.sensor_manager: SensorManager = SensorManager.with_full_database()
        self.vehicle_profile: VehicleProfile = VehicleProfiler.detect_profile()
        self.preferences_mgr: UserPreferencesManager = preferences_manager or UserPreferencesManager()
        self.knowledge_base: DiagnosticKnowledgeBase = DiagnosticKnowledgeBase()
        self.agent_advisor: AgentAdvisor = AgentAdvisor(
            llm_engine=getattr(self.ai, "llm_engine", None),
            preferences_manager=self.preferences_mgr,
        )
        self.telemetry_harvester: TelemetryHarvester = TelemetryHarvester(
            obd_client=self.obd,
            telemetry_logger=self.telemetry_logger,
            sensor_manager=self.sensor_manager,
            sampling_interval_sec=self.preferences_mgr.effective_harvest_interval_sec(),
        )
        self.telemetry_harvester.register_callback(self._on_harvester_sample)
        self.latest_agent_alert: str = ""
        self.predictive_analyzer: PredictiveAnalyzer = PredictiveAnalyzer()
        self.ltft1_history: list[float] = []  # Historia LTFT1 do analizy trendu

        # F5: Auto-diagnosis manager (automatyczne skanowanie DTC w ruchu)
        # SpeechService będzie podłączony lazy przy pierwszym użyciu TTS
        self.auto_diagnosis_manager: AutoDiagnosisManager = AutoDiagnosisManager(
            obd_client=self.obd,
            telemetry_logger=self.telemetry_logger,
            speech_service=None,  # Lazy initialization - patrz _get_speech_service()
        )

        self._init_lm_studio_if_available()

    def _get_speech_service(self) -> Optional[Any]:
        """Lazy initialization SpeechService dla TTS (F5)."""
        if self._speech_service is None:
            try:
                from services.speech_service import SpeechService

                # Sprawdź czy jest dostępny TTS model
                if self.available_tts_models:
                    self._speech_service = SpeechService()
                    logger.info("SpeechService zainicjalizowany dla TTS")
            except Exception as e:
                logger.debug("SpeechService niedostępny: %s", e)

        return self._speech_service

    def list_actuator_tests(self, category: Optional[str] = None) -> list[ActuatorTestDefinition]:
        """Zwraca listę dostępnych procedur testowania elementów wykonawczych."""
        cat_enum = None
        if category:
            try:
                cat_enum = ActuatorTestCategory(category)
            except Exception:
                pass
        return ActuatorCatalog.list_tests(category=cat_enum)

    def start_actuator_test(self, test_id: str) -> ActuatorTestResult:
        """Uruchamia test podzespołu z bieżącą telemetrią."""
        telemetry = self.telemetry if not self.simulation_mode else self.simulated_telemetry
        return self.actuator_runner.start_test(test_id, telemetry)

    def update_actuator_progress(self) -> ActuatorTestResult:
        """Odpytuje status trwającego testu, sprawdza watchdog i bezpieczeństwo w czasie rzeczywistym."""
        telemetry = self.telemetry if not self.simulation_mode else self.simulated_telemetry
        return self.actuator_runner.update_progress(telemetry)

    def abort_actuator_test(self, reason: str = "Przerwano ręcznie przez operatora.") -> ActuatorTestResult:
        """Wymusza natychmiastowe zatrzymanie aktywnego testu (Emergency Abort)."""
        telemetry = self.telemetry if not self.simulation_mode else self.simulated_telemetry
        return self.actuator_runner.abort_test(reason=reason, current_telemetry=telemetry)

    def record_actuator_feedback(self, test_id: str, passed: bool, notes: str = "") -> Optional[ActuatorTestResult]:
        """Zapisuje subiektywną weryfikację mechanika po wykonaniu testu."""
        return self.actuator_runner.record_operator_feedback(test_id=test_id, passed=passed, notes=notes)

    def apply_connection_profile(self, profile_key: str) -> dict[str, Any]:
        """Aplikuje predefiniowany profil połączenia (Mobile Bluetooth / Laptop USB / Laptop Bluetooth / Auto)."""
        prof = CONNECTION_PROFILES.get(profile_key, CONNECTION_PROFILES["auto"])
        self.connection_config = {
            "profile_key": profile_key,
            "type": prof["type"],
            "port": prof["port"],
            "baudrate": prof["baudrate"],
        }
        return prof

    def update_connection_settings(
        self, port: str, baudrate: int = 38400, connection_type: str = "auto"
    ) -> dict[str, Any]:
        """Aktualizuje indywidualne parametry portu i prędkości transmisji."""
        self.connection_config["port"] = port.strip()
        self.connection_config["baudrate"] = int(baudrate)
        self.connection_config["type"] = connection_type
        return dict(self.connection_config)

    def connect_obd(self, port: Optional[str] = None, baudrate: Optional[int] = None) -> dict[str, Any]:
        """Nawiązuje połączenie z adapterem ELM327 według bieżących lub zadanych ustawień."""
        target_port = port if port is not None else self.connection_config.get("port")
        target_baud = baudrate if baudrate is not None else self.connection_config.get("baudrate")

        portstr = target_port.strip() if (target_port and target_port.strip()) else None
        baud = target_baud if (target_baud and target_baud > 0) else None

        success = self.obd.connect(port=portstr, baudrate=baud)
        if success:
            self.refresh_telemetry()
            self.detect_and_apply_vehicle_profile()
            msg = f"Połączono pomyślnie ({portstr or 'Auto'}). Wykryto: {self.vehicle_profile.summary_description}"
        else:
            msg = f"Brak połączenia z {portstr or 'Auto'} (sprawdź zasilanie, Bluetooth lub port USB)"

        return {
            "success": success,
            "message": msg,
            "connected": self.obd.is_connected(),
            "port": portstr,
            "baudrate": baud,
        }

    def disconnect_obd(self) -> dict[str, Any]:
        """Rozłącza adapter OBD."""
        self.obd.disconnect()
        return {
            "success": True,
            "message": "Rozłączono adapter OBD",
            "connected": False,
        }

    def evaluate_telemetry_statuses(self) -> dict[str, str]:
        """Ocenia status każdej metryki KPI wg progów (optimal/warning/critical)."""
        statuses: dict[str, str] = {}
        for key, thresholds in STANDARD_METRIC_THRESHOLDS.items():
            value = float(self.telemetry.get(key, 0.0))
            statuses[key] = thresholds.evaluate(value)
        return statuses

    def record_telemetry_point(self, telemetry_data: dict[str, Any]) -> None:
        """Zapisuje bieżącą próbkę telemetrii w buforze historii (max 50 próbek)."""
        max_points = 50
        for key in ["rpm", "speed", "coolant_temp", "voltage"]:
            val = float(telemetry_data.get(key, 0.0))
            hist = self.telemetry_history.setdefault(key, [])
            hist.append(val)
            if len(hist) > max_points:
                self.telemetry_history[key] = hist[-max_points:]

    def get_telemetry_history(self, metric: str) -> list[float]:
        """Zwraca bufor historii dla podanej metryki."""
        return list(self.telemetry_history.get(metric, [0.0]))

    def enable_simulation(self, scenario_key: str = "clean") -> dict[str, Any]:
        """Włącza tryb symulacji i ładuje wybrany scenariusz usterek."""
        self.simulation_mode = True
        return self.load_simulation_scenario(scenario_key)

    def disable_simulation(self) -> None:
        """Wyłącza tryb symulacji i przełącza się na fizyczny adapter OBD."""
        self.simulation_mode = False
        self.refresh_telemetry()

    def load_simulation_scenario(self, scenario_key: str) -> dict[str, Any]:
        """Ładuje dane scenariusza symulacji."""
        scen = SIMULATION_SCENARIOS.get(scenario_key, SIMULATION_SCENARIOS["clean"])
        self.active_scenario = scenario_key
        self.simulated_dtc = list(scen["dtc"])
        self.simulated_telemetry = dict(scen["telemetry"])
        self.telemetry = dict(self.simulated_telemetry)
        self.record_telemetry_point(self.telemetry)

        # Dopasowanie profilu pojazdu dla scenariusza symulacji
        if scenario_key == "lean_mix":
            self.detect_and_apply_vehicle_profile(vin="WVWZZZ1JZ3W123456", ecu_id="06A906033 BSE 1.6")
        elif scenario_key == "misfire":
            self.detect_and_apply_vehicle_profile(vin="WAUZZZ8E34A123456", ecu_id="06B906018 BFB 1.8T")
        elif scenario_key == "overheat":
            self.detect_and_apply_vehicle_profile(vin="WAUZZZ8E13A123456", ecu_id="038906019FP AVF 1.9 TDI")

        return scen

    def detect_and_apply_vehicle_profile(
        self, vin: Optional[str] = None, ecu_id: Optional[str] = None
    ) -> VehicleProfile:
        """Wykrywa profil pojazdu na podstawie VIN / ECU oraz konfiguruje czujniki."""
        get_vin_fn = getattr(self.obd, "get_vin", None)
        get_ecu_fn = getattr(self.obd, "get_ecu_name", None)
        v_vin = vin if vin is not None else (get_vin_fn() if callable(get_vin_fn) else None)
        v_ecu = ecu_id if ecu_id is not None else (get_ecu_fn() if callable(get_ecu_fn) else None)

        self.vehicle_profile = VehicleProfiler.detect_profile(vin=v_vin, ecu_id=v_ecu)
        logger.info(
            "Aktywowano profil pojazdu: %s (%d aktywnych czujników)",
            self.vehicle_profile.summary_description,
            len(self.vehicle_profile.active_sensor_names),
        )
        return self.vehicle_profile

    def refresh_telemetry(self) -> dict[str, Any]:
        """Pobiera i aktualizuje bieżące parametry telemetryczne pojazdu."""
        if self.simulation_mode:
            self.telemetry = dict(self.simulated_telemetry)
        else:
            self.telemetry = self.obd.get_telemetry()

        self.record_telemetry_point(self.telemetry)

        # Automatyczny zapis próbki do bazy SQLite, jeśli trwa nagrywanie sesji
        if self.is_logging and self.current_session_id and self.telemetry_logger:
            self.telemetry_logger.log_sample(self.current_session_id, self.telemetry)

        return self.telemetry

    def scan_dtc_and_diagnose(self) -> tuple[list[Any], Optional[DiagnosisReport]]:
        """Skanuje kody błędów OBD oraz generuje kompleksowy raport diagnostyczny AI."""
        if self.simulation_mode:
            self.current_dtcs = list(self.simulated_dtc)
        else:
            self.current_dtcs = self.obd.get_dtc()

        self.refresh_telemetry()

        dtc_str_list: list[str] = []
        for item in self.current_dtcs:
            if isinstance(item, (tuple, list)) and item:
                dtc_str_list.append(str(item[0]))
            elif item:
                dtc_str_list.append(str(item))

        vehicle_context = {
            "dtc_codes": dtc_str_list,
            "rpm": self.telemetry.get("rpm", 0),
            "speed": self.telemetry.get("speed", 0),
            "coolant_temp": self.telemetry.get("coolant_temp", 0),
            "voltage": self.telemetry.get("voltage", 0.0),
        }

        self.latest_report = self.ai.analyze_context(vehicle_context)
        self.dtc_clear_pending = False

        # Automatyczne utrwalenie ramki zamrożonej (Freeze Frame) w bazie SQLite
        if self.telemetry_logger and dtc_str_list:
            sess_id = self.current_session_id or "auto_freeze_frame"
            for code in dtc_str_list:
                try:
                    self.telemetry_logger.log_dtc(
                        session_id=sess_id,
                        code=code,
                        telemetry_snapshot=self.telemetry,
                    )
                except Exception:
                    pass

        return self.current_dtcs, self.latest_report

    def get_microphone_status(self) -> dict[str, Any]:
        """Zwraca informacje o dostępności i stanie fizycznego mikrofonu."""
        if hasattr(self, "ai") and hasattr(self.ai, "voice") and hasattr(self.ai.voice, "speech"):
            return self.ai.voice.speech.get_microphone_status()
        return {
            "is_available": False,
            "is_live": False,
            "device_name": "Brak",
            "message": "Serwis mowy niedostępny",
        }

    def explain_sensor_location(self, sensor_name_or_code: str) -> str:
        """Zwraca opis gdzie fizycznie pod maską oraz w jakich grupach pomiarowych szukać danego czujnika."""
        return self.knowledge_base.explain_sensor_location(sensor_name_or_code)

    def lookup_dtc_knowledge(self, code: str, allow_web: bool = False) -> DiagnosticLookupResult:
        """Wyszukuje szczegółowe biuletyny diagnostyczne i procedury naprawcze dla zadanego kodu DTC.

        Jeśli kod nie istnieje w lokalnej bazie, generuje zapytanie o zgodę użytkownika na przeszukanie WWW.
        """
        ctx = {
            "vin": self.vehicle_profile.vin,
            "engine_code": self.vehicle_profile.engine_code,
            "brand": self.vehicle_profile.brand,
        }
        return self.knowledge_base.lookup_dtc(code, vehicle_context=ctx, allow_web_search=allow_web)

    def lookup_dtc_details(self, code: str, allow_web: bool = False) -> dict[str, Any]:
        """Zwraca rozbudowane szczegóły, przyczyny i rady dla kodu DTC (baza P0 + AI)."""
        normalized = code.strip().upper()
        if not normalized:
            return {"code": "", "found": False, "formatted_text": "Wpisz kod błędu DTC (np. P0300, P0128)."}

        from services.diagnostic_ai import STANDARD_DTC_DATABASE
        from services.llm_engine import MockLLMBackend

        res = self.lookup_dtc_knowledge(normalized, allow_web=allow_web)
        lines = [f"[{normalized}] {res.title}"]
        if res.description:
            lines.append(res.description)
        if res.possible_causes:
            lines.append("Możliwe przyczyny: " + "; ".join(res.possible_causes[:4]))

        actions = list(STANDARD_DTC_DATABASE.get(normalized, {}).get("actions", []))
        if actions:
            lines.append("Rady / kroki serwisowe: " + " | ".join(actions[:3]))

        if res.diagnostic_procedure:
            steps = "; ".join(getattr(s, "title", str(s)) for s in res.diagnostic_procedure.steps[:3])
            lines.append(f"Procedura ({res.diagnostic_procedure.title}): {steps}")

        question = getattr(res, "question_for_user", "")
        if question and not res.possible_causes:
            lines.append(question)

        # Jeśli podłączono realny LLM (np. LM Studio / GGUF), dodajemy krótką radę ekspercką
        if not isinstance(getattr(self.ai.llm, "backend", None), MockLLMBackend):
            ctx = dict(self.telemetry)
            ctx["dtc_codes"] = [normalized]
            llm_tip = self.ai.ask_llm(
                f"Podaj krótkie praktyczne rady warsztatowe dla błędu {normalized} ({res.title}).",
                vehicle_context=ctx,
            )
            lines.append(f"Asystent AI: {llm_tip}")

        return {
            "code": normalized,
            "found": bool(res.possible_causes or actions or res.diagnostic_procedure),
            "title": res.title,
            "formatted_text": "\n".join(lines),
        }

    def get_diagnostic_procedure(self, code_or_id: str) -> Optional[DiagnosticProcedure]:
        """Zwraca gotowy schemat procedury krok po kroku powiązany z usterką."""
        from services.diagnostic_knowledge_base import DiagnosticProcedureRegistry

        proc = DiagnosticProcedureRegistry.get_procedure(code_or_id)
        if not proc:
            proc = DiagnosticProcedureRegistry.find_by_dtc(code_or_id)
        return proc

    def request_clear_dtc(self) -> dict[str, Any]:
        """Inicjuje procedurę kasowania błędów DTC pod warunkiem postoju pojazdu (wymóg AGENTS.md)."""
        speed = self.telemetry.get("speed", 0)
        if speed > 0:
            self.dtc_clear_pending = False
            return {
                "success": False,
                "pending": False,
                "message": "Pojazd w ruchu! Kasowanie dozwolone wyłącznie na postoju (prędkość = 0 km/h).",
            }

        self.dtc_clear_pending = True
        return {
            "success": True,
            "pending": True,
            "message": "Wymagane drugie potwierdzenie: kliknij ponownie 'Potwierdź kasowanie na postoju'.",
        }

    def confirm_clear_dtc(self) -> dict[str, Any]:
        """Utrwala kody w logu sesji i wykonuje bezpieczne kasowanie DTC."""
        if not self.dtc_clear_pending:
            return {
                "success": False,
                "message": "Brak aktywnego żądania kasowania. Najpierw zainicjuj procedurę.",
            }

        speed = self.telemetry.get("speed", 0)
        if speed > 0:
            self.dtc_clear_pending = False
            return {
                "success": False,
                "message": "Pojazd ruszył! Kasowanie anulowane ze względów bezpieczeństwa.",
            }

        # Utrwalenie w logu sesji przed skasowaniem (AGENTS.md pkt 7)
        self.session_log.append(
            {
                "action": "clear_dtc",
                "cleared_codes": list(self.current_dtcs),
                "telemetry": dict(self.telemetry),
            }
        )
        if self.telemetry_logger and self.current_session_id:
            self.telemetry_logger.log_audit_event(
                session_id=self.current_session_id,
                event_type="DTC_CLEARED",
                details=f"Kasowanie kodów DTC: {list(self.current_dtcs)} na postoju",
                speed=0.0,
            )

        if self.simulation_mode:
            self.simulated_dtc = []
            cleared = True
        else:
            cleared = self.obd.clear_dtc()

        self.dtc_clear_pending = False
        if cleared:
            self.current_dtcs = []
            self.latest_report = None
            return {
                "success": True,
                "message": "Błędy DTC zostały pomyślnie skasowane i zarchiwizowane w logu sesji.",
            }
        else:
            return {
                "success": False,
                "message": "Kasowanie błędów nie powiodło się (brak połączenia z ECU lub odmowa).",
            }

    def cancel_clear_dtc(self) -> None:
        """Anuluje oczekujące potwierdzenie kasowania."""
        self.dtc_clear_pending = False

    def _init_lm_studio_if_available(self) -> None:
        """Próbuje podłączyć aktywny serwer LM Studio dla modelu qwen3.5-9b-mtp."""
        try:
            lm_backend = LMStudioBackend(model_name="qwen3.5-9b-mtp")
            if lm_backend.is_available():
                if hasattr(self.ai, "llm_engine") and self.ai.llm_engine:
                    self.ai.llm_engine.set_backend(lm_backend)
                    spec = RECOMMENDED_LLM_MODELS.get("qwen3.5-9b-mtp")
                    if spec:
                        self.ai.llm_engine.model_spec = spec
                        self.current_model_spec = spec
                self.model_backend_status = "Aktywny (LM Studio: qwen3.5-9b-mtp)"
                logger.info("Połączono z LM Studio (qwen3.5-9b-mtp na %s)", lm_backend.endpoint)
        except Exception as e:
            logger.debug("LM Studio nie jest dostępne (%s). Pozostawiono backend domyślny.", e)

    def _on_harvester_sample(self, sample: dict[str, Any]) -> None:
        """Obsługuje nową próbkę z wątku zbierającego telemetrię."""
        self.telemetry.update(sample)
        self.record_telemetry_point(sample)

        # F4: Predykcyjne ostrzeżenia (DPF soot, LTFT1 drift)
        predictive_alert = self.predictive_analyzer.check_and_format_alerts(sample, ltft1_history=self.ltft1_history)
        if predictive_alert:
            self.latest_agent_alert = predictive_alert
            if self.preferences_mgr.profile.voice_alerts_during_drive:
                self.voice_status_text = f"🔮 {predictive_alert}"

            # Zapisz LTFT1 do historii (do analizy trendu)
            ltft1_val = sample.get("LTFT1") or sample.get("fuel_trim_bank1")
            if ltft1_val is not None:
                try:
                    self.ltft1_history.append(float(ltft1_val))
                    if len(self.ltft1_history) > 50:  # Zachowaj ostatnie 50 próbek
                        self.ltft1_history = self.ltft1_history[-50:]
                except (TypeError, ValueError):
                    pass

        import time

        alert = self.agent_advisor.process_sample(sample, time.time())
        if not alert:
            # Fallback: alarm niezależny od trybu agenta i cooldownu -
            # przełamanie progu krytycznego zawsze wymaga natychmiastowej reakcji.
            alert = self.agent_advisor.check_critical_thresholds(sample)

        if alert and not predictive_alert:  # Nie nadpisuj alertu predykcyjnego
            self.latest_agent_alert = alert
            if self.preferences_mgr.profile.voice_alerts_during_drive:
                self.voice_status_text = f"⚠ {alert}"

        # F5: Automatyczne skanowanie DTC w tle (jeśli włączone)
        # Optymalizacja: sprawdzaj interwał (domyślnie 30s) aby nie obciążać OBD
        import time

        current_time = time.time()
        scan_interval = self.preferences_mgr.profile.auto_dtc_scan_interval_sec

        should_scan = False
        if not hasattr(self, "_last_auto_dtc_scan_time"):
            self._last_auto_dtc_scan_time = 0.0
            should_scan = True
        elif current_time - self._last_auto_dtc_scan_time >= scan_interval:
            should_scan = True

        if self.preferences_mgr.profile.auto_dtc_scan_enabled and should_scan:
            self._last_auto_dtc_scan_time = current_time
            scan_result = self.auto_diagnosis_manager.scan_and_detect_changes(session_id=self.current_session_id)

            if scan_result.get("alert_message"):
                # Wykryto zmianę DTC - wyświetl alert i spróbuj TTS
                dtc_alert = f"🔍 {scan_result['alert_message']}"
                self.latest_agent_alert = dtc_alert
                if self.preferences_mgr.profile.voice_alerts_during_drive:
                    self.voice_status_text = dtc_alert
                    # TTS jeśli dostępny serwis mowy (lazy initialization)
                    speech = self._get_speech_service()
                    if speech and not hasattr(self.auto_diagnosis_manager, "speech"):
                        # Podłącz SpeechService do managera przy pierwszym użyciu
                        self.auto_diagnosis_manager.speech = speech
                    self.auto_diagnosis_manager.speak_alert(scan_result["alert_message"])

    def apply_battery_saver_interval(self) -> None:
        """Aktualizuje interwał próbkowania harvestera wg aktualnego trybu oszczędzania baterii."""
        self.telemetry_harvester.set_interval(self.preferences_mgr.effective_harvest_interval_sec())

    def set_agent_mode(self, mode: AgentAnalysisMode | str, remember: bool = False) -> None:
        """Zmienia tryb pracy agenta (LIVE / POST_TRIP_ECO / ASK_USER)."""
        self.agent_advisor.set_mode(mode, remember=remember)

    def get_agent_mode(self) -> str:
        """Zwraca aktywny tryb pracy agenta."""
        return self.agent_advisor.mode.value

    def start_telemetry_harvesting(self, session_id: Optional[str] = None) -> None:
        """Uruchamia ciągłe próbkowanie i zapis parametrów w tle."""
        target_session = session_id or self.current_session_id
        if not target_session and self.is_logging:
            target_session = self.start_telemetry_logging()
        self.telemetry_harvester.start(session_id=target_session)

    def stop_telemetry_harvesting(self) -> None:
        """Zatrzymuje ciągłe próbkowanie w tle."""
        self.telemetry_harvester.stop()

    def generate_post_trip_report(self) -> str:
        """Generuje raport podsumowujący przejazd (szczególnie przydatny w trybie EKO)."""
        return self.agent_advisor.generate_post_trip_report()

    def start_telemetry_logging(self, vehicle_name: str = "Pojazd") -> str:
        """Rozpoczyna rejestrację próbek telemetrii w bazie SQLite."""
        initial_dtcs = [str(c[0] if isinstance(c, (list, tuple)) else c) for c in self.current_dtcs]
        self.current_session_id = self.telemetry_logger.start_session(
            vehicle_name=vehicle_name,
            initial_dtcs=initial_dtcs,
        )
        self.is_logging = True
        return self.current_session_id

    def stop_telemetry_logging(self) -> None:
        """Zatrzymuje rejestrację telemetrii."""
        self.stop_telemetry_harvesting()
        if self.current_session_id:
            final_dtcs = [str(c[0] if isinstance(c, (list, tuple)) else c) for c in self.current_dtcs]
            self.telemetry_logger.end_session(self.current_session_id, final_dtcs=final_dtcs)
        self.is_logging = False
        self.current_session_id = None

    def export_telemetry_csv(self, output_path: Optional[str] = None) -> dict[str, Any]:
        """Eksportuje próbki telemetrii z aktywnej lub ostatniej sesji do pliku CSV."""
        sess_id = self.current_session_id
        if not sess_id:
            sessions = self.telemetry_logger.list_sessions()
            if sessions:
                sess_id = sessions[0]["session_id"]
        if not sess_id:
            return {"success": False, "message": "Brak zarejestrowanych sesji do eksportu."}

        out = output_path or f"data/telemetry_{sess_id}.csv"
        try:
            path = self.telemetry_logger.export_to_csv(sess_id, out)
            return {
                "success": True,
                "message": f"Wyeksportowano pomyślnie do pliku {path.name}",
                "path": str(path),
                "session_id": sess_id,
            }
        except Exception as e:
            return {"success": False, "message": f"Błąd eksportu: {e}"}

    def generate_anomaly_report(self, session_id: Optional[str] = None) -> dict[str, Any]:
        """Generuje raport anomalii dla sesji telemetrii z rankingiem wg poważności.

        Args:
            session_id: ID sesji (jeśli None, używa aktywnej lub ostatniej sesji)

        Returns:
            dict z kluczami: success, message, report (lub None przy błędzie), session_id
        """
        sess_id = session_id
        if not sess_id:
            sess_id = self.current_session_id
            if not sess_id:
                sessions = self.telemetry_logger.list_sessions()
                if sessions:
                    sess_id = sessions[0]["session_id"]

        if not sess_id:
            return {"success": False, "message": "Brak zarejestrowanych sesji do analizy.", "report": None}

        try:
            from services.anomaly_report import AnomalyReportGenerator

            generator = AnomalyReportGenerator(telemetry_logger=self.telemetry_logger)
            report = generator.generate(sess_id)

            critical_count = report["summary"]["critical_count"]
            warning_count = report["summary"]["warning_count"]
            info_count = report["summary"]["info_count"]

            return {
                "success": True,
                "message": f"Raport wygenerowany: {critical_count} krytycznych, {warning_count} ostrzeżeń, {info_count} informacji",
                "report": report,
                "session_id": sess_id,
            }
        except Exception as e:
            return {"success": False, "message": f"Błąd generowania raportu: {e}", "report": None}

    def export_anomaly_report_csv(
        self, report_data: dict[str, Any], output_path: Optional[str] = None
    ) -> dict[str, Any]:
        """Eksportuje raport anomalii do pliku CSV.

        Args:
            report_data: Słownik z raportu anomalii (z generate_anomaly_report)
            output_path: Ścieżka wyjściowa (jeśli None, generuje automatycznie)

        Returns:
            dict z kluczami: success, message, path
        """
        sess_id = report_data.get("session_id", "unknown")
        out = output_path or f"data/anomaly_report_{sess_id}.csv"

        try:
            from services.anomaly_report import AnomalyReportGenerator

            generator = AnomalyReportGenerator(telemetry_logger=self.telemetry_logger)
            path = generator.export_to_csv(report_data, out)

            return {
                "success": True,
                "message": f"Raport anomalii wyeksportowany do {path.name}",
                "path": str(path),
            }
        except Exception as e:
            return {"success": False, "message": f"Błąd eksportu raportu: {e}"}

    def handle_voice_input(
        self,
        audio_data: Optional[bytes] = None,
        text_query: Optional[str] = None,
    ) -> tuple[str, str, bytes]:
        """Przetwarza zapytanie głosowe kierowcy."""
        vehicle_context = {
            "dtc_codes": [str(c[0] if isinstance(c, (list, tuple)) else c) for c in self.current_dtcs],
            "rpm": self.telemetry.get("rpm", 0),
            "speed": self.telemetry.get("speed", 0),
            "coolant_temp": self.telemetry.get("coolant_temp", 0),
            "voltage": self.telemetry.get("voltage", 0.0),
        }

        if text_query:
            query, response, out_audio = self.ai.handle_voice_text_command(
                text_query,
                vehicle_context=vehicle_context,
            )
        else:
            query, response, out_audio = self.ai.handle_voice_command(
                audio_data or b"",
                vehicle_context=vehicle_context,
            )

        self.last_voice_query = query
        self.last_voice_response = response
        self.last_voice_audio = out_audio
        self.voice_status_text = f'Odpowiedź wygenerowana dla: "{query}"'
        return query, response, out_audio

    def record_and_handle_voice(self, duration_sec: float = 3.0) -> tuple[str, str, bytes]:
        """Nagrywa dźwięk z mikrofonu przez serwis mowy i przetwarza polecenie."""
        audio = self.ai.voice.speech.record_audio(duration_sec=duration_sec)
        return self.handle_voice_input(audio_data=audio)

    def handle_quick_voice_command(self, cmd_prompt: str) -> tuple[str, str, bytes]:
        """Obsługuje szybkie predefiniowane polecenie asystenta głosowego."""
        return self.handle_voice_input(text_query=cmd_prompt)

    # ---------------------------------------------------------------------
    # Model AI configuration
    # ---------------------------------------------------------------------
    def load_available_models(self) -> None:
        """Pobiera listę dostępnych modeli LLM."""
        self.available_models = list(RECOMMENDED_LLM_MODELS.values())

    def on_model_select(self, model_spec: LLMModelSpec) -> None:
        """Obsługa wybrania modelu LLM."""
        self.current_model_spec = model_spec
        if self.model_downloader.is_model_installed(model_spec.model_id):
            self.model_backend_status = "Zainstalowany (Lokalny plik)"
        elif model_spec.model_id == "qwen3.5-9b-mtp" and "LM Studio" in self.model_backend_status:
            pass  # Pozostaw aktywny status LM Studio
        else:
            self.model_backend_status = "Dostępny (Mock)"
        logger.info(f"Wybrano model: {model_spec.name}")

    def is_model_installed(self, model_id: str) -> bool:
        """Sprawdza, czy plik modelu istnieje lokalnie."""
        return self.model_downloader.is_model_installed(model_id)

    def download_model_async(
        self,
        model_id: str,
        on_progress: Optional[Callable[[int, int, float, float], None]] = None,
        on_complete: Optional[Callable[[bool, Optional[str], Optional[Path]], None]] = None,
    ) -> threading.Thread:
        """Rozpoczyna pobieranie modelu w tle."""
        return self.model_downloader.download_in_background(
            model_id=model_id,
            progress_callback=on_progress,
            completion_callback=on_complete,
        )

    def delete_installed_model(self, model_id: str) -> bool:
        """Usuwa zainstalowany lokalnie plik modelu."""
        return self.model_downloader.delete_model(model_id)

    def get_model_download_progress(self, model_id: str) -> tuple[int, int, float, float]:
        """Zwraca postęp pobierania modelu (pobrane, łączne, procent, prędkość_kbps)."""
        return self.model_downloader.get_progress(model_id)

    # ---------------------------------------------------------------------
    # Speech models configuration
    # ---------------------------------------------------------------------
    def load_available_speech_models(self) -> None:
        """Pobiera listę dostępnych modeli mowy i aktywuje zainstalowany głos Piper TTS."""
        self.available_stt_models = [m for m in RECOMMENDED_SPEECH_MODELS.values() if m.type == "stt"]
        self.available_tts_models = [m for m in RECOMMENDED_SPEECH_MODELS.values() if m.type == "tts"]
        self.current_stt_model_spec = self.available_stt_models[0] if self.available_stt_models else None
        self.current_tts_model_spec = self.available_tts_models[0] if self.available_tts_models else None

        for tts_spec in self.available_tts_models:
            if self.model_downloader.is_model_installed(tts_spec.model_id):
                self.on_tts_model_select(tts_spec)
                break

    def on_stt_model_select(self, model_spec: SpeechModelSpec) -> None:
        """Obsługa wybrania modelu STT."""
        self.current_stt_model_spec = model_spec
        logger.info(f"Wybrano model STT: {model_spec.name}")

    def on_tts_model_select(self, model_spec: SpeechModelSpec) -> None:
        """Obsługa wybrania modelu TTS oraz podpięcie lokalnego backendu Piper."""
        self.current_tts_model_spec = model_spec
        if self.model_downloader.is_model_installed(model_spec.model_id):
            model_path = self.model_downloader.get_model_path(model_spec.model_id)
            self.ai.voice.speech.set_tts_backend(PiperTTSBackend(model_path))
            logger.info(f"Aktywowano Piper TTS: {model_spec.name} ({model_path})")
        else:
            logger.info(f"Wybrano model TTS: {model_spec.name}")

    def toggle_mic_enabled(self, enabled: bool) -> None:
        """Przełącza stan mikrofonu."""
        self.mic_enabled = enabled
        logger.info(f"Mikrofon: {'WŁĄCZONY' if enabled else 'WYŁĄCZONY'}")


class CarDoctorUI(BoxLayout):
    """Nowoczesny pulpit mobilny Kivy z telemetrią na żywo, wykresem trendu, symulatorem i ustawieniami połączeń."""

    def __init__(self, controller: Optional[DashboardController] = None, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self.controller = controller or DashboardController()
        self.controller.load_available_speech_models()  # Inicjalizacja modeli mowy

        self.is_landscape: bool = False
        self.screen_width: float = 800.0
        self.screen_height: float = 600.0

        # Stany interakcji asystenta głosowego (blokada ponownej komendy w trakcie trwania TTS)
        self._voice_command_in_flight: bool = False
        # Mapowanie metryk KPI na etykiety kafelków telemetrii (wypełniane w update_telemetry_ui)
        self._metric_status_labels: dict[str, Any] = {}

        if KIVY_AVAILABLE:
            try:
                Window.clearcolor = COLOR_BG
                Window.bind(size=self._on_window_size)
            except Exception:
                pass
        self.bind(size=self._on_self_size)

        scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        self.content_box = BoxLayout(
            orientation="vertical",
            spacing=14,
            padding=[16, 16, 16, 20],
            size_hint_y=None,
        )
        if hasattr(self.content_box, "setter"):
            self.content_box.bind(minimum_height=self.content_box.setter("height"))

        # ---------------------------------------------------------------------
        # 1. Nagłówek i status połączenia
        # ---------------------------------------------------------------------
        header_card = StyledCard(
            orientation="vertical",
            size_hint_y=None,
            height=75,
            padding=[16, 10, 16, 10],
            spacing=3,
        )
        self.title_label = Label(
            text=icon_text(ICON_CAR, "AI CAR DOCTOR"),
            markup=True,
            font_size="20sp",
            bold=True,
            size_hint_y=None,
            height=26,
            color=(0.95, 0.96, 0.98, 1.0),
        )
        self.status_label = Label(
            text="AI Car Doctor — gotowy do diagnostyki",
            font_size="12sp",
            size_hint_y=None,
            height=20,
            color=COLOR_TEXT_MUTED,
        )
        header_card.add_widget(self.title_label)
        header_card.add_widget(self.status_label)

        # ---------------------------------------------------------------------
        # Pasek szybkiego podglądu parametrów w stylu Car Scanner (Top Quick Status Bar)
        # ---------------------------------------------------------------------
        self.quick_status_bar = StyledCard(
            orientation="horizontal",
            size_hint_y=None,
            height=34,
            padding=[10, 4, 10, 4],
            spacing=6,
            bg_color=(0.08, 0.11, 0.18, 1.0),
        )
        self.bar_obd_status = Label(
            text=icon_text(ICON_BLUETOOTH, "OBD: Rozłączony"),
            markup=True,
            font_size="10sp",
            bold=True,
            color=COLOR_TEXT_MUTED,
            size_hint_x=0.25,
        )
        self.bar_vehicle_profile = Label(
            text=icon_text(ICON_CAR, "Profil: Standard"),
            markup=True,
            font_size="10sp",
            color=COLOR_PRIMARY,
            size_hint_x=0.28,
        )
        self.bar_voltage = Label(
            text=icon_text(ICON_BATTERY, "0.0 V"),
            markup=True,
            font_size="10sp",
            bold=True,
            color=COLOR_SUCCESS,
            size_hint_x=0.17,
        )
        self.bar_speed = Label(
            text=icon_text(ICON_SPEED, "0 km/h"),
            markup=True,
            font_size="10sp",
            bold=True,
            color=(0.06, 0.73, 0.85, 1.0),
            size_hint_x=0.18,
        )
        self.bar_mic = Label(
            text=icon_text(ICON_MIC, "Mic: ON"),
            markup=True,
            font_size="10sp",
            color=COLOR_SUCCESS if self.controller.mic_enabled else COLOR_DANGER,
            size_hint_x=0.14,
        )
        self.quick_status_bar.add_widget(self.bar_obd_status)
        self.quick_status_bar.add_widget(self.bar_vehicle_profile)
        self.quick_status_bar.add_widget(self.bar_voltage)
        self.quick_status_bar.add_widget(self.bar_speed)
        self.quick_status_bar.add_widget(self.bar_mic)

        # ---------------------------------------------------------------------
        # Pasek zakładek w stylu Car Scanner (Tab Navigation Bar)
        # ---------------------------------------------------------------------
        self.tab_nav_bar = GridLayout(cols=6, spacing=TOUCH_SPACING_MIN, size_hint_y=None, height=TOUCH_TARGET_MIN)

        self.btn_tab_dash = Button(
            text=icon_text(ICON_SPEED, "Pulpit"),
            markup=True,
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=COLOR_PRIMARY,
        )
        self.btn_tab_dash.bind(on_press=lambda _b: self.set_active_tab("dashboard"))
        self.tab_nav_bar.add_widget(self.btn_tab_dash)

        self.btn_tab_sensors = Button(
            text=icon_text(ICON_SENSORS, "Sensory"),
            markup=True,
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.16, 0.20, 0.28, 1.0),
        )
        self.btn_tab_sensors.bind(on_press=lambda _b: self.set_active_tab("all_sensors"))
        self.tab_nav_bar.add_widget(self.btn_tab_sensors)

        self.btn_tab_charts = Button(
            text=icon_text(ICON_CHARTS, "Wykresy"),
            markup=True,
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.16, 0.20, 0.28, 1.0),
        )
        self.btn_tab_charts.bind(on_press=lambda _b: self.set_active_tab("charts"))
        self.tab_nav_bar.add_widget(self.btn_tab_charts)

        self.btn_tab_diag = Button(
            text=icon_text(ICON_WARNING, "Diagnoza"),
            markup=True,
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.16, 0.20, 0.28, 1.0),
        )
        self.btn_tab_diag.bind(on_press=lambda _b: self.set_active_tab("diagnostics"))
        self.tab_nav_bar.add_widget(self.btn_tab_diag)

        self.btn_tab_settings = Button(
            text=icon_text(ICON_SETTINGS, "Opcje"),
            markup=True,
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.16, 0.20, 0.28, 1.0),
        )
        self.btn_tab_settings.bind(on_press=lambda _b: self.set_active_tab("settings"))
        self.tab_nav_bar.add_widget(self.btn_tab_settings)

        self.btn_tab_all = Button(
            text=icon_text(ICON_TUNE, "Pełny"),
            markup=True,
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.16, 0.20, 0.28, 1.0),
        )
        self.btn_tab_all.bind(on_press=lambda _b: self.set_active_tab("all"))
        self.tab_nav_bar.add_widget(self.btn_tab_all)

        # Główny kontener na sekcje
        self.tab_container = BoxLayout(
            orientation="vertical",
            spacing=14,
            size_hint_y=None,
        )
        if hasattr(self.tab_container, "setter"):
            self.tab_container.bind(minimum_height=self.tab_container.setter("height"))

        # ---------------------------------------------------------------------
        # A. Modele mowy (STT/TTS)
        # ---------------------------------------------------------------------
        speech_selector_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=TOUCH_SPACING_MIN)
        if hasattr(speech_selector_box, "setter"):
            speech_selector_box.bind(minimum_height=speech_selector_box.setter("height"))
        self.speech_status_label = Label(
            text="◉ STT: Nie wybrano | ▶ TTS: Nie wybrano | Mikrofon: ON",
            size_hint_y=None,
            height=28,
            font_size=12,
            bold=True,
        )
        speech_selector_box.add_widget(self.speech_status_label)

        self.speech_grid = GridLayout(cols=2, spacing=TOUCH_SPACING_MIN, size_hint_y=None)
        if hasattr(self.speech_grid, "setter"):
            self.speech_grid.bind(minimum_height=self.speech_grid.setter("height"))
        self.speech_grid.cols = 2
        self._create_speech_model_cards()
        speech_selector_box.add_widget(self.speech_grid)

        # ---------------------------------------------------------------------
        # B. Modele AI (LLM)
        # ---------------------------------------------------------------------
        model_selector_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=TOUCH_SPACING_MIN)
        if hasattr(model_selector_box, "setter"):
            model_selector_box.bind(minimum_height=model_selector_box.setter("height"))
        self.model_status_label = Label(
            text="◆ Model AI: Nie wybrano",
            size_hint_y=None,
            height=30,
            font_size=14,
            bold=True,
        )
        model_selector_box.add_widget(self.model_status_label)
        self.models_grid = GridLayout(cols=1, spacing=TOUCH_SPACING_MIN, size_hint_y=None)
        if hasattr(self.models_grid, "setter"):
            self.models_grid.bind(minimum_height=self.models_grid.setter("height"))
        self._create_model_cards()
        model_selector_box.add_widget(self.models_grid)

        # ---------------------------------------------------------------------
        # C. Kafelki telemetrii na żywo z Min/Max
        # ---------------------------------------------------------------------
        self.telemetry_container = StyledCard(
            orientation="vertical",
            size_hint_y=None,
            height=265,
            padding=[14, 14, 14, 14],
            spacing=10,
        )
        telemetry_container = self.telemetry_container

        self.grid_telemetry = GridLayout(cols=2, spacing=10, size_hint_y=None, height=155)

        card_rpm = StyledCard(
            orientation="vertical",
            padding=[8, 8, 8, 8],
            bg_color=(0.09, 0.13, 0.20, 1.0),
        )
        card_rpm.add_widget(Label(text="OBROTY", font_size="11sp", color=COLOR_TEXT_MUTED, size_hint_y=None, height=16))
        self.rpm_label = Label(text="Obroty: 0 RPM", font_size="17sp", bold=True, color=(0.06, 0.73, 0.85, 1.0))
        self.rpm_min_max_label = Label(
            text="Min: 0 | Max: 0", font_size="11sp", color=COLOR_TEXT_MUTED, size_hint_y=None, height=14
        )
        card_rpm.add_widget(self.rpm_label)
        card_rpm.add_widget(self.rpm_min_max_label)
        self.grid_telemetry.add_widget(card_rpm)

        card_speed = StyledCard(
            orientation="vertical",
            padding=[8, 8, 8, 8],
            bg_color=(0.09, 0.13, 0.20, 1.0),
        )
        card_speed.add_widget(
            Label(text="PRĘDKOŚĆ", font_size="11sp", color=COLOR_TEXT_MUTED, size_hint_y=None, height=16)
        )
        self.speed_label = Label(text="Prędkość: 0 km/h", font_size="17sp", bold=True, color=(0.06, 0.73, 0.85, 1.0))
        self.speed_min_max_label = Label(
            text="Min: 0 | Max: 0", font_size="11sp", color=COLOR_TEXT_MUTED, size_hint_y=None, height=14
        )
        card_speed.add_widget(self.speed_label)
        card_speed.add_widget(self.speed_min_max_label)
        self.grid_telemetry.add_widget(card_speed)

        card_coolant = StyledCard(
            orientation="vertical",
            padding=[8, 8, 8, 8],
            bg_color=(0.09, 0.13, 0.20, 1.0),
        )
        card_coolant.add_widget(
            Label(text="PŁYN CHŁODZĄCY", font_size="11sp", color=COLOR_TEXT_MUTED, size_hint_y=None, height=16)
        )
        self.coolant_label = Label(text="Temp. płynu: 0 °C", font_size="17sp", bold=True, color=(0.16, 0.80, 0.53, 1.0))
        self.coolant_min_max_label = Label(
            text="Min: 0°C | Max: 0°C", font_size="11sp", color=COLOR_TEXT_MUTED, size_hint_y=None, height=14
        )
        card_coolant.add_widget(self.coolant_label)
        card_coolant.add_widget(self.coolant_min_max_label)
        self.grid_telemetry.add_widget(card_coolant)

        card_volt = StyledCard(
            orientation="vertical",
            padding=[8, 8, 8, 8],
            bg_color=(0.09, 0.13, 0.20, 1.0),
        )
        card_volt.add_widget(
            Label(text="AKUMULATOR", font_size="11sp", color=COLOR_TEXT_MUTED, size_hint_y=None, height=16)
        )
        self.voltage_label = Label(text="Napięcie: 0.0 V", font_size="17sp", bold=True, color=(0.16, 0.80, 0.53, 1.0))
        self.voltage_min_max_label = Label(
            text="Min: 0.0V | Max: 0.0V", font_size="11sp", color=COLOR_TEXT_MUTED, size_hint_y=None, height=14
        )
        card_volt.add_widget(self.voltage_label)
        card_volt.add_widget(self.voltage_min_max_label)
        self.grid_telemetry.add_widget(card_volt)

        telemetry_container.add_widget(self.grid_telemetry)

        self.refresh_telemetry_btn = Button(
            text="↻ Odśwież telemetrię",
            font_size="13sp",
            bold=True,
            size_hint_y=None,
            height=TOUCH_TARGET_MIN,
            background_normal="",
            background_color=(0.20, 0.25, 0.35, 1.0),
        )
        self.refresh_telemetry_btn.bind(on_press=self.on_refresh_telemetry)
        telemetry_container.add_widget(self.refresh_telemetry_btn)

        # ---------------------------------------------------------------------
        # D. Wykres trendu
        # ---------------------------------------------------------------------
        self.chart = TelemetryChart()

        # ---------------------------------------------------------------------
        # E. Panel ustawień połączenia OBD-II
        # ---------------------------------------------------------------------
        settings_card = StyledCard(
            orientation="vertical",
            size_hint_y=None,
            height=215,
            padding=[14, 12, 14, 12],
            spacing=8,
        )

        settings_header = BoxLayout(size_hint_y=None, height=24, spacing=6)
        settings_title = Label(
            text="⚙ USTAWIENIA POŁĄCZENIA OBD-II",
            font_size="13sp",
            bold=True,
            color=COLOR_TEXT_MUTED,
            size_hint_x=0.7,
            halign="left",
            valign="middle",
        )
        settings_header.add_widget(settings_title)
        settings_card.add_widget(settings_header)

        # Szybkie profile połączenia
        # Profile połączenia: 2 kolumny — każdy cel dotykowy >= 44pt, odstęp 8dp (rytm 4/8)
        profiles_grid = GridLayout(
            cols=2,
            spacing=TOUCH_SPACING_MIN,
            size_hint_y=None,
            height=2 * TOUCH_TARGET_MIN + TOUCH_SPACING_MIN,
        )

        self.btn_prof_mobile_bt = Button(
            text="■ Mobile BT",
            font_size="12sp",
            bold=True,
            background_normal="",
            background_color=COLOR_PRIMARY,
        )
        self.btn_prof_mobile_bt.bind(on_press=lambda _b: self.on_select_connection_profile("mobile_bt"))
        profiles_grid.add_widget(self.btn_prof_mobile_bt)

        self.btn_prof_laptop_linux = Button(
            text="■ Linux USB",
            font_size="12sp",
            bold=True,
            background_normal="",
            background_color=(0.18, 0.22, 0.30, 1.0),
        )
        self.btn_prof_laptop_linux.bind(on_press=lambda _b: self.on_select_connection_profile("laptop_usb_linux"))
        profiles_grid.add_widget(self.btn_prof_laptop_linux)

        self.btn_prof_laptop_win = Button(
            text="■ Win COM",
            font_size="12sp",
            bold=True,
            background_normal="",
            background_color=(0.18, 0.22, 0.30, 1.0),
        )
        self.btn_prof_laptop_win.bind(on_press=lambda _b: self.on_select_connection_profile("laptop_usb_win"))
        profiles_grid.add_widget(self.btn_prof_laptop_win)

        self.btn_prof_laptop_bt = Button(
            text="■ Laptop BT",
            font_size="12sp",
            bold=True,
            background_normal="",
            background_color=(0.18, 0.22, 0.30, 1.0),
        )
        self.btn_prof_laptop_bt.bind(on_press=lambda _b: self.on_select_connection_profile("laptop_bt"))
        profiles_grid.add_widget(self.btn_prof_laptop_bt)

        self.btn_prof_auto = Button(
            text="◎ Auto",
            font_size="12sp",
            bold=True,
            background_normal="",
            background_color=(0.18, 0.22, 0.30, 1.0),
        )
        self.btn_prof_auto.bind(on_press=lambda _b: self.on_select_connection_profile("auto"))
        profiles_grid.add_widget(self.btn_prof_auto)

        settings_card.add_widget(profiles_grid)

        # Wiersz konfiguracji portu i prędkości baudrate
        config_row = BoxLayout(size_hint_y=None, height=TOUCH_TARGET_MIN, spacing=TOUCH_SPACING_MIN)
        config_row.add_widget(Label(text="Port / ID:", font_size="12sp", color=COLOR_TEXT_MUTED, size_hint_x=0.25))
        self.port_input = TextInput(
            text="OBDII",
            multiline=False,
            font_size="12sp",
            size_hint_x=0.45,
            background_color=(0.15, 0.20, 0.30, 1.0),
            foreground_color=(1, 1, 1, 1),
        )
        config_row.add_widget(self.port_input)

        self.btn_baud_select = Button(
            text="38400 baud",
            font_size="11sp",
            size_hint_x=0.30,
            background_normal="",
            background_color=(0.20, 0.26, 0.36, 1.0),
        )
        self.btn_baud_select.bind(on_press=self.on_cycle_baudrate)
        config_row.add_widget(self.btn_baud_select)
        settings_card.add_widget(config_row)

        # Wiersz akcji połączenia
        conn_actions = BoxLayout(size_hint_y=None, height=TOUCH_TARGET_MIN, spacing=TOUCH_SPACING_MIN)
        self.connect_btn = Button(
            text="⚡ Połącz z adapterem",
            font_size="12sp",
            bold=True,
            size_hint_x=0.65,
            background_normal="",
            background_color=COLOR_SUCCESS,
        )
        self.connect_btn.bind(on_press=self.on_connect_obd)
        conn_actions.add_widget(self.connect_btn)

        self.disconnect_btn = Button(
            text="Rozłącz",
            font_size="12sp",
            size_hint_x=0.35,
            background_normal="",
            background_color=(0.18, 0.22, 0.30, 1.0),
        )
        self.disconnect_btn.bind(on_press=self.on_disconnect_obd)
        conn_actions.add_widget(self.disconnect_btn)
        settings_card.add_widget(conn_actions)

        # Etykieta statusu połączenia
        self.connection_status_label = Label(
            text="Aktywny profil: ■ Mobile Bluetooth (OBDII, 38400 baud)",
            font_size="11sp",
            color=COLOR_TEXT_MUTED,
            size_hint_y=None,
            height=18,
            halign="left",
            valign="middle",
        )
        settings_card.add_widget(self.connection_status_label)

        # ---------------------------------------------------------------------
        # F. Symulator usterek
        # ---------------------------------------------------------------------
        sim_container = StyledCard(
            orientation="vertical",
            size_hint_y=None,
            height=3 * TOUCH_TARGET_MIN + 2 * TOUCH_SPACING_MIN + 58,
            padding=[14, 12, 14, 12],
            spacing=8,
        )

        sim_header = BoxLayout(size_hint_y=None, height=26, spacing=6)
        sim_title = Label(
            text="▶ SYMULATOR USTEREK (DEMO)",
            font_size="13sp",
            bold=True,
            color=COLOR_TEXT_MUTED,
            size_hint_x=0.55,
            halign="left",
            valign="middle",
        )
        sim_header.add_widget(sim_title)

        self.sim_toggle_btn = Button(
            text="Symulacja: WYŁ",
            font_size="11sp",
            bold=True,
            size_hint_x=0.45,
            background_normal="",
            background_color=(0.18, 0.22, 0.30, 1.0),
        )
        self.sim_toggle_btn.bind(on_press=self.on_toggle_simulation)
        sim_header.add_widget(self.sim_toggle_btn)
        sim_container.add_widget(sim_header)

        scenarios_grid = GridLayout(
            cols=2,
            spacing=TOUCH_SPACING_MIN,
            size_hint_y=None,
            height=3 * TOUCH_TARGET_MIN + 2 * TOUCH_SPACING_MIN,
        )
        self.scenarios_grid = scenarios_grid

        self.btn_scen_clean = Button(
            text="● Czysty (OK)",
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.14, 0.22, 0.25, 1.0),
        )
        self.btn_scen_clean.bind(on_press=lambda _b: self.on_select_scenario("clean"))
        scenarios_grid.add_widget(self.btn_scen_clean)

        self.btn_scen_misfire = Button(
            text="● Misfire P0300",
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.28, 0.22, 0.15, 1.0),
        )
        self.btn_scen_misfire.bind(on_press=lambda _b: self.on_select_scenario("misfire"))
        scenarios_grid.add_widget(self.btn_scen_misfire)

        self.btn_scen_overheat = Button(
            text="● Przegrzanie P0217",
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.32, 0.14, 0.18, 1.0),
        )
        self.btn_scen_overheat.bind(on_press=lambda _b: self.on_select_scenario("overheat"))
        scenarios_grid.add_widget(self.btn_scen_overheat)

        self.btn_scen_lean = Button(
            text="● Uboga P0171",
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.25, 0.20, 0.14, 1.0),
        )
        self.btn_scen_lean.bind(on_press=lambda _b: self.on_select_scenario("lean_mix"))
        scenarios_grid.add_widget(self.btn_scen_lean)

        self.btn_scen_volt = Button(
            text="⚡ Akumulator P0562",
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.24, 0.16, 0.22, 1.0),
        )
        self.btn_scen_volt.bind(on_press=lambda _b: self.on_select_scenario("low_voltage"))
        scenarios_grid.add_widget(self.btn_scen_volt)

        sim_container.add_widget(scenarios_grid)

        # ---------------------------------------------------------------------
        # G. Raport diagnostyczny AI
        # ---------------------------------------------------------------------
        self.report_card = StyledCard(
            orientation="vertical",
            size_hint_y=None,
            padding=[16, 14, 16, 14],
            spacing=8,
        )
        if hasattr(self.report_card, "setter"):
            self.report_card.bind(minimum_height=self.report_card.setter("height"))

        report_title = Label(
            text="◎ ANALIZA DIAGNOSTYCZNA AI",
            font_size="13sp",
            bold=True,
            size_hint_y=None,
            height=20,
            color=COLOR_TEXT_MUTED,
        )
        self.report_card.add_widget(report_title)

        self.urgency_badge = Label(
            text="[ Status AI: Brak aktywnego raportu ]",
            font_size="13sp",
            bold=True,
            size_hint_y=None,
            height=28,
            color=COLOR_SUCCESS,
        )
        self.report_card.add_widget(self.urgency_badge)

        self.report_summary_label = Label(
            text=f"Brak wykrytych usterek.\n\n{DISCLAIMER_TEXT}",
            font_size="12sp",
            size_hint_y=None,
            height=80,
            halign="left",
            valign="top",
            color=(0.88, 0.90, 0.94, 1.0),
        )
        if KIVY_AVAILABLE and hasattr(self.report_summary_label, "bind"):
            self.report_summary_label.bind(
                width=lambda inst, w: setattr(inst, "text_size", (w, None)),
                texture_size=lambda inst, ts: setattr(inst, "height", max(40, ts[1] + 8)),
            )
        self.report_card.add_widget(self.report_summary_label)

        # ---------------------------------------------------------------------
        # H. Asystent głosowy
        # ---------------------------------------------------------------------
        self.voice_card = StyledCard(
            orientation="vertical",
            size_hint_y=None,
            padding=[16, 14, 16, 14],
            spacing=8,
        )
        if hasattr(self.voice_card, "setter"):
            self.voice_card.bind(minimum_height=self.voice_card.setter("height"))

        voice_header = BoxLayout(orientation="horizontal", size_hint_y=None, height=28)
        voice_title = Label(
            text="◉ ASYSTENT GŁOSOWY KIEROWCY (HANDS-FREE)",
            font_size="13sp",
            bold=True,
            halign="left",
            color=COLOR_VOICE,
        )
        voice_header.add_widget(voice_title)
        self.voice_card.add_widget(voice_header)

        # Siatka 6 szybkich poleceń głosowych
        quick_grid = GridLayout(
            cols=2,
            spacing=TOUCH_SPACING_MIN,
            size_hint_y=None,
            height=3 * TOUCH_TARGET_MIN + 2 * TOUCH_SPACING_MIN,
        )
        self.quick_grid = quick_grid

        self.btn_cmd_temp = Button(
            text="◉ Temp. cieczy",
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.20, 0.22, 0.32, 1.0),
        )
        self.btn_cmd_temp.bind(
            on_press=lambda _b: self.on_quick_voice_command("Jaka jest temperatura płynu chłodzącego?")
        )
        quick_grid.add_widget(self.btn_cmd_temp)

        self.btn_cmd_volt = Button(
            text="⚡ Akumulator",
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.20, 0.22, 0.32, 1.0),
        )
        self.btn_cmd_volt.bind(on_press=lambda _b: self.on_quick_voice_command("Jakie jest napięcie akumulatora?"))
        quick_grid.add_widget(self.btn_cmd_volt)

        self.btn_cmd_dtc = Button(
            text="⚠ Błędy DTC",
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.20, 0.22, 0.32, 1.0),
        )
        self.btn_cmd_dtc.bind(on_press=lambda _b: self.on_quick_voice_command("Jakie mam błędy?"))
        quick_grid.add_widget(self.btn_cmd_dtc)

        self.btn_cmd_safe = Button(
            text="◆ Czy jechać?",
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.20, 0.22, 0.32, 1.0),
        )
        self.btn_cmd_safe.bind(on_press=lambda _b: self.on_quick_voice_command("Czy mogę bezpiecznie jechać dalej?"))
        quick_grid.add_widget(self.btn_cmd_safe)

        self.btn_cmd_speed = Button(
            text="▶ Prędkość/RPM",
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.20, 0.22, 0.32, 1.0),
        )
        self.btn_cmd_speed.bind(
            on_press=lambda _b: self.on_quick_voice_command("Z jaką prędkością jadę i jakie mam obroty?")
        )
        quick_grid.add_widget(self.btn_cmd_speed)

        self.btn_cmd_help = Button(
            text="? Pomoc",
            font_size="11sp",
            bold=True,
            background_normal="",
            background_color=(0.20, 0.22, 0.32, 1.0),
        )
        self.btn_cmd_help.bind(on_press=lambda _b: self.on_quick_voice_command("Pomoc - jakie komendy mogę wydać?"))
        quick_grid.add_widget(self.btn_cmd_help)

        self.voice_card.add_widget(quick_grid)

        # Pasek szybkich akcji asystenta: powtórzenie odpowiedzi + szybkie zapytanie
        voice_action_row = BoxLayout(orientation="horizontal", spacing=8, size_hint_y=None, height=44)
        self.btn_voice_repeat = Button(
            text="◉ Powtórz ostatnią odpowiedź",
            font_size="12sp",
            bold=True,
            size_hint_x=0.55,
            background_normal="",
            background_color=(0.35, 0.18, 0.62, 1.0),
        )
        self.btn_voice_repeat.bind(on_press=self.on_voice_repeat)
        voice_action_row.add_widget(self.btn_voice_repeat)

        self.btn_voice_assist_quick = Button(
            text="◉ Zapytaj asystenta",
            font_size="12sp",
            bold=True,
            size_hint_x=0.45,
            background_normal="",
            background_color=COLOR_VOICE,
        )
        self.btn_voice_assist_quick.bind(on_press=self.on_voice_assistant)
        voice_action_row.add_widget(self.btn_voice_assist_quick)
        self.voice_card.add_widget(voice_action_row)

        # Wiersz interakcji na żywo
        voice_live_row = BoxLayout(
            orientation="horizontal",
            spacing=TOUCH_SPACING_MIN,
            size_hint_y=None,
            height=TOUCH_TARGET_MIN,
        )

        self.btn_voice_record = Button(
            text="◉ Nagraj (3s)",
            font_size="12sp",
            bold=True,
            size_hint_x=0.35,
            background_normal="",
            background_color=COLOR_VOICE,
        )
        self.btn_voice_record.bind(on_press=self.on_voice_record_button)
        voice_live_row.add_widget(self.btn_voice_record)

        self.voice_custom_input = TextInput(
            hint_text="Wpisz komendę lub pytanie...",
            text="",
            multiline=False,
            font_size="12sp",
            size_hint_x=0.45,
            background_color=(0.10, 0.14, 0.20, 1.0),
            foreground_color=(1.0, 1.0, 1.0, 1.0),
        )
        voice_live_row.add_widget(self.voice_custom_input)

        self.btn_voice_send = Button(
            text="Zapytaj",
            font_size="12sp",
            bold=True,
            size_hint_x=0.20,
            background_normal="",
            background_color=COLOR_PRIMARY,
        )
        self.btn_voice_send.bind(on_press=self.on_send_custom_voice_query)
        voice_live_row.add_widget(self.btn_voice_send)
        self.voice_card.add_widget(voice_live_row)

        # Etykiety statusu i odpowiedzi asystenta
        mic_info = self.controller.get_microphone_status()
        init_mic_msg = (
            f"Gotowy - mikrofon aktywny ({mic_info['device_name']})"
            if mic_info.get("is_live")
            else "Gotowy (mikrofon niedostępny na PC - wpisz pytanie w polu tekstowym)"
        )
        self.voice_status_label = Label(
            text=init_mic_msg,
            font_size="11sp",
            size_hint_y=None,
            height=24,
            halign="left",
            valign="middle",
            color=COLOR_TEXT_MUTED,
        )
        if KIVY_AVAILABLE and hasattr(self.voice_status_label, "bind"):
            self.voice_status_label.bind(
                width=lambda inst, w: setattr(inst, "text_size", (w, None)),
                texture_size=lambda inst, ts: setattr(inst, "height", max(20, ts[1] + 4)),
            )
        self.voice_card.add_widget(self.voice_status_label)

        self.voice_response_label = Label(
            text="Wybierz polecenie powyżej, aby usłyszeć odpowiedź asystenta mowy.",
            font_size="11sp",
            size_hint_y=None,
            height=60,
            halign="left",
            valign="top",
            color=(0.90, 0.92, 0.96, 1.0),
        )
        if KIVY_AVAILABLE and hasattr(self.voice_response_label, "bind"):
            self.voice_response_label.bind(
                width=lambda inst, w: setattr(inst, "text_size", (w, None)),
                texture_size=lambda inst, ts: setattr(inst, "height", max(40, ts[1] + 8)),
            )
        self.voice_card.add_widget(self.voice_response_label)

        # ---------------------------------------------------------------------
        # I. Przyciski akcji diagnostycznych i logowania
        # ---------------------------------------------------------------------
        self.scan_btn = Button(
            text="◎ Skanuj błędy OBD i diagnozuj AI",
            font_size="14sp",
            bold=True,
            size_hint_y=None,
            height=44,
            background_normal="",
            background_color=COLOR_PRIMARY,
        )
        self.scan_btn.bind(on_press=self.on_scan_errors)

        self.voice_btn = Button(
            text="◉ Asystent głosowy (Zapytaj AI)",
            font_size="14sp",
            bold=True,
            size_hint_y=None,
            height=44,
            background_normal="",
            background_color=COLOR_VOICE,
        )
        self.voice_btn.bind(on_press=self.on_voice_assistant)

        logging_row = BoxLayout(orientation="horizontal", spacing=8, size_hint_y=None, height=44)
        self.btn_toggle_logging = Button(
            text="● Rejestruj trasę: WYŁ",
            font_size="13sp",
            bold=True,
            size_hint_x=0.55,
            background_normal="",
            background_color=(0.18, 0.22, 0.30, 1.0),
        )
        self.btn_toggle_logging.bind(on_press=self.on_toggle_logging)
        logging_row.add_widget(self.btn_toggle_logging)

        self.btn_export_csv = Button(
            text="◆ Eksportuj CSV",
            font_size="13sp",
            bold=True,
            size_hint_x=0.33,
            background_normal="",
            background_color=(0.14, 0.28, 0.22, 1.0),
        )
        self.btn_export_csv.bind(on_press=self.on_export_csv)
        logging_row.add_widget(self.btn_export_csv)

        # F3: Przycisk raportu anomalii z rankingiem
        self.btn_anomaly_report = Button(
            text="📊 Raport anomalii",
            font_size="12sp",
            bold=True,
            size_hint_x=0.67,
            background_normal="",
            background_color=(0.35, 0.18, 0.45, 1.0),
        )
        self.btn_anomaly_report.bind(on_press=self.on_generate_anomaly_report)
        logging_row.add_widget(self.btn_anomaly_report)

        agent_mode_row = BoxLayout(orientation="horizontal", spacing=8, size_hint_y=None, height=44)
        mode_titles = {
            "live": "● Agent: Na żywo",
            "post_trip_eco": "⚡ Agent: EKO (Bateria)",
            "ask_user": "? Agent: Pytaj",
        }
        current_m = self.controller.get_agent_mode()
        self.btn_agent_mode = Button(
            text=mode_titles.get(current_m, "◆ Agent: Tryb"),
            font_size="12sp",
            bold=True,
            size_hint_x=0.55,
            background_normal="",
            background_color=COLOR_SUCCESS if current_m == "post_trip_eco" else COLOR_PRIMARY,
        )
        self.btn_agent_mode.bind(on_press=self.on_toggle_agent_mode)
        agent_mode_row.add_widget(self.btn_agent_mode)

        self.btn_post_trip_report = Button(
            text="▲ Raport z trasy",
            font_size="12sp",
            bold=True,
            size_hint_x=0.45,
            background_normal="",
            background_color=(0.22, 0.28, 0.38, 1.0),
        )
        self.btn_post_trip_report.bind(on_press=self.on_generate_post_trip_report)
        agent_mode_row.add_widget(self.btn_post_trip_report)

        # Przełączniki F1/F4/F5: oszczędzanie baterii, predykcyjne ostrzeżenia, auto-scan DTC
        toggles_row = BoxLayout(orientation="horizontal", spacing=8, size_hint_y=None, height=44)

        self.btn_battery_saver = Button(
            text=(
                "🔋 Baterie: WŁ" if self.controller.preferences_mgr.profile.battery_saver_enabled else "🔋 Baterie: WYŁ"
            ),
            font_size="11sp",
            bold=True,
            size_hint_x=0.33,
            background_normal="",
            background_color=COLOR_SUCCESS
            if self.controller.preferences_mgr.profile.battery_saver_enabled
            else (0.18, 0.22, 0.30, 1.0),
        )
        self.btn_battery_saver.bind(on_press=self.on_toggle_battery_saver)
        toggles_row.add_widget(self.btn_battery_saver)

        self.btn_predictive_warnings = Button(
            text=(
                "🔮 Predykcyjne: WŁ"
                if self.controller.preferences_mgr.profile.predictive_warnings_enabled
                else "🔮 Predykcyjne: WYŁ"
            ),
            font_size="11sp",
            bold=True,
            size_hint_x=0.33,
            background_normal="",
            background_color=COLOR_SUCCESS
            if self.controller.preferences_mgr.profile.predictive_warnings_enabled
            else (0.18, 0.22, 0.30, 1.0),
        )
        self.btn_predictive_warnings.bind(on_press=self.on_toggle_predictive_warnings)
        toggles_row.add_widget(self.btn_predictive_warnings)

        self.btn_auto_dtc_scan = Button(
            text=(
                "🔍 Auto-skan: WŁ"
                if self.controller.preferences_mgr.profile.auto_dtc_scan_enabled
                else "🔍 Auto-skan: WYŁ"
            ),
            font_size="11sp",
            bold=True,
            size_hint_x=0.34,
            background_normal="",
            background_color=COLOR_SUCCESS
            if self.controller.preferences_mgr.profile.auto_dtc_scan_enabled
            else (0.18, 0.22, 0.30, 1.0),
        )
        self.btn_auto_dtc_scan.bind(on_press=self.on_toggle_auto_dtc_scan)
        toggles_row.add_widget(self.btn_auto_dtc_scan)

        # logging_card zostanie zdefiniowany później (linia ~2614), toggles_row tam dodany

        self.clear_btn = Button(
            text="✕ Skasuj kody błędów DTC",
            font_size="14sp",
            bold=True,
            size_hint_y=None,
            height=44,
            background_normal="",
            background_color=(0.18, 0.22, 0.30, 1.0),
        )
        self.clear_btn.bind(on_press=self.on_clear_dtc)

        # ---------------------------------------------------------------------
        # BUDOWANIE SEKCJI (CAR SCANNER MODULAR SCREENS)
        # ---------------------------------------------------------------------

        # 1. Sekcja Pulpit (Dashboard)
        self.section_dashboard = BoxLayout(orientation="vertical", spacing=12, size_hint_y=None)
        if hasattr(self.section_dashboard, "setter"):
            self.section_dashboard.bind(minimum_height=self.section_dashboard.setter("height"))
        self.section_dashboard.add_widget(telemetry_container)
        self.dial_rpm = DialGaugeWidget("rpm")
        self.section_dashboard.add_widget(self.dial_rpm)
        self.section_dashboard.add_widget(sim_container)

        # 2. Sekcja Wszystkie sensory (All Sensors - Live Data)
        self.section_all_sensors = StyledCard(
            orientation="vertical",
            size_hint_y=None,
            height=500,
            padding=[14, 12, 14, 12],
            spacing=8,
        )
        sensors_hdr = BoxLayout(size_hint_y=None, height=26, spacing=6)
        sensors_hdr.add_widget(
            Label(
                text="▲ WSZYSTKIE CZUJNIKI (LIVE DATA)",
                font_size="13sp",
                bold=True,
                color=COLOR_TEXT_MUTED,
                size_hint_x=0.6,
                halign="left",
            )
        )
        self.btn_refresh_all_sensors = Button(
            text="↻ Odśwież listę",
            font_size="11sp",
            bold=True,
            size_hint_x=0.4,
            background_normal="",
            background_color=(0.18, 0.22, 0.30, 1.0),
        )
        self.btn_refresh_all_sensors.bind(on_press=lambda _b: self.update_all_sensors_ui())
        sensors_hdr.add_widget(self.btn_refresh_all_sensors)
        self.section_all_sensors.add_widget(sensors_hdr)

        search_box = BoxLayout(size_hint_y=None, height=TOUCH_TARGET_MIN, spacing=TOUCH_SPACING_MIN)
        self.sensor_search_input = TextInput(
            hint_text="◎ Filtruj sensory (np. rpm, ciecz, boost, olej, PID)...",
            multiline=False,
            font_size="12sp",
            background_color=(0.10, 0.14, 0.20, 1.0),
            foreground_color=(1.0, 1.0, 1.0, 1.0),
        )
        self.sensor_search_input.bind(text=self.on_sensor_search_change)
        search_box.add_widget(self.sensor_search_input)
        self.section_all_sensors.add_widget(search_box)

        sensors_scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        self.all_sensors_grid = GridLayout(cols=2, spacing=8, size_hint_y=None)
        if hasattr(self.all_sensors_grid, "setter"):
            self.all_sensors_grid.bind(minimum_height=self.all_sensors_grid.setter("height"))
        sensors_scroll.add_widget(self.all_sensors_grid)
        self.section_all_sensors.add_widget(sensors_scroll)

        # 3. Sekcja Wykresy (Charts)
        self.section_charts = BoxLayout(orientation="vertical", spacing=12, size_hint_y=None)
        if hasattr(self.section_charts, "setter"):
            self.section_charts.bind(minimum_height=self.section_charts.setter("height"))
        self.section_charts.add_widget(self.chart)

        # 4. Sekcja Diagnostyka & AI (Diagnostics)
        self.section_diagnostics = BoxLayout(orientation="vertical", spacing=12, size_hint_y=None)
        if hasattr(self.section_diagnostics, "setter"):
            self.section_diagnostics.bind(minimum_height=self.section_diagnostics.setter("height"))
        self.section_diagnostics.add_widget(self.report_card)
        self.section_diagnostics.add_widget(self.voice_card)

        self.dtc_lookup_card = StyledCard(
            orientation="vertical",
            size_hint_y=None,
            padding=[16, 14, 16, 14],
            spacing=8,
        )
        if hasattr(self.dtc_lookup_card, "setter"):
            self.dtc_lookup_card.bind(minimum_height=self.dtc_lookup_card.setter("height"))

        self.dtc_lookup_card.add_widget(
            Label(
                text=icon_text(ICON_BUILD, "BAZA KODÓW DTC (P0xxx) — SZCZEGÓŁY I RADY"),
                markup=True,
                font_size="13sp",
                bold=True,
                size_hint_y=None,
                height=22,
                color=COLOR_PRIMARY,
            )
        )
        lookup_row = BoxLayout(
            orientation="horizontal",
            spacing=TOUCH_SPACING_MIN,
            size_hint_y=None,
            height=TOUCH_TARGET_MIN,
        )
        self.dtc_lookup_input = TextInput(
            hint_text="Wpisz kod (np. P0128, P0300, P0562)...",
            multiline=False,
            font_size="12sp",
            size_hint_x=0.50,
            background_color=(0.10, 0.14, 0.20, 1.0),
            foreground_color=(1.0, 1.0, 1.0, 1.0),
        )
        self.btn_dtc_lookup = Button(
            text="◎ Sprawdź",
            font_size="12sp",
            bold=True,
            size_hint_x=0.25,
            background_normal="",
            background_color=COLOR_PRIMARY,
        )
        self.btn_dtc_lookup.bind(on_press=lambda _b: self.on_dtc_lookup(allow_web=False))
        self.btn_dtc_web_lookup = Button(
            text="↻ WWW",
            font_size="12sp",
            bold=True,
            size_hint_x=0.25,
            background_normal="",
            background_color=(0.18, 0.24, 0.34, 1.0),
        )
        self.btn_dtc_web_lookup.bind(on_press=lambda _b: self.on_dtc_lookup(allow_web=True))
        lookup_row.add_widget(self.dtc_lookup_input)
        lookup_row.add_widget(self.btn_dtc_lookup)
        lookup_row.add_widget(self.btn_dtc_web_lookup)
        self.dtc_lookup_card.add_widget(lookup_row)

        self.dtc_lookup_result_label = Label(
            text="Wpisz dowolny kod OBD-II (np. P0128, P0335, P0524), aby zobaczyć opis, przyczyny i rady.",
            font_size="11sp",
            size_hint_y=None,
            height=48,
            halign="left",
            valign="top",
            color=(0.88, 0.90, 0.94, 1.0),
        )
        if KIVY_AVAILABLE and hasattr(self.dtc_lookup_result_label, "bind"):
            self.dtc_lookup_result_label.bind(
                width=lambda inst, w: setattr(inst, "text_size", (w, None)),
                texture_size=lambda inst, ts: setattr(inst, "height", max(40, ts[1] + 8)),
            )
        self.dtc_lookup_card.add_widget(self.dtc_lookup_result_label)
        self.section_diagnostics.add_widget(self.dtc_lookup_card)

        diag_actions_card = StyledCard(
            orientation="vertical",
            size_hint_y=None,
            height=145,
            padding=[14, 12, 14, 12],
            spacing=8,
        )
        diag_actions_card.add_widget(self.scan_btn)
        diag_actions_card.add_widget(self.voice_btn)
        diag_actions_card.add_widget(self.clear_btn)
        self.section_diagnostics.add_widget(diag_actions_card)

        # 5. Sekcja Ustawienia (Settings)
        self.section_settings = BoxLayout(orientation="vertical", spacing=12, size_hint_y=None)
        if hasattr(self.section_settings, "setter"):
            self.section_settings.bind(minimum_height=self.section_settings.setter("height"))
        self.section_settings.add_widget(settings_card)
        self.section_settings.add_widget(speech_selector_box)
        self.section_settings.add_widget(model_selector_box)

        logging_card = StyledCard(
            orientation="vertical",
            size_hint_y=None,
            height=172,
            padding=[14, 12, 14, 12],
            spacing=8,
        )
        logging_card.add_widget(logging_row)
        logging_card.add_widget(agent_mode_row)
        logging_card.add_widget(toggles_row)  # F1/F4/F5 toggles
        self.section_settings.add_widget(logging_card)

        # Dołączenie stałych elementów do content_box
        self.content_box.add_widget(header_card)
        self.content_box.add_widget(self.quick_status_bar)
        self.content_box.add_widget(self.tab_nav_bar)
        self.content_box.add_widget(self.tab_container)

        # Domyślnie aktywuj pulpit
        self.set_active_tab("dashboard")

        scroll.add_widget(self.content_box)
        self.add_widget(scroll)

        # Inicjalne odświeżenie danych telemetrii
        self.update_telemetry_ui()

        # Przycisk włącz/wyłącz mikrofon (cel dotykowy >= 44pt/48dp)
        self.mic_btn = Button(
            text="◉ Mikrofon: ON",
            size_hint_y=None,
            height=TOUCH_TARGET_MIN,
            font_size="12sp",
            bold=True,
            color=COLOR_SUCCESS if self.controller.mic_enabled else COLOR_DANGER,
        )
        self.mic_btn.bind(on_press=self.on_toggle_mic)
        self.add_widget(self.mic_btn)

    def _create_speech_model_cards(self) -> None:
        """Tworzy karty dla modeli STT i TTS."""
        stt_col = GridLayout(cols=1, spacing=TOUCH_SPACING_MIN, size_hint_y=None)
        if hasattr(stt_col, "setter"):
            stt_col.bind(minimum_height=stt_col.setter("height"))
        for model in self.controller.available_stt_models:
            card = self._create_speech_card(model, "STT")
            stt_col.add_widget(card)

        tts_col = GridLayout(cols=1, spacing=TOUCH_SPACING_MIN, size_hint_y=None)
        if hasattr(tts_col, "setter"):
            tts_col.bind(minimum_height=tts_col.setter("height"))
        for model in self.controller.available_tts_models:
            card = self._create_speech_card(model, "TTS")
            tts_col.add_widget(card)

        self.speech_grid.add_widget(stt_col)
        self.speech_grid.add_widget(tts_col)

    def _create_speech_card(self, model: Any, model_type: str) -> BoxLayout:
        """Tworzy kartę modelu mowy."""
        card = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=3 * TOUCH_TARGET_MIN + 2 * TOUCH_SPACING_MIN + 64,
            spacing=TOUCH_SPACING_MIN,
        )

        name_label = Label(
            text=model.name,
            size_hint_y=None,
            height=20,
            font_size=12,
            bold=True,
        )
        is_inst = self.controller.is_model_installed(model.model_id)
        status_tag = "✓ Zainstalowany" if is_inst else "▼ Do pobrania"
        spec_label = Label(
            text=f"■ {model.size_mb} MB | ◆ {model.ram_required_mb} MB | {status_tag}",
            size_hint_y=None,
            height=16,
            font_size=11,
        )
        desc_label = Label(
            text=model.description[:50] + "..." if len(model.description) > 50 else model.description,
            size_hint_y=None,
            height=16,
            font_size=10,
            color=COLOR_TEXT_MUTED,
        )
        card.add_widget(name_label)
        card.add_widget(spec_label)
        card.add_widget(desc_label)

        if model.model_id in HUGGINGFACE_MODEL_REGISTRY:
            dl_btn = Button(
                text="✕ Usuń" if is_inst else f"▼ Pobierz ({model.size_mb} MB)",
                size_hint_y=None,
                height=TOUCH_TARGET_MIN,
                font_size=11,
                background_normal="",
                background_color=COLOR_DANGER if is_inst else (0.15, 0.35, 0.25, 1.0),
            )
            dl_btn.user_data = model
            dl_btn.bind(on_press=self._on_speech_download_press)
            card.add_widget(dl_btn)

        btn = Button(
            text=f"Wybierz {model_type}",
            size_hint_y=None,
            height=TOUCH_TARGET_MIN,
            font_size=11,
        )
        btn.bind(on_press=self._on_speech_card_press)
        btn.user_data = (model, model_type)
        card.add_widget(btn)

        return card

    def _on_speech_download_press(self, btn: Button) -> None:
        """Obsługa pobierania lub usuwania modelu mowy z Hugging Face."""
        model = getattr(btn, "user_data", None)
        if not model:
            return
        model_id = model.model_id if hasattr(model, "model_id") else str(model)
        if self.controller.is_model_installed(model_id):
            self.controller.delete_installed_model(model_id)
            btn.text = f"▼ Pobierz ({model.size_mb} MB)"
            btn.background_color = (0.15, 0.35, 0.25, 1.0)
            self.speech_status_label.text = f"✕ Usunięto model mowy: {model.name}"
        else:
            btn.text = "↻ Pobieranie..."
            btn.disabled = True

            def _progress(bytes_dl: int, total: int, pct: float, speed: float) -> None:
                btn.text = f"↻ {pct:.1f}% ({speed:.0f} KB/s)"

            def _complete(success: bool, err: Optional[str], path: Optional[Path]) -> None:
                btn.disabled = False
                if success:
                    btn.text = "✕ Usuń"
                    btn.background_color = COLOR_DANGER
                    self.speech_status_label.text = f"✓ Zainstalowano model: {model.name}"
                else:
                    btn.text = "⚠ Błąd pobierania"
                    btn.background_color = COLOR_DANGER
                    self.speech_status_label.text = f"⚠ Błąd: {err}"

            self.controller.download_model_async(
                model_id=model_id,
                on_progress=_progress,
                on_complete=_complete,
            )

    def _on_speech_card_press(self, _btn: Button) -> None:
        """Obsługa kliknięcia w kartę modelu mowy."""
        model, model_type = _btn.user_data
        if model_type == "STT":
            self.controller.on_stt_model_select(model)
            self.speech_status_label.text = f"◉ STT: {model.name} | ▶ TTS: {self.controller.current_tts_model_spec.name if self.controller.current_tts_model_spec else 'Nie wybrano'} | Mikrofon: {'ON' if self.controller.mic_enabled else 'OFF'}"
        else:
            self.controller.on_tts_model_select(model)
            self.speech_status_label.text = f"◉ STT: {self.controller.current_stt_model_spec.name if self.controller.current_stt_model_spec else 'Nie wybrano'} | ▶ TTS: {model.name} | Mikrofon: {'ON' if self.controller.mic_enabled else 'OFF'}"

    def _create_model_cards(self) -> None:
        """Tworzy karty dla każdego dostępnego modelu LLM."""
        for model in self.controller.available_models:
            # Karta modelu
            model_card = BoxLayout(
                orientation="vertical",
                size_hint_y=None,
                height=3 * TOUCH_TARGET_MIN + 2 * TOUCH_SPACING_MIN + 66,
                spacing=TOUCH_SPACING_MIN,
            )

            # Nazwa modelu
            model_name_label = Label(
                text=model.name,
                size_hint_y=None,
                height=24,
                font_size=13,
                bold=True,
            )

            # Specyfikacja (rozmiar, RAM)
            is_inst = self.controller.is_model_installed(model.model_id)
            status_tag = (
                "✓ Zainstalowany"
                if is_inst
                else ("■ LM Studio" if model.model_id == "qwen3.5-9b-mtp" else "▼ Do pobrania")
            )
            spec_label = Label(
                text=f"■ {model.size_mb} MB | ◆ {model.ram_required_mb} MB RAM | {status_tag}",
                size_hint_y=None,
                height=18,
                font_size=11,
            )

            # Rekomendacja
            rec_label = Label(
                text=self._get_recommendation_text(model),
                size_hint_y=None,
                height=16,
                font_size=10,
                color=COLOR_TEXT_MUTED,
            )

            model_card.add_widget(model_name_label)
            model_card.add_widget(spec_label)
            model_card.add_widget(rec_label)

            if model.model_id in HUGGINGFACE_MODEL_REGISTRY:
                dl_btn = Button(
                    text="✕ Usuń" if is_inst else f"▼ Pobierz ({model.size_mb} MB)",
                    size_hint_y=None,
                    height=TOUCH_TARGET_MIN,
                    font_size=11,
                    background_normal="",
                    background_color=COLOR_DANGER if is_inst else (0.15, 0.35, 0.25, 1.0),
                )
                dl_btn.user_data = model
                dl_btn.bind(on_press=self._on_model_download_press)
                model_card.add_widget(dl_btn)

            # Przycisk wyboru
            select_btn = Button(
                text="Wybierz",
                size_hint_y=None,
                height=TOUCH_TARGET_MIN,
                font_size=12,
            )
            select_btn.bind(on_press=self._on_model_card_press)
            select_btn.user_data = model  # Przechowujemy obiekt modelu
            model_card.add_widget(select_btn)

            self.models_grid.add_widget(model_card)

    def _on_model_download_press(self, btn: Button) -> None:
        """Obsługa pobierania lub usuwania modelu LLM z Hugging Face."""
        model = getattr(btn, "user_data", None)
        if not model:
            return
        model_id = model.model_id if hasattr(model, "model_id") else str(model)
        if self.controller.is_model_installed(model_id):
            self.controller.delete_installed_model(model_id)
            btn.text = f"▼ Pobierz ({model.size_mb} MB)"
            btn.background_color = (0.15, 0.35, 0.25, 1.0)
            self.model_status_label.text = f"✕ Usunięto model: {model.name}"
            self.model_status_label.color = COLOR_TEXT_MUTED
        else:
            btn.text = "↻ Pobieranie..."
            btn.disabled = True

            def _progress(bytes_dl: int, total: int, pct: float, speed: float) -> None:
                btn.text = f"↻ {pct:.1f}% ({speed:.0f} KB/s)"

            def _complete(success: bool, err: Optional[str], path: Optional[Path]) -> None:
                btn.disabled = False
                if success:
                    btn.text = "✕ Usuń"
                    btn.background_color = COLOR_DANGER
                    self.model_status_label.text = f"✓ Zainstalowano model: {model.name}"
                    self.model_status_label.color = COLOR_SUCCESS
                else:
                    btn.text = "⚠ Błąd pobierania"
                    btn.background_color = COLOR_DANGER
                    self.model_status_label.text = f"⚠ Błąd: {err}"
                    self.model_status_label.color = COLOR_DANGER

            self.controller.download_model_async(
                model_id=model_id,
                on_progress=_progress,
                on_complete=_complete,
            )

    def _get_recommendation_text(self, model: LLMModelSpec) -> str:
        """Zwraca tekst rekomendacji dla modelu."""
        rec = model.recommended_for
        if rec == "mobile_ultra_light":
            return "▲ Dla starszych telefonów"
        elif rec == "mobile_standard":
            return "★ Zalecany domyślny"
        elif rec == "mobile_high_end":
            return "★ Najlepszy polski"
        return rec

    def _on_model_card_press(self, _btn: Button) -> None:
        """Obsługa kliknięcia w kartę modelu."""
        model = _btn.user_data
        if model:
            self.controller.on_model_select(model)
            self.model_status_label.text = f"◆ Model AI: {model.name}"
            self.model_status_label.color = COLOR_SUCCESS
        else:
            self.model_status_label.text = "◆ Model AI: Nie wybrano"
            self.model_status_label.color = COLOR_TEXT_MUTED

    def on_toggle_mic(self, _btn: Button) -> None:
        """Obsługa przycisku włącz/wyłącz mikrofon."""
        self.controller.toggle_mic_enabled(not self.controller.mic_enabled)
        new_text = "◉ Mikrofon: ON" if self.controller.mic_enabled else "◉ Mikrofon: OFF"
        new_color = COLOR_SUCCESS if self.controller.mic_enabled else COLOR_DANGER
        self.mic_btn.text = new_text
        self.mic_btn.color = new_color

    def set_active_tab(self, tab_name: str) -> None:
        """Przełącza aktywny widok w stylu zakładek Car Scanner."""
        self.active_tab = tab_name
        self.tab_container.clear_widgets()

        tab_buttons = {
            "dashboard": self.btn_tab_dash,
            "all_sensors": self.btn_tab_sensors,
            "charts": self.btn_tab_charts,
            "diagnostics": self.btn_tab_diag,
            "settings": self.btn_tab_settings,
            "all": self.btn_tab_all,
        }
        for name, btn in tab_buttons.items():
            if name == tab_name:
                btn.background_color = COLOR_PRIMARY
            else:
                btn.background_color = (0.16, 0.20, 0.28, 1.0)

        if tab_name == "dashboard":
            self.tab_container.add_widget(self.section_dashboard)
        elif tab_name == "all_sensors":
            self.tab_container.add_widget(self.section_all_sensors)
            self.update_all_sensors_ui(getattr(self.sensor_search_input, "text", ""))
        elif tab_name == "charts":
            self.tab_container.add_widget(self.section_charts)
        elif tab_name == "diagnostics":
            self.tab_container.add_widget(self.section_diagnostics)
        elif tab_name == "settings":
            self.tab_container.add_widget(self.section_settings)
        elif tab_name == "all":
            self.tab_container.add_widget(self.section_dashboard)
            self.tab_container.add_widget(self.section_all_sensors)
            self.tab_container.add_widget(self.section_charts)
            self.tab_container.add_widget(self.section_diagnostics)
            self.tab_container.add_widget(self.section_settings)
            self.update_all_sensors_ui(getattr(self.sensor_search_input, "text", ""))

    def _on_window_size(self, _window: Any, size: tuple[float, float]) -> None:
        """Callback Kivy Window przy zmianie rozmiaru okna lub obrocie ekranu."""
        self.apply_responsive_layout(size[0], size[1])

    def _on_self_size(self, _instance: Any, size: tuple[float, float]) -> None:
        """Callback przy zmianie rozmiaru widżetu głównego."""
        if size[0] > 0 and size[1] > 0:
            self.apply_responsive_layout(size[0], size[1])

    def apply_responsive_layout(self, width: float, height: float) -> None:
        """Dostosowuje układ elementów do rozmiaru i orientacji ekranu (poziom / pion)."""
        if width <= 0 or height <= 0:
            return

        is_landscape = width > height
        self.is_landscape = is_landscape
        self.screen_width = width
        self.screen_height = height

        # 1. Dostosowanie paska zakładek (Tab Nav Bar)
        if width < 480:
            # Wąski ekran w pionie (smartphone portrait): 2 rzędy po 3 przyciski,
            # każdy rząd na wysokości minimalnego celu dotykowego
            self.tab_nav_bar.cols = 3
            self.tab_nav_bar.height = 2 * TOUCH_TARGET_MIN + TOUCH_SPACING_MIN
        else:
            # Szeroki ekran lub poziom: 1 rząd 6 przycisków
            self.tab_nav_bar.cols = 6
            self.tab_nav_bar.height = TOUCH_TARGET_MIN

        # 2. Dostosowanie kafelków telemetrii (Grid Telemetry)
        if is_landscape and width >= 780:
            # Tryb poziomy / HUD: 4 kolumny w jednym rzędzie
            self.grid_telemetry.cols = 4
            self.grid_telemetry.height = 85
            if hasattr(self, "telemetry_container"):
                self.telemetry_container.height = 165
        else:
            # Tryb pionowy lub kompaktowy: 2 kolumny
            self.grid_telemetry.cols = 2
            self.grid_telemetry.height = 155
            if hasattr(self, "telemetry_container"):
                self.telemetry_container.height = 265

        # 3. Dostosowanie siatki wszystkich sensorów (All Sensors Grid)
        if is_landscape and width >= 900:
            self.all_sensors_grid.cols = 3
        elif width < 480:
            self.all_sensors_grid.cols = 1
        else:
            self.all_sensors_grid.cols = 2

    def on_sensor_search_change(self, _instance: Any, value: str) -> None:
        """Filtruje listę wszystkich czujników podczas wpisywania tekstu."""
        self.update_all_sensors_ui(filter_text=value)

    def update_all_sensors_ui(self, filter_text: str = "") -> None:
        """Odświeża kafelki w sekcji Wszystkie sensory."""
        self.all_sensors_grid.clear_widgets()
        query = filter_text.strip().lower() if filter_text else ""
        sensors = self.controller.sensor_manager.list_sensors()
        telemetry = self.controller.telemetry

        count = 0
        for s in sensors:
            full_pid = f"{s.mode}{s.pid}".lower()
            if (
                query
                and query not in s.name.lower()
                and query not in s.pid.lower()
                and query not in full_pid
                and query not in s.category.lower()
                and query not in s.short_name.lower()
            ):
                continue
            if count >= 30:
                break

            val_str = "--"
            if s.short_name and s.short_name in telemetry:
                val_str = f"{telemetry[s.short_name]} {s.unit}"
            elif s.pid in ("0C", "010C"):
                val_str = f"{telemetry.get('rpm', 0)} RPM"
            elif s.pid in ("0D", "010D"):
                val_str = f"{telemetry.get('speed', 0)} km/h"
            elif s.pid in ("05", "0105"):
                val_str = f"{telemetry.get('coolant_temp', 0)} °C"
            elif s.pid in ("42", "0142"):
                val_str = f"{telemetry.get('voltage', 0.0):.1f} V"

            card = StyledCard(
                orientation="vertical",
                size_hint_y=None,
                height=70,
                padding=[8, 6, 8, 6],
                bg_color=(0.10, 0.14, 0.22, 1.0),
            )
            display_pid = f"{s.mode}{s.pid}" if s.mode else s.pid
            title = Label(
                text=f"[{display_pid}] {s.name[:24]}",
                font_size="11sp",
                color=COLOR_TEXT_MUTED,
                size_hint_y=None,
                height=17,
                halign="left",
            )
            val_lbl = Label(
                text=val_str,
                font_size="14sp",
                bold=True,
                color=(0.06, 0.73, 0.85, 1.0) if val_str != "--" else COLOR_TEXT_MUTED,
                size_hint_y=None,
                height=20,
            )
            sub_info = Label(
                text=f"Kategoria: {s.category} | Eko: {s.ecu_target}",
                font_size="9sp",
                color=(0.45, 0.50, 0.60, 1.0),
                size_hint_y=None,
                height=14,
            )
            card.add_widget(title)
            card.add_widget(val_lbl)
            card.add_widget(sub_info)
            self.all_sensors_grid.add_widget(card)
            count += 1

    def update_telemetry_ui(self) -> None:
        t = self.controller.telemetry
        rpm = t.get("rpm", 0)
        speed = t.get("speed", 0)
        coolant = t.get("coolant_temp", 0)
        voltage = t.get("voltage", 0.0)

        self.rpm_label.text = f"Obroty: {rpm} RPM"
        self.speed_label.text = f"Prędkość: {speed} km/h"
        self.coolant_label.text = f"Temp. płynu: {coolant} °C"
        self.voltage_label.text = f"Napięcie: {voltage:.1f} V"

        # Ocena statusu KPI wg scentralizowanych progów (zamiast rozproszonych magicznych liczb)
        statuses = self.controller.evaluate_telemetry_statuses()
        status_colors: dict[str, tuple[float, float, float, float]] = {
            "optimal": COLOR_SUCCESS,
            "warning": COLOR_WARNING,
            "critical": COLOR_DANGER,
        }
        self._metric_status_labels = {
            "rpm": (self.rpm_label, statuses.get("rpm", "optimal")),
            "speed": (self.speed_label, statuses.get("speed", "optimal")),
            "coolant_temp": (self.coolant_label, statuses.get("coolant_temp", "optimal")),
            "voltage": (self.voltage_label, statuses.get("voltage", "optimal")),
        }
        for _metric, (label, status) in self._metric_status_labels.items():
            label.color = status_colors.get(status, COLOR_SUCCESS)

        # Obliczanie min/max w stylu Car Scanner ze statystyk próbkowania
        rpm_stats = calculate_series_stats(self.controller.get_telemetry_history("rpm"))
        speed_stats = calculate_series_stats(self.controller.get_telemetry_history("speed"))
        cool_stats = calculate_series_stats(self.controller.get_telemetry_history("coolant_temp"))
        volt_stats = calculate_series_stats(self.controller.get_telemetry_history("voltage"))

        self.rpm_min_max_label.text = f"Min: {int(rpm_stats['min'])} | Max: {int(rpm_stats['max'])}"
        self.speed_min_max_label.text = f"Min: {int(speed_stats['min'])} | Max: {int(speed_stats['max'])}"
        self.coolant_min_max_label.text = f"Min: {int(cool_stats['min'])}°C | Max: {int(cool_stats['max'])}°C"
        self.voltage_min_max_label.text = f"Min: {volt_stats['min']:.1f}V | Max: {volt_stats['max']:.1f}V"

        # Aktualizacja zegara tarczowego
        if hasattr(self, "dial_rpm"):
            self.dial_rpm.update_value(rpm)

        # Aktualizacja paska szybkiego podglądu (Top Quick Status Bar)
        if hasattr(self, "bar_voltage"):
            self.bar_voltage.text = icon_text(ICON_BATTERY, f"{voltage:.1f} V")
            self.bar_speed.text = icon_text(ICON_SPEED, f"{int(speed)} km/h")
            is_conn = self.controller.obd.is_connected()
            self.bar_obd_status.text = (
                icon_text(ICON_BLUETOOTH, "OBD: Połączono") if is_conn else icon_text(ICON_BLUETOOTH, "OBD: Rozłączony")
            )
            self.bar_obd_status.color = COLOR_SUCCESS if is_conn else COLOR_TEXT_MUTED
            prof_name = (
                getattr(self.controller.vehicle_profile, "engine_name", "Standard")
                if self.controller.vehicle_profile
                else "Standard"
            )
            self.bar_vehicle_profile.text = icon_text(ICON_CAR, prof_name[:16])
            self.bar_mic.text = (
                icon_text(ICON_MIC, "Mic: ON") if self.controller.mic_enabled else icon_text(ICON_MIC_OFF, "Mic: OFF")
            )
            self.bar_mic.color = COLOR_SUCCESS if self.controller.mic_enabled else COLOR_DANGER

        hist = self.controller.get_telemetry_history(self.chart.current_metric)
        self.chart.update_history(hist)

        # Aktualizacja kafelków sensorów na żywo jeśli widok All Sensors jest aktywny
        if hasattr(self, "active_tab") and self.active_tab in ("all_sensors", "all"):
            self.update_all_sensors_ui(getattr(self.sensor_search_input, "text", ""))

    def on_select_connection_profile(self, profile_key: str) -> None:
        """Wybiera profil połączenia i aktualizuje pola w GUI."""
        prof = self.controller.apply_connection_profile(profile_key)
        self.port_input.text = prof.get("port", "")
        baud = prof.get("baudrate", 38400)
        self.btn_baud_select.text = f"{baud} baud" if baud > 0 else "Auto baud"

        # Aktualizacja wizualnego podświetlenia przycisków profili
        btns = {
            "mobile_bt": self.btn_prof_mobile_bt,
            "laptop_usb_linux": self.btn_prof_laptop_linux,
            "laptop_usb_win": self.btn_prof_laptop_win,
            "laptop_bt": self.btn_prof_laptop_bt,
            "auto": self.btn_prof_auto,
        }
        for k, btn in btns.items():
            btn.background_color = COLOR_PRIMARY if k == profile_key else (0.18, 0.22, 0.30, 1.0)

        self.connection_status_label.text = f"Aktywny profil: {prof['name']} ({prof.get('port') or 'Auto'})"
        self.status_label.text = f"Wybrano profil: {prof['name']}"

    def on_cycle_baudrate(self, _btn=None) -> None:
        """Przełącza cyklicznie prędkości transmisji baudrate."""
        rates = [38400, 115200, 9600, 0]
        curr_baud = self.controller.connection_config.get("baudrate", 38400)
        idx = rates.index(curr_baud) if curr_baud in rates else 0
        next_baud = rates[(idx + 1) % len(rates)]
        self.controller.connection_config["baudrate"] = next_baud
        self.btn_baud_select.text = f"{next_baud} baud" if next_baud > 0 else "Auto baud"

    def on_connect_obd(self, _btn=None) -> None:
        """Próbuje nawiązać połączenie z adapterem ELM327 na podstawie ustawień z GUI."""
        port = self.port_input.text.strip()
        baud = self.controller.connection_config.get("baudrate", 38400)
        self.controller.update_connection_settings(port=port, baudrate=baud)

        self.connection_status_label.text = f"Łączenie z {port or 'Auto'}..."
        res = self.controller.connect_obd(port=port, baudrate=baud)

        self.connection_status_label.text = res["message"]
        self.status_label.text = res["message"]
        if res["connected"]:
            self.connect_btn.background_color = COLOR_SUCCESS
            self.on_refresh_telemetry()
        else:
            self.connect_btn.background_color = (0.25, 0.30, 0.40, 1.0)

    def on_disconnect_obd(self, _btn=None) -> None:
        """Rozłącza aktywne połączenie."""
        res = self.controller.disconnect_obd()
        self.connection_status_label.text = res["message"]
        self.status_label.text = "Adapter OBD rozłączony"
        self.connect_btn.background_color = COLOR_SUCCESS

    def on_toggle_simulation(self, _btn=None) -> None:
        """Przełącza tryb symulacji włączony / wyłączony."""
        if not self.controller.simulation_mode:
            self.controller.enable_simulation(self.controller.active_scenario)
            self.sim_toggle_btn.text = f"Symulacja: WŁ ({self.controller.active_scenario})"
            self.sim_toggle_btn.background_color = COLOR_SUCCESS
            self.status_label.text = f"Włączono tryb symulacji: {self.controller.active_scenario}"
        else:
            self.controller.disable_simulation()
            self.sim_toggle_btn.text = "Symulacja: WYŁ"
            self.sim_toggle_btn.background_color = (0.18, 0.22, 0.30, 1.0)
            self.status_label.text = "Wyłączono symulację (powrót do OBD)"

        self.update_telemetry_ui()

    def on_select_scenario(self, scenario_key: str) -> None:
        """Ładuje i aktywuje wybrany scenariusz symulacji."""
        scen = self.controller.load_simulation_scenario(scenario_key)
        self.controller.simulation_mode = True
        self.sim_toggle_btn.text = f"Symulacja: WŁ ({scenario_key})"
        self.sim_toggle_btn.background_color = COLOR_SUCCESS
        self.status_label.text = f"Załadowano scenariusz: {scen['name']}"
        self.update_telemetry_ui()
        self.on_scan_errors()

    def on_model_select_action(self, _btn: Button) -> None:
        """Obsługa przycisku wybrania modelu."""
        if self.controller.current_model_spec:
            self.controller.on_model_select(self.controller.current_model_spec)
            self.model_status_label.text = f"◆ Model AI: {self.controller.current_model_spec.name}"
            self.model_status_label.color = COLOR_SUCCESS
        else:
            self.model_status_label.text = "◆ Model AI: Nie wybrano"
            self.model_status_label.color = COLOR_TEXT_MUTED

    def on_refresh_telemetry(self, _btn=None) -> None:
        self.controller.refresh_telemetry()
        self.update_telemetry_ui()
        self.status_label.text = "Telemetria zaktualizowana"

    def on_scan_errors(self, _btn=None) -> None:
        codes, report = self.controller.scan_dtc_and_diagnose()
        self.update_telemetry_ui()

        self.clear_btn.text = "✕ Skasuj kody błędów DTC"
        self.clear_btn.background_color = (0.18, 0.22, 0.30, 1.0)

        if not codes:
            self.status_label.text = "Nie wykryto błędów DTC"
            self.urgency_badge.text = "[ Bezpieczna jazda: TAK | Brak błędów ]"
            self.urgency_badge.color = COLOR_SUCCESS
            self.report_summary_label.text = f"Brak aktywnych kodów błędów w sterowniku ECU.\n\n{DISCLAIMER_TEXT}"
            return

        self.status_label.text = f"Wykryto {len(codes)} kod(y) błędów"
        if report:
            safe_text = "TAK" if report.safe_to_drive else "NIE (Zatrzymaj pojazd!)"
            urgency_text = getattr(report, "overall_urgency", getattr(report, "urgency", "info")).upper()
            self.urgency_badge.text = f"[ Bezpieczna jazda: {safe_text} | Pilność: {urgency_text} ]"
            if not report.safe_to_drive or urgency_text == "CRITICAL":
                self.urgency_badge.color = COLOR_DANGER
            elif urgency_text == "WARNING":
                self.urgency_badge.color = COLOR_WARNING
            else:
                self.urgency_badge.color = COLOR_SUCCESS

            steps = "\n".join(f"• {s}" for s in report.next_steps)
            self.report_summary_label.text = (
                f"Podsumowanie: {report.summary}\n\nZalecane kroki:\n{steps}\n\n{DISCLAIMER_TEXT}"
            )
        else:
            self.report_summary_label.text = f"Kody: {codes}\n\n{DISCLAIMER_TEXT}"

    def on_clear_dtc(self, _btn=None) -> None:
        if not self.controller.dtc_clear_pending:
            res = self.controller.request_clear_dtc()
            self.status_label.text = res["message"]
            if res.get("pending"):
                self.clear_btn.text = "⚠ POTWIERDŹ KASOWANIE NA POSTOJU"
                self.clear_btn.background_color = COLOR_DANGER
        else:
            res = self.controller.confirm_clear_dtc()
            self.clear_btn.text = "✕ Skasuj kody błędów DTC"
            self.clear_btn.background_color = (0.18, 0.22, 0.30, 1.0)
            if res.get("success"):
                self.on_scan_errors()
            self.status_label.text = res["message"]

    def _present_voice_response(self, prefix: str, query: str, answer: str, audio_bytes: bytes) -> None:
        """Aktualizuje etykiety odpowiedzi asystenta i odtwarza syntezowaną mowę."""
        self.voice_status_label.text = f'{prefix}: "{query}"'
        self.voice_response_label.text = answer
        self.status_label.text = f"Głos: {query}"
        self.report_summary_label.text = f"Odpowiedź asystenta głosowego:\n{answer}\n\n{DISCLAIMER_TEXT}"
        play_wav_bytes_async(audio_bytes)

    def _submit_voice_query(self, query_text: str) -> tuple[str, str, bytes]:
        """Wysyła zapytanie do asystenta i prezentuje odpowiedź z blokadą wielokrotnego wywołania."""
        if self._voice_command_in_flight:
            return self.last_voice_query, self.last_voice_response, self.last_voice_audio

        mic_status = self.controller.get_microphone_status()
        if not mic_status.get("is_live") and not query_text.strip():
            self.voice_status_label.text = "Mikrofon fizyczny niedostępny (użyj pola obok lub zainstaluj sounddevice)"
            self.status_label.text = "Głos: Brak fizycznego mikrofonu"
            return "", "", b""

        self._voice_command_in_flight = True
        try:
            if query_text.strip():
                result = self.controller.handle_voice_input(text_query=query_text)
                prefix = "Zapytanie"
            else:
                result = self.controller.record_and_handle_voice()
                prefix = "Rozpoznano mowę"
        finally:
            self._voice_command_in_flight = False

        query, answer, audio_bytes = result
        self._present_voice_response(prefix, query, answer, audio_bytes)
        return result

    def on_quick_voice_command(self, prompt: str) -> None:
        """Wykonuje szybkie predefiniowane zapytanie głosowe."""
        if self._voice_command_in_flight:
            return
        query, answer, audio_bytes = self.controller.handle_quick_voice_command(prompt)
        self._present_voice_response("Komenda", query, answer, audio_bytes)

    def on_voice_record_button(self, _btn=None) -> None:
        """Nagrywa mowę z mikrofonu i przetwarza przez STT -> Analiza -> TTS."""
        if self._voice_command_in_flight:
            return
        mic_status = self.controller.get_microphone_status()
        if not mic_status.get("is_live"):
            self.voice_status_label.text = "Mikrofon fizyczny niedostępny (użyj pola obok lub zainstaluj sounddevice)"
            self.status_label.text = "Głos: Brak fizycznego mikrofonu"
            return

        self.voice_status_label.text = "● Nagrywanie dźwięku (3s)..."
        query, answer, audio_bytes = self.controller.record_and_handle_voice()
        self._present_voice_response("Rozpoznano mowę", query, answer, audio_bytes)

    def on_send_custom_voice_query(self, _btn=None) -> None:
        """Wysyła zapytanie wpisane ręcznie w polu tekstowym asystenta."""
        txt = self.voice_custom_input.text.strip()
        if not txt:
            txt = "Co z autem?"
        query, answer, audio_bytes = self.controller.handle_voice_input(text_query=txt)
        self.voice_custom_input.text = ""
        self._present_voice_response("Zapytanie", query, answer, audio_bytes)

    def on_voice_assistant(self, _btn=None) -> None:
        query, answer, audio_bytes = self.controller.handle_voice_input(text_query="Co z autem?")
        self._present_voice_response("Komenda", query, answer, audio_bytes)

    def on_voice_repeat(self, _btn=None) -> None:
        """Ponownie odtwarza ostatnią wygenerowaną odpowiedź asystenta głosowego (TTS)."""
        if not self.controller.last_voice_audio:
            self.voice_status_label.text = "Brak zapisanej odpowiedzi do powtórzenia"
            return
        play_wav_bytes_async(self.controller.last_voice_audio)
        self.voice_status_label.text = f'Odtwarzanie ostatniej odpowiedzi: "{self.controller.last_voice_query}"'

    def on_toggle_agent_mode(self, _btn=None) -> None:
        """Przełącza tryb pracy asystenta AI między LIVE, POST_TRIP_ECO i ASK_USER."""
        cycle = ["live", "post_trip_eco", "ask_user"]
        curr = self.controller.get_agent_mode()
        idx = cycle.index(curr) if curr in cycle else 0
        nxt = cycle[(idx + 1) % len(cycle)]
        self.controller.set_agent_mode(nxt, remember=True)

        mode_titles = {
            "live": "● Agent: Na żywo",
            "post_trip_eco": "⚡ Agent: EKO (Bateria)",
            "ask_user": "? Agent: Pytaj",
        }
        self.btn_agent_mode.text = mode_titles.get(nxt, "◆ Agent: Tryb")
        if nxt == "post_trip_eco":
            self.btn_agent_mode.background_color = COLOR_SUCCESS
        elif nxt == "live":
            self.btn_agent_mode.background_color = COLOR_PRIMARY
        else:
            self.btn_agent_mode.background_color = (0.22, 0.28, 0.38, 1.0)
        self.status_label.text = f"Przełączono tryb agenta na: {nxt}"

    def on_toggle_battery_saver(self, _btn=None) -> None:
        """Przełącza tryb oszczędzania baterii i aktualizuje interwał próbkowania telemetrii."""
        prefs = self.controller.preferences_mgr
        new_state = not prefs.profile.battery_saver_enabled
        prefs.set_battery_saver(new_state)
        self.controller.apply_battery_saver_interval()

        if new_state:
            self.btn_battery_saver.text = "🔋 Baterie: WŁ"
            self.btn_battery_saver.background_color = COLOR_SUCCESS
            self.status_label.text = f"Oszczędzanie baterii WŁĄCZONE — interwał próbkowania {prefs.profile.harvest_interval_battery_saver_sec:.0f}s"
        else:
            self.btn_battery_saver.text = "🔋 Baterie: WYŁ"
            self.btn_battery_saver.background_color = (0.18, 0.22, 0.30, 1.0)
            self.status_label.text = (
                f"Oszczędzanie baterii wyłączone — interwał {prefs.profile.harvest_interval_sec:.0f}s"
            )

    def on_toggle_predictive_warnings(self, _btn=None) -> None:
        """Przełącza predykcyjne ostrzeżenia DPF/LTFT1 (F4)."""
        prefs = self.controller.preferences_mgr
        new_state = not prefs.profile.predictive_warnings_enabled
        prefs.set_predictive_warnings(new_state)

        if new_state:
            self.btn_predictive_warnings.text = "🔮 Predykcyjne: WŁ"
            self.btn_predictive_warnings.background_color = COLOR_SUCCESS
            self.status_label.text = "Predykcyjne ostrzeżenia DPF/LTFT1 WŁĄCZONE"
        else:
            self.btn_predictive_warnings.text = "🔮 Predykcyjne: WYŁ"
            self.btn_predictive_warnings.background_color = (0.18, 0.22, 0.30, 1.0)
            self.status_label.text = "Predykcyjne ostrzeżenia DPF/LTFT1 wyłączone"

    def on_toggle_auto_dtc_scan(self, _btn=None) -> None:
        """Przełącza automatyczne skanowanie DTC w ruchu (F5)."""
        prefs = self.controller.preferences_mgr
        new_state = not prefs.profile.auto_dtc_scan_enabled
        prefs.set_auto_dtc_scan(new_state)

        # zsynchronizuj z AutoDiagnosisManager
        if new_state:
            self.controller.auto_diagnosis_manager.start_auto_scan()
        else:
            self.controller.auto_diagnosis_manager.stop_auto_scan()

        if new_state:
            self.btn_auto_dtc_scan.text = "🔍 Auto-skan: WŁ"
            self.btn_auto_dtc_scan.background_color = COLOR_SUCCESS
            interval = prefs.profile.auto_dtc_scan_interval_sec
            self.status_label.text = f"Auto-skan DTC WŁĄCZONY — interwał {interval:.0f}s"
        else:
            self.btn_auto_dtc_scan.text = "🔍 Auto-skan: WYŁ"
            self.btn_auto_dtc_scan.background_color = (0.18, 0.22, 0.30, 1.0)
            self.status_label.text = "Auto-skan DTC wyłączony"

    def on_generate_post_trip_report(self, _btn=None) -> None:
        """Generuje podsumowanie przejazdu i prezentuje je na karcie raportu."""
        report = self.controller.generate_post_trip_report()
        self.report_summary_label.text = report
        self.status_label.text = "Wygenerowano raport podsumowujący trasę"

    def on_toggle_logging(self, _btn=None) -> None:
        """Włącza lub wyłącza nagrywanie próbek telemetrii do bazy SQLite."""
        if not self.controller.is_logging:
            sess_id = self.controller.start_telemetry_logging()
            self.controller.start_telemetry_harvesting(session_id=sess_id)
            self.btn_toggle_logging.text = "● Rejestrowanie WŁ"
            self.btn_toggle_logging.background_color = COLOR_DANGER
            self.status_label.text = f"Rozpoczęto rejestrację trasy ({sess_id})"
        else:
            self.controller.stop_telemetry_logging()
            self.btn_toggle_logging.text = "● Rejestruj trasę: WYŁ"
            self.btn_toggle_logging.background_color = (0.18, 0.22, 0.30, 1.0)
            self.status_label.text = "Zatrzymano rejestrację telemetrii"
            # Jeśli byliśmy w trybie EKO, automatycznie podsumujmy trasę dla kierowcy
            if self.controller.get_agent_mode() == "post_trip_eco":
                report = self.controller.generate_post_trip_report()
                self.report_summary_label.text = report
                self.status_label.text = "Zatrzymano rejestrację telemetrii (raport trasy gotowy)"

    def on_export_csv(self, _btn=None) -> None:
        """Eksportuje zarejestrowaną sesję telemetrii do pliku CSV."""
        res = self.controller.export_telemetry_csv()
        self.status_label.text = res["message"]

    def on_generate_anomaly_report(self, _btn=None) -> None:
        """Generuje raport anomalii z rankingiem wg poważności i eksportuje do CSV (F3)."""
        result = self.controller.generate_anomaly_report()

        if not result["success"]:
            self.status_label.text = result["message"]
            return

        report = result["report"]
        summary = report["summary"]
        critical_count = summary["critical_count"]
        warning_count = summary["warning_count"]
        info_count = summary["info_count"]

        # Eksportuj raport do CSV
        export_result = self.controller.export_anomaly_report_csv(report_data=report)

        if export_result["success"]:
            self.status_label.text = (
                f"Raport anomalii: {critical_count} krytycznych, {warning_count} ostrzeżeń, {info_count} info. "
                f"Wyeksportowano do {export_result['path'].split('/')[-1]}"
            )
        else:
            self.status_label.text = f"Raport wygenerowany, ale błąd eksportu: {export_result['message']}"

    def on_dtc_lookup(self, _btn=None, allow_web: bool = False) -> None:
        """Wyszukuje szczegóły i rady dla kodu DTC z inputu w zakładce Diagnoza."""
        code = self.dtc_lookup_input.text.strip()
        res = self.controller.lookup_dtc_details(code, allow_web=allow_web)
        self.dtc_lookup_result_label.text = res["formatted_text"]
        if res.get("code"):
            self.status_label.text = f"Sprawdzono kod {res['code']}"


class AIDoctorApp(App):
    def build(self):
        return CarDoctorUI()


if __name__ == "__main__":
    AIDoctorApp().run()
