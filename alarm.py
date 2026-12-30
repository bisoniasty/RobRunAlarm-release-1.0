import ctypes
from ctypes import wintypes
import json
import os
import queue
import sys
import threading
import time
import tkinter as tk
import tkinter.font as tkfont
from tkinter import messagebox, scrolledtext, ttk
import urllib.request
import mss
import numpy as np
from PIL import Image, ImageDraw, ImageTk
from alert_text import RaidTextRecognizer
from translations import LANGUAGE_CODES, LANGUAGE_NAMES, TEXT as TRANSLATIONS, translate

# === RAID_BANNER_DETECTOR_HOOK ===
import os as _rb_os
import sys as _rb_sys
import time as _rb_time
import numpy as _rb_np

import urllib.request as _ntfy_urllib_req
def _send_ntfy_from_alarm(cfg_obj, text_msg):
    log_path = os.path.join(fallback_dir(), "ntfy_debug.log")
    try:
        from datetime import datetime
        os.makedirs(os.path.dirname(log_path), exist_ok=True)
        t = ""
        srv = "https://ntfy.sh"
        prio = "4"
        if isinstance(cfg_obj, dict):
            t = str(cfg_obj.get("ntfy_topic") or t).strip()
            srv = str(cfg_obj.get("ntfy_server") or srv).rstrip("/")
            prio = str(cfg_obj.get("ntfy_priority") or prio)
        if not t:
            raise ValueError("Brak topicu ntfy.")
        url = f"{srv}/{t}"
        req = _ntfy_urllib_req.Request(
            url,
            data=str(text_msg).encode("utf-8"),
            headers={"Title": "ROB RUN RAID", "Priority": prio, "Tags": "rotating_light"},
            method="POST",
        )
        with _ntfy_urllib_req.urlopen(req, timeout=6) as r:
            code = getattr(r, "status", None) or r.getcode()
            r.read()
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now().isoformat()} OK {code} ntfy server={srv}\n")
        return True
    except Exception as e:
        from datetime import datetime
        try:
            os.makedirs(os.path.dirname(log_path), exist_ok=True)
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(f"{datetime.now().isoformat()} ERR {type(e).__name__}: {e}\n")
        except OSError:
            pass
        return False

for _rb_dir in (
    getattr(_rb_sys, "_MEIPASS", None),
    os.path.dirname(os.path.abspath(__file__)),
    r"C:\RobRunAlarm",
):
    if _rb_dir and _rb_dir not in _rb_sys.path:
        _rb_sys.path.insert(0, _rb_dir)

try:
    from raid_banner_detector import (
        BannerDetectorConfig as _BannerDetectorConfig,
        RaidBannerDetector as _RaidBannerDetector,
    )
    _RAID_DETECTOR = _RaidBannerDetector(_BannerDetectorConfig())
    _RAID_DETECTOR_ERR = None
except Exception as _rb_err:
    _RAID_DETECTOR = None
    _RAID_DETECTOR_ERR = repr(_rb_err)

# === RAID_BANNER_EVAL_HELPER ===
def eval_raid_banner(roi_frame, game_focused=True, game_minimized=False, self_on_top=False, text_confirmed=False):
    if _RAID_DETECTOR is None:
        return {
            "triggered": False,
            "reason": f"detector_unavailable:{_RAID_DETECTOR_ERR}",
            "banner_px": 0,
            "delta_px": 0,
            "text_ratio": 0.0,
            "hits": 0,
        }
    arr = _rb_np.asarray(roi_frame)
    if arr.ndim == 3 and arr.shape[2] == 4:
        arr = arr[:, :, :3]
    return _RAID_DETECTOR.evaluate(
        arr,
        now_ts=_rb_time.monotonic(),
        game_focused=game_focused,
        game_minimized=game_minimized,
        self_on_top=self_on_top,
        text_confirmed=text_confirmed,
    )



def app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def fallback_dir():
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    return os.path.join(base, "RobRunAlarm")


APP_DIR = app_dir()
CONFIG_PATH = os.path.join(APP_DIR, "config.json")
FALLBACK_CONFIG_PATH = os.path.join(fallback_dir(), "config.json")
DEBUG_ROI_PATH = os.path.join(fallback_dir(), "debug_roi.png")

RESOLUTION_PRESETS = {
    "Auto (okno)": None,
    "1280x720": (1280, 720),
    "1440x1080": (1440, 1080),
    "1600x900": (1600, 900),
    "1920x1080": (1920, 1080),
    "2560x1080": (2560, 1080),
    "2560x1440": (2560, 1440),
    "3440x1440": (3440, 1440),
    "3840x2160": (3840, 2160),
}

BASE_ROI_AREA = 432.0 * 140.0

DEFAULT_CONFIG = {
    "ntfy_topic": "",
    "ntfy_server": "https://ntfy.sh",
    "ntfy_priority": "4",
    "window_title_substring": "ROB RUN",
    "resolution_preset": "Auto (okno)",
    "resolution_profiles": {
        "1280x720": {"left_ratio": 0.015, "top_ratio": 0.80, "width_ratio": 0.30, "height_ratio": 0.18},
        "1440x1080": {"left_ratio": 0.015, "top_ratio": 0.80, "width_ratio": 0.30, "height_ratio": 0.18},
        "1600x900": {"left_ratio": 0.015, "top_ratio": 0.80, "width_ratio": 0.30, "height_ratio": 0.18},
        "1920x1080": {"left_ratio": 0.015, "top_ratio": 0.80, "width_ratio": 0.30, "height_ratio": 0.18},
        "2560x1080": {"left_ratio": 0.015, "top_ratio": 0.80, "width_ratio": 0.24, "height_ratio": 0.18},
        "2560x1440": {"left_ratio": 0.015, "top_ratio": 0.80, "width_ratio": 0.30, "height_ratio": 0.18},
        "3440x1440": {"left_ratio": 0.015, "top_ratio": 0.80, "width_ratio": 0.24, "height_ratio": 0.18},
        "3840x2160": {"left_ratio": 0.015, "top_ratio": 0.80, "width_ratio": 0.30, "height_ratio": 0.18},
    },
    "roi": {
        "left_ratio": 0.015,
        "top_ratio": 0.80,
        "width_ratio": 0.30,
        "height_ratio": 0.18,
    },
    "scale_thresholds_by_roi": True,
    "min_red_pixels": 220,
    "max_red_pixels": 45000,
    "min_red_ratio": 0.010,
    "max_red_ratio": 0.85,
    "reset_red_pixels": 120,
    "check_interval": 0.25,
    "cooldown_seconds": 3.0,
    "max_burst": 999999,
    "raid_hold_seconds": 20.0,
    "always_on_top": False,
    "auto_start_monitoring": False,
    "prevent_sleep": True,
    "language": "pl",
}

user32 = ctypes.windll.user32
OWN_PID = os.getpid()


def enable_dpi():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            user32.SetProcessDPIAware()
        except Exception:
            pass


def load_config():
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    for path in (CONFIG_PATH, FALLBACK_CONFIG_PATH):
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    for k, v in data.items():
                        if k in ("roi", "rel_banner") and isinstance(v, dict):
                            cfg["roi"].update(v)
                        elif k == "resolution_profiles" and isinstance(v, dict):
                            for pk, pv in v.items():
                                if isinstance(pv, dict):
                                    base = dict(cfg["roi"])
                                    base.update(pv)
                                    cfg["resolution_profiles"][pk] = base
                        elif k in cfg:
                            cfg[k] = v
                cfg["_loaded_from"] = path
                return cfg
            except Exception:
                pass
    return cfg


def save_config(cfg):
    clean = {k: v for k, v in cfg.items() if not str(k).startswith("_")}
    saved = []
    for path in (CONFIG_PATH, FALLBACK_CONFIG_PATH):
        try:
            parent = os.path.dirname(path)
            os.makedirs(parent, exist_ok=True)
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(clean, f, indent=2, ensure_ascii=False)
            os.replace(tmp, path)
            saved.append(path)
        except Exception:
            continue
    if saved:
        return saved[0]
    raise RuntimeError("Nie udalo sie zapisac config.json")


def is_own_window(hwnd, title):
    pid = wintypes.DWORD(0)
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if int(pid.value) == OWN_PID:
        return True
    low = title.lower()
    if low.startswith("rob run raid alarm"):
        return True
    return False


def get_game_client_rect(title_sub):
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return None, "brak_okna"
    length = user32.GetWindowTextLengthW(hwnd)
    if length <= 0:
        return None, "brak_tytulu"
    buf = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buf, length + 1)
    title = buf.value

    if is_own_window(hwnd, title):
        return None, "wlasne_okno"

    if title_sub.lower() not in title.lower():
        return None, "inne_okno"

    rect = wintypes.RECT()
    if not user32.GetClientRect(hwnd, ctypes.byref(rect)):
        return None, "brak_rect"
    pt = wintypes.POINT(0, 0)
    if not user32.ClientToScreen(hwnd, ctypes.byref(pt)):
        return None, "brak_screen"
    w = rect.right - rect.left
    h = rect.bottom - rect.top
    if w < 800 or h < 500:
        return None, "za_male"
    return {"left": int(pt.x), "top": int(pt.y), "width": int(w), "height": int(h)}, "ok"


def effective_roi_ratios(cfg, rect):
    preset = cfg.get("resolution_preset", "Auto (okno)")
    profiles = cfg.get("resolution_profiles") or {}
    base_roi = dict(cfg.get("roi") or DEFAULT_CONFIG["roi"])
    if preset in profiles and isinstance(profiles[preset], dict):
        roi = dict(base_roi)
        roi.update(profiles[preset])
    else:
        roi = base_roi

    dims = RESOLUTION_PRESETS.get(preset)
    if dims and rect["width"] > 0 and rect["height"] > 0:
        ref_w, ref_h = dims
        sx = ref_w / float(rect["width"])
        sy = ref_h / float(rect["height"])
        # Jesli okno ma inne proporcje niz wybrany preset, delikatnie korygujemy szerokosc/wysokosc
        if abs(sx - sy) > 0.12:
            roi["width_ratio"] = max(0.02, min(1.0, roi["width_ratio"] * (sx / max(0.01, sy))))
    return roi


def make_roi_box(rect, roi):
    w, h = rect["width"], rect["height"]
    return {
        "left": int(rect["left"] + w * roi["left_ratio"]),
        "top": int(rect["top"] + h * roi["top_ratio"]),
        "width": max(16, int(w * roi["width_ratio"])),
        "height": max(16, int(h * roi["height_ratio"])),
    }


def scaled_pixel_bounds(cfg, box):
    min_px = float(cfg.get("min_red_pixels", 220))
    max_px = float(cfg.get("max_red_pixels", 45000))
    reset_px = float(cfg.get("reset_red_pixels", 120))
    if not cfg.get("scale_thresholds_by_roi", True):
        return min_px, max_px, reset_px
    area = max(1.0, float(box["width"] * box["height"]))
    factor = max(0.35, min(4.0, area / BASE_ROI_AREA))
    return min_px * factor, max_px * factor, reset_px * factor


def analyze_red_bar(frame):
    if frame is None or frame.size == 0 or frame.ndim != 3 or frame.shape[2] < 3:
        return 0, 0.0
    b = frame[:, :, 0].astype(np.int16)
    g = frame[:, :, 1].astype(np.int16)
    r = frame[:, :, 2].astype(np.int16)
    mask = (r > 88) & ((r - g) > 20) & ((r - b) > 20)
    px = int(np.count_nonzero(mask))
    ratio = px / float(max(1, frame.shape[0] * frame.shape[1]))
    return px, ratio


class RoundedButton(tk.Canvas):
    """A compact, antialiased rounded button drawn with Pillow on a Tk canvas."""

    def __init__(self, parent, text, command, *, bg, color="#ffffff", hover="#2b4057", pressed="#18293a", min_width=0, height=42, font=("Segoe UI", 9, "bold"), translation_key=None):
        super().__init__(parent, height=height, bg=parent.cget("bg"), bd=0, highlightthickness=0, cursor="hand2", takefocus=True)
        self.command = command
        self.base_color = bg
        self.text_color = color
        self.hover_color = hover
        self.pressed_color = pressed
        self.height = height
        self.font = tkfont.Font(self, font=font)
        self.translation_key = translation_key
        self._text = text
        self._state = "normal"
        self._image = None
        self._shape = None
        self._label = None
        self.configure(width=max(min_width, self.font.measure(text) + 32))
        self._draw()
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Return>", self._on_key)
        self.bind("<space>", self._on_key)

    def set_text(self, text, translation_key=None):
        self._text = text
        if translation_key is not None:
            self.translation_key = translation_key
        self.configure(width=max(int(self.cget("width")), self.font.measure(text) + 32))
        self._draw()

    def _draw(self):
        width = max(1, int(self.cget("width")))
        height = self.height
        color = self.pressed_color if self._state == "pressed" else (self.hover_color if self._state == "hover" else self.base_color)
        scale = 3
        image = Image.new("RGBA", (width * scale, height * scale), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((1, 1, width * scale - 2, height * scale - 2), radius=9 * scale, fill=color)
        image = image.resize((width, height), Image.Resampling.LANCZOS)
        self._image = ImageTk.PhotoImage(image)
        if self._shape is None:
            self._shape = self.create_image(0, 0, anchor="nw", image=self._image)
            self._label = self.create_text(width / 2, height / 2, text=self._text, fill=self.text_color, font=self.font)
        else:
            self.itemconfigure(self._shape, image=self._image)
            self.coords(self._label, width / 2, height / 2)
            self.itemconfigure(self._label, text=self._text)

    def _on_enter(self, _event=None):
        self._state = "hover"
        self._draw()

    def _on_leave(self, _event=None):
        self._state = "normal"
        self._draw()

    def _on_press(self, _event=None):
        self._state = "pressed"
        self._draw()

    def _on_release(self, event=None):
        inside = event is not None and 0 <= event.x <= int(self.cget("width")) and 0 <= event.y <= self.height
        self._state = "hover" if inside else "normal"
        self._draw()
        if inside:
            self.command()

    def _on_key(self, _event=None):
        self.command()
        return "break"


class AlarmApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ROB RUN Raid Alarm v4.2")
        self.root.geometry("800x620")
        self.root.configure(bg="#0d1117")

        self.cfg = load_config()
        self.language_code = self.cfg.get("language", "pl")
        if self.language_code not in LANGUAGE_CODES:
            self.language_code = "pl"
        self._text_to_key = {}
        for key, values in TRANSLATIONS.items():
            for value in values:
                self._text_to_key[value] = key
                self._text_to_key[value.upper()] = key
        self.log_q = queue.Queue()
        self.ui_q = queue.Queue()
        self.state_q = queue.Queue()
        self.stop_ev = threading.Event()
        self.worker = None
        self.pings = 0
        self.history = []
        self.ocr = RaidTextRecognizer()
        self.snapshot_stop_ev = threading.Event()
        self.snapshot_cfg = json.loads(json.dumps(self.cfg))

        self._build_ui()
        self.snapshot_thread = threading.Thread(target=self._snapshot_hotkey_loop, daemon=True)
        self.snapshot_thread.start()
        self._apply_topmost()
        self.root.after(100, self._pump)
        self.log(f"Config: {self.cfg.get('_loaded_from', CONFIG_PATH)}")

    def _tr(self, key):
        return translate(key, self.language_code)

    def _translate_existing_text(self, text):
        key = self._text_to_key.get(text)
        if not key:
            return text
        translated = self._tr(key)
        if text == text.upper() and text != text.lower():
            translated = translated.upper()
        return translated

    def _apply_language(self, *_):
        def walk(widget):
            if isinstance(widget, RoundedButton) and widget.translation_key:
                widget.set_text(self._tr(widget.translation_key), widget.translation_key)
            try:
                text = widget.cget("text")
                translated = self._translate_existing_text(text)
                if translated != text:
                    widget.configure(text=translated)
            except (tk.TclError, TypeError):
                pass
            for child in widget.winfo_children():
                walk(child)

        self.root.title(self._tr("app_window_title"))
        walk(self.root)
        preset_key = self._preset_display_to_key.get(self.res_var.get(), self.cfg.get("resolution_preset", "Auto (okno)"))
        self._preset_display_to_key = {self._tr("preset_auto"): "Auto (okno)"}
        self._preset_display_to_key.update({key: key for key in RESOLUTION_PRESETS if key != "Auto (okno)"})
        self.res_combo.configure(values=tuple(self._preset_display_to_key.keys()))
        self.res_var.set(self._tr("preset_auto") if preset_key == "Auto (okno)" else preset_key)
        self.language_code_var.set(LANGUAGE_NAMES[self.language_code])
        self.ping_lbl.configure(text=self._tr("sent_count").format(count=self.pings))

    def _on_language_changed(self, _event=None):
        selected = self.language_code_by_name.get(self.language_code_var.get(), "pl")
        self.language_code = selected
        self.cfg["language"] = selected
        self._apply_language()
        try:
            save_config(self.cfg)
        except Exception as exc:
            self.log(f"Language preference could not be saved: {exc}")

    def _build_ui(self):
        bg, panel, field = "#0b1118", "#111b27", "#0a121b"
        fg, muted, accent = "#e8eef5", "#91a0b2", "#42a5f5"
        self.root.geometry("940x760")
        self.root.minsize(840, 680)
        self.root.configure(bg=bg)
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TCombobox", fieldbackground=field, background=panel, foreground=fg, arrowcolor=fg, bordercolor="#2a3b4e", lightcolor="#2a3b4e", darkcolor="#2a3b4e", padding=4)
        style.map("TCombobox", fieldbackground=[("readonly", field), ("!disabled", field)], foreground=[("readonly", fg), ("!disabled", fg)], selectbackground=[("readonly", field)], selectforeground=[("readonly", fg)], background=[("readonly", panel)])

        header = tk.Frame(self.root, bg=bg, padx=22, pady=18)
        header.pack(fill="x")
        title_box = tk.Frame(header, bg=bg)
        title_box.pack(side="left")
        tk.Label(title_box, text="ROB RUN  /  ALARM RAIDOWY", bg=bg, fg=fg, font=("Segoe UI", 19, "bold")).pack(anchor="w")
        tk.Label(title_box, text="Monitor komunikatu o ataku na bazę", bg=bg, fg=muted, font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 0))
        self.status_lbl = tk.Label(header, text="STOP", bg="#2a2114", fg="#f5bb55", font=("Segoe UI", 10, "bold"), padx=14, pady=8)
        self.status_lbl.pack(side="right", anchor="n")
        self.language_code_by_name = {name: code for code, name in LANGUAGE_NAMES.items()}
        language_box = tk.Frame(header, bg=bg)
        language_box.pack(side="right", anchor="n", padx=(0, 12))
        self.language_code_var = tk.StringVar(value=LANGUAGE_NAMES[self.language_code])
        tk.Label(language_box, text="Język", bg=bg, fg=muted, font=("Segoe UI", 8)).pack(anchor="w")
        self.language_combo = ttk.Combobox(
            language_box,
            textvariable=self.language_code_var,
            values=tuple(LANGUAGE_NAMES[code] for code in LANGUAGE_CODES),
            state="readonly",
            width=11,
        )
        self.language_combo.pack()
        self.language_combo.bind("<<ComboboxSelected>>", self._on_language_changed)

        body = tk.Frame(self.root, bg=bg, padx=20)
        body.pack(fill="both", expand=True)

        def section(parent, title, subtitle=None):
            card = tk.Frame(parent, bg=panel, padx=16, pady=13, highlightthickness=1, highlightbackground="#223142")
            card.pack(fill="x", pady=(0, 10))
            tk.Label(card, text=title.upper(), bg=panel, fg=accent, font=("Segoe UI", 9, "bold")).pack(anchor="w")
            if subtitle:
                tk.Label(card, text=subtitle, bg=panel, fg=muted, font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 9))
            return card

        ntfy = section(body, "Powiadomienia ntfy", "Alarmy trafiają wyłącznie na ten temat ntfy.")
        self.ntfy_topic_var = tk.StringVar(value=self.cfg.get("ntfy_topic", ""))
        tk.Label(ntfy, text="Topic", bg=panel, fg=fg).pack(anchor="w")
        tk.Entry(ntfy, textvariable=self.ntfy_topic_var, bg=field, fg=fg, insertbackground=fg, relief="flat", font=("Segoe UI", 10)).pack(fill="x", pady=(3, 8), ipady=5)
        ntfy_row = tk.Frame(ntfy, bg=panel)
        ntfy_row.pack(fill="x")
        self.ntfy_server_var = tk.StringVar(value=self.cfg.get("ntfy_server", "https://ntfy.sh"))
        self.ntfy_priority_var = tk.StringVar(value=str(self.cfg.get("ntfy_priority", "4")))
        self.cooldown_var = tk.StringVar(value=str(self.cfg.get("cooldown_seconds", 10.0)))
        tk.Label(ntfy_row, text="Serwer", bg=panel, fg=muted).pack(side="left")
        tk.Entry(ntfy_row, textvariable=self.ntfy_server_var, bg=field, fg=fg, insertbackground=fg, relief="flat", width=34).pack(side="left", padx=(8, 18), ipady=4)
        tk.Label(ntfy_row, text="Priorytet", bg=panel, fg=muted).pack(side="left")
        tk.Entry(ntfy_row, textvariable=self.ntfy_priority_var, bg=field, fg=fg, insertbackground=fg, relief="flat", width=5).pack(side="left", padx=8, ipady=4)
        tk.Label(ntfy_row, text="Powtarzaj co (s)", bg=panel, fg=muted).pack(side="left", padx=(14, 0))
        tk.Entry(ntfy_row, textvariable=self.cooldown_var, bg=field, fg=fg, insertbackground=fg, relief="flat", width=6).pack(side="left", padx=8, ipady=4)

        detect = section(body, "Detekcja i kalibracja", "Przeciągnij myszą po podglądzie gry, aby zaznaczyć obszar czatu.")
        detect_top = tk.Frame(detect, bg=panel)
        detect_top.pack(fill="x", pady=(2, 7))
        self.win_var = tk.StringVar(value=self.cfg.get("window_title_substring", "ROB RUN"))
        tk.Label(detect_top, text="Tytuł okna", bg=panel, fg=muted).pack(side="left")
        tk.Entry(detect_top, textvariable=self.win_var, bg=field, fg=fg, insertbackground=fg, relief="flat", width=20).pack(side="left", padx=8, ipady=3)
        self._preset_display_to_key = {self._tr("preset_auto"): "Auto (okno)"}
        self._preset_display_to_key.update({key: key for key in RESOLUTION_PRESETS if key != "Auto (okno)"})
        preset_key = self.cfg.get("resolution_preset", "Auto (okno)")
        preset_display = self._tr("preset_auto") if preset_key == "Auto (okno)" else preset_key
        self.res_var = tk.StringVar(value=preset_display)
        self.res_combo = ttk.Combobox(detect_top, textvariable=self.res_var, values=tuple(self._preset_display_to_key.keys()), state="readonly", width=15)
        self.res_combo.pack(side="left", padx=(12, 4))
        self.res_var.trace_add("write", lambda *_: self._on_res_changed())

        roi = self.cfg.get("roi") or DEFAULT_CONFIG["roi"]
        self.l_var = tk.StringVar(value=str(roi["left_ratio"]))
        self.t_var = tk.StringVar(value=str(roi["top_ratio"]))
        self.w_var = tk.StringVar(value=str(roi["width_ratio"]))
        self.h_var = tk.StringVar(value=str(roi["height_ratio"]))
        roi_row = tk.Frame(detect, bg=panel)
        roi_row.pack(fill="x", pady=(4, 7))
        for label, variable in (("Lewo", self.l_var), ("Góra", self.t_var), ("Szerokość", self.w_var), ("Wysokość", self.h_var)):
            group = tk.Frame(roi_row, bg=panel)
            group.pack(side="left", padx=(0, 12))
            tk.Label(group, text=label, bg=panel, fg=muted, font=("Segoe UI", 8)).pack(anchor="w")
            tk.Entry(group, textvariable=variable, bg=field, fg=fg, insertbackground=fg, relief="flat", width=8).pack(ipady=3)
        self.scale_var = tk.BooleanVar(value=bool(self.cfg.get("scale_thresholds_by_roi", True)))
        tk.Checkbutton(roi_row, text="Skaluj progi pikseli", variable=self.scale_var, bg=panel, fg=fg, selectcolor=field, activebackground=panel, activeforeground=fg).pack(side="left", padx=5, pady=(12, 0))

        options = section(body, "Start i zasilanie", "Autostart uruchamia monitoring po zalogowaniu; czuwanie blokuje uśpienie.")
        self.autostart_var = tk.BooleanVar(value=bool(self.cfg.get("auto_start_monitoring", False)))
        self.prevent_sleep_var = tk.BooleanVar(value=bool(self.cfg.get("prevent_sleep", True)))
        self.topmost_var = tk.BooleanVar(value=bool(self.cfg.get("always_on_top", False)))
        options_row = tk.Frame(options, bg=panel)
        options_row.pack(fill="x", pady=(2, 0))
        for text, variable in (("Uruchamiaj z Windowsem", self.autostart_var), ("Blokuj uśpienie podczas monitoringu", self.prevent_sleep_var), ("Zawsze na wierzchu", self.topmost_var)):
            tk.Checkbutton(
                options_row, text=text, variable=variable, bg=panel, fg="#f2f6fb",
                selectcolor="#2b4057", activebackground=panel, activeforeground="#ffffff",
                highlightthickness=0, borderwidth=0, relief="flat", padx=5, pady=4,
                font=("Segoe UI", 9),
            ).pack(side="left", padx=(0, 14))
        self.topmost_var.trace_add("write", lambda *_: self._apply_topmost())

        actions = tk.Frame(body, bg=bg)
        actions.pack(fill="x", pady=(1, 8))
        self.start_btn = RoundedButton(actions, text=self._tr("start"), command=self.on_toggle, bg="#1976d2", hover="#2688e0", pressed="#145ca4", min_width=170, height=46, font=("Segoe UI", 10, "bold"), translation_key="start")
        self.start_btn.pack(side="left", padx=(0, 8))
        for key, command in (("test", self.on_test_ping), ("calibrate", self.on_calibrate_roi), ("snapshot", self.on_snap_roi), ("save", self.on_save), ("clear", self.on_clear)):
            RoundedButton(actions, text=self._tr(key), command=command, bg="#1a2735", hover="#2b4057", pressed="#132131", min_width=70, height=42, font=("Segoe UI", 9), translation_key=key).pack(side="left", padx=(0, 7))

        telemetry = tk.Frame(body, bg=panel, padx=12, pady=8, highlightthickness=1, highlightbackground="#223142")
        telemetry.pack(fill="x", pady=(0, 8))
        self.health_lbl = tk.Label(telemetry, text="Gra: oczekiwanie na fokus", bg=panel, fg=muted, font=("Segoe UI", 9, "bold"))
        self.health_lbl.pack(side="left")
        self.network_lbl = tk.Label(telemetry, text="ntfy: nie sprawdzono", bg=panel, fg=muted, font=("Segoe UI", 9))
        self.network_lbl.pack(side="left", padx=14)
        self.ocr_lbl = tk.Label(telemetry, text=self._tr("ocr_available" if self.ocr.available else "ocr_unavailable"), bg=panel, fg=muted, font=("Segoe UI", 9))
        self.ocr_lbl.pack(side="left", padx=16)
        self.ping_lbl = tk.Label(telemetry, text=self._tr("sent_count").format(count=0), bg=panel, fg=fg, font=("Segoe UI", 9, "bold"))
        self.ping_lbl.pack(side="right")

        bar = tk.Frame(body, bg=panel, padx=12, pady=7, highlightthickness=1, highlightbackground="#223142")
        bar.pack(fill="x", pady=(0, 8))
        tk.Label(bar, text="CZERWONE PX", bg=panel, fg=muted, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 10))
        self.canvas = tk.Canvas(bar, height=28, bg=field, highlightthickness=0)
        self.canvas.pack(side="left", fill="x", expand=True)
        self.px_lbl = tk.Label(bar, text="0 px", bg=panel, fg=fg, font=("Consolas", 9), width=9, anchor="e")
        self.px_lbl.pack(side="right", padx=(10, 0))

        log_card = tk.Frame(body, bg=panel, padx=10, pady=8, highlightthickness=1, highlightbackground="#223142")
        log_card.pack(fill="both", expand=True, pady=(0, 12))
        tk.Label(log_card, text="ZDARZENIA", bg=panel, fg=accent, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 5))
        self.log_box = scrolledtext.ScrolledText(log_card, bg=field, fg=fg, relief="flat", state="disabled", font=("Consolas", 9), insertbackground=fg, padx=8, pady=6)
        self.log_box.pack(fill="both", expand=True)
        self._apply_language()

    def _on_res_changed(self, _evt=None):
        preset = self._preset_display_to_key.get(self.res_var.get(), "Auto (okno)")
        profiles = self.cfg.get("resolution_profiles") or {}
        roi = profiles.get(preset) or self.cfg.get("roi") or DEFAULT_CONFIG["roi"]
        self.l_var.set(str(roi.get("left_ratio", 0.015)))
        self.t_var.set(str(roi.get("top_ratio", 0.80)))
        self.w_var.set(str(roi.get("width_ratio", 0.30)))
        self.h_var.set(str(roi.get("height_ratio", 0.18)))
        self.log(f"Profil rozdzielczosci: {preset}")

    def _apply_topmost(self):
        self.root.attributes("-topmost", bool(self.topmost_var.get()))

    def log(self, msg):
        self.log_q.put(f"[{time.strftime('%H:%M:%S')}] {msg}")

    def on_clear(self):
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

    def _draw_spark(self):
        c = self.canvas
        c.delete("all")
        w, h = max(1, c.winfo_width()), max(1, c.winfo_height())
        if len(self.history) < 2:
            return
        max_v = max([x[0] for x in self.history] + [self.cfg.get("min_red_pixels", 220)])
        step = w / float(len(self.history) - 1)
        for i in range(1, len(self.history)):
            px0, _ = self.history[i - 1]
            px1, active1 = self.history[i]
            y0 = h - min(h - 2, (px0 / float(max(1, max_v))) * (h - 4))
            y1 = h - min(h - 2, (px1 / float(max(1, max_v))) * (h - 4))
            c.create_line((i - 1) * step, y0, i * step, y1, fill="#ef4444" if active1 else "#38bdf8", width=2)

    def _pump(self):
        while not self.log_q.empty():
            line = self.log_q.get_nowait()
            self.log_box.configure(state="normal")
            self.log_box.insert("end", line + "\n")
            self.log_box.see("end")
            self.log_box.configure(state="disabled")
        while not self.ui_q.empty():
            px, active = self.ui_q.get_nowait()
            self.history.append((px, active))
            if len(self.history) > 80:
                self.history.pop(0)
            self.px_lbl.configure(text=f"{px} px")
            self._draw_spark()
        while not self.state_q.empty():
            state = self.state_q.get_nowait()
            if state[0] == "status":
                _, label, color, health, health_color = state
                status_key = {
                    "STOP": "status_stop", "URUCHAMIANIE": "status_starting",
                    "ZATRZYMYWANIE": "status_stopping", "PAUZA": "status_pause",
                    "RAID": "status_raid", "SZUKAM": "status_scan",
                    "MONITORING": "status_monitor", "BŁĄD": "status_error",
                }.get(label)
                self.status_lbl.configure(text=self._tr(status_key) if status_key else label, fg=color, bg="#142c22" if color == "#42d392" else ("#321b20" if color == "#ff5d70" else "#2a2114"))
                self.start_btn.set_text(self._tr("start" if label in ("STOP", "BŁĄD") else "stop"), "start" if label in ("STOP", "BŁĄD") else "stop")
                if health:
                    self.health_lbl.configure(text=self._translate_existing_text(health), fg=health_color)
            elif state[0] == "network":
                network_text = state[1]
                if network_text == "ntfy: online":
                    network_text = self._tr("network_online")
                elif network_text.startswith("ntfy: retry za "):
                    seconds = network_text.removeprefix("ntfy: retry za ").removesuffix("s")
                    network_text = self._tr("network_retry").format(seconds=seconds)
                else:
                    network_text = self._tr("network_error")
                self.network_lbl.configure(text=network_text, fg="#42d392" if state[1] == "ntfy: online" else "#ff5d70")
            elif state[0] == "ocr":
                raw_ocr = state[1]
                if "fallback pikselowy" in raw_ocr:
                    ocr_text = self._tr("ocr_fallback")
                elif raw_ocr.lower().startswith("ocr: match"):
                    ocr_text = self._tr("ocr_match") + raw_ocr[raw_ocr.rfind(" "):]
                elif raw_ocr.lower().startswith("ocr: szukam"):
                    ocr_text = self._tr("ocr_search") + raw_ocr[raw_ocr.rfind(" "):]
                elif "brak dopasowania" in raw_ocr:
                    ocr_text = self._tr("ocr_no_match") + raw_ocr[raw_ocr.rfind(" "):]
                elif "dopasowanie" in raw_ocr:
                    ocr_text = self._tr("ocr_match") + raw_ocr[raw_ocr.rfind(" "):]
                elif "niedostępny" in raw_ocr:
                    ocr_text = self._tr("ocr_unavailable") + raw_ocr[raw_ocr.rfind(" "):]
                else:
                    ocr_text = raw_ocr
                matched = raw_ocr.lower().startswith("ocr: match") or ("dopasowanie" in raw_ocr and "brak dopasowania" not in raw_ocr)
                self.ocr_lbl.configure(text=ocr_text, fg="#42d392" if matched else "#91a0b2")
        self.ping_lbl.configure(text=self._tr("sent_count").format(count=self.pings))
        self.root.after(100, self._pump)

    def _set_status(self, label, color, health=None, health_color="#91a0b2"):
        self.state_q.put(("status", label, color, health, health_color))

    def _collect(self):
        def f(var, d):
            try:
                return float(var.get().strip().replace(",", "."))
            except Exception:
                return d
        preset = self._preset_display_to_key.get(self.res_var.get(), "Auto (okno)")
        roi = {
            "left_ratio": max(0.0, min(0.95, f(self.l_var, 0.015))),
            "top_ratio": max(0.0, min(0.95, f(self.t_var, 0.80))),
            "width_ratio": max(0.02, min(1.0, f(self.w_var, 0.30))),
            "height_ratio": max(0.02, min(1.0, f(self.h_var, 0.18))),
        }
        self.cfg["ntfy_topic"] = self.ntfy_topic_var.get().strip()
        self.cfg["ntfy_server"] = self.ntfy_server_var.get().strip().rstrip("/")
        self.cfg["ntfy_priority"] = self.ntfy_priority_var.get().strip() or "4"
        self.cfg["cooldown_seconds"] = max(1.0, min(300.0, f(self.cooldown_var, 10.0)))
        self.cfg["window_title_substring"] = self.win_var.get().strip() or "ROB RUN"
        self.cfg["resolution_preset"] = preset
        self.cfg["scale_thresholds_by_roi"] = bool(self.scale_var.get())
        self.cfg["always_on_top"] = bool(self.topmost_var.get())
        self.cfg["auto_start_monitoring"] = bool(self.autostart_var.get())
        self.cfg["prevent_sleep"] = bool(self.prevent_sleep_var.get())
        self.cfg["language"] = self.language_code
        self.cfg["roi"] = roi
        profiles = self.cfg.setdefault("resolution_profiles", {})
        if preset != "Auto (okno)":
            profiles[preset] = dict(roi)
        return self.cfg

    def _dispatch_alert(self, cfg, text, require_detection=True):
        detector = globals().get("_RAID_DETECTOR")
        if require_detection:
            if detector is None:
                return False, "detector_unavailable"
            if not detector.has_pending_alert():
                return False, "not_pending"
        ok = _send_ntfy_from_alarm(cfg, text)
        if not ok:
            return False, "ntfy_error"
        if require_detection:
            detector.acknowledge_pending_alert(time.monotonic())
        return True, "sent"

    def on_save(self):
        try:
            p = save_config(self._collect())
            self.log(f"OK: zapisano {p}")
            self._set_autostart(self.autostart_var.get())
        except Exception as e:
            messagebox.showerror(self._tr("error"), str(e))

    def on_test_ping(self):
        cfg = self._collect()
        def run():
            try:
                ok, _reason = self._dispatch_alert(cfg, "Test ROB RUN", require_detection=False)
                if ok:
                    self.pings += 1
                    self.log("OK: Test ping wyslany")
                else:
                    self.log("BŁĄD: ntfy nie potwierdził wysyłki; szczegóły w ntfy_debug.log.")
                self.state_q.put(("network", "ntfy: online" if ok else "ntfy: błąd wysyłki"))
            except Exception as e:
                self.log(f"BLAD test ping: {e}")
        threading.Thread(target=run, daemon=True).start()

    def on_calibrate_roi(self):
        cfg = self._collect()
        rect, reason = get_game_client_rect(cfg["window_title_substring"])
        if not rect:
            messagebox.showinfo(self._tr("calibrate_title"), self._tr("calibrate_front").format(reason=reason))
            return
        try:
            with mss.mss() as sct:
                full_frame = np.array(sct.grab(rect))
            rgb = np.ascontiguousarray(full_frame[:, :, :3][:, :, ::-1])
            full_image = Image.fromarray(rgb, mode="RGB")
        except Exception as e:
            messagebox.showerror(self._tr("calibrate_title"), self._tr("calibrate_capture_error").format(error=e))
            return

        scale = min(1.0, 920.0 / rect["width"], 500.0 / rect["height"])
        view_w = max(1, int(rect["width"] * scale))
        view_h = max(1, int(rect["height"] * scale))
        view = full_image.resize((view_w, view_h), Image.Resampling.LANCZOS)
        preview = ImageTk.PhotoImage(view)
        win = tk.Toplevel(self.root)
        win.title(self._tr("calibrate_title"))
        win.configure(bg="#0b1118")
        win.transient(self.root)
        tk.Label(win, text=self._tr("calibrate_prompt"), bg="#0b1118", fg="#e8eef5", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=12, pady=(12, 6))
        canvas = tk.Canvas(win, width=view_w, height=view_h, bg="#0a121b", highlightthickness=1, highlightbackground="#33465a", cursor="crosshair")
        canvas.pack(padx=12, pady=4)
        canvas.create_image(0, 0, image=preview, anchor="nw")
        canvas._photo = preview
        initial = effective_roi_ratios(cfg, rect)
        x1 = initial["left_ratio"] * view_w
        y1 = initial["top_ratio"] * view_h
        x2 = (initial["left_ratio"] + initial["width_ratio"]) * view_w
        y2 = (initial["top_ratio"] + initial["height_ratio"]) * view_h
        roi_id = canvas.create_rectangle(x1, y1, x2, y2, outline="#ff4f63", width=2, fill="#ff4f63", stipple="gray25")
        info = tk.Label(win, text="", bg="#0b1118", fg="#91a0b2", font=("Consolas", 9))
        info.pack(anchor="w", padx=12, pady=4)
        drag = {"x": 0, "y": 0}

        def clamp(value, limit):
            return max(0, min(limit, value))

        def on_down(event):
            drag["x"], drag["y"] = clamp(event.x, view_w), clamp(event.y, view_h)
            canvas.coords(roi_id, drag["x"], drag["y"], drag["x"], drag["y"])

        def on_move(event):
            canvas.coords(roi_id, drag["x"], drag["y"], clamp(event.x, view_w), clamp(event.y, view_h))

        def on_up(event):
            xa, xb = sorted((drag["x"], clamp(event.x, view_w)))
            ya, yb = sorted((drag["y"], clamp(event.y, view_h)))
            if xb - xa < 8 or yb - ya < 8:
                return
            left, top = xa / view_w, ya / view_h
            width, height = (xb - xa) / view_w, (yb - ya) / view_h
            self.l_var.set(f"{left:.4f}")
            self.t_var.set(f"{top:.4f}")
            self.w_var.set(f"{width:.4f}")
            self.h_var.set(f"{height:.4f}")
            real_x1, real_y1 = int(xa / scale), int(ya / scale)
            real_x2, real_y2 = max(real_x1 + 1, int(xb / scale)), max(real_y1 + 1, int(yb / scale))
            sample = full_frame[real_y1:real_y2, real_x1:real_x2]
            red_px, red_ratio = analyze_red_bar(sample)
            if _RAID_DETECTOR is not None:
                banner_px, text_ratio = _RAID_DETECTOR.measure(sample)
            else:
                banner_px, text_ratio = 0, 0.0
            text_ok, recognized, score = self.ocr.recognize(sample)
            info.configure(text=f"ROI {real_x2-real_x1}×{real_y2-real_y1} | czerwone={red_px} ({red_ratio:.3f}) | baner={banner_px} | tekst={text_ratio:.3f} | OCR={score:.2f} {'MATCH' if text_ok else ''}")
            self.log(f"Kalibracja ROI: {self.l_var.get()},{self.t_var.get()},{self.w_var.get()},{self.h_var.get()} | banner_px={banner_px} text_ratio={text_ratio:.4f} OCR={score:.3f}")

        canvas.bind("<Button-1>", on_down)
        canvas.bind("<B1-Motion>", on_move)
        canvas.bind("<ButtonRelease-1>", on_up)
        RoundedButton(win, text=self._tr("calibrate_done"), command=win.destroy, bg="#1976d2", hover="#2688e0", pressed="#145ca4", min_width=150, height=42, translation_key="calibrate_done").pack(anchor="e", padx=12, pady=(4, 12))

    def _set_autostart(self, enabled):
        import winreg

        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        name = "RobRunAlarm"
        if getattr(sys, "frozen", False):
            command = f'"{sys.executable}" --monitor'
        else:
            python = sys.executable
            pythonw = os.path.join(os.path.dirname(python), "pythonw.exe")
            if os.path.exists(pythonw):
                python = pythonw
            command = f'"{python}" "{os.path.abspath(__file__)}" --monitor'
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                winreg.SetValueEx(key, name, 0, winreg.REG_SZ, command)
            else:
                try:
                    winreg.DeleteValue(key, name)
                except FileNotFoundError:
                    pass

    def on_snap_roi(self):
        self.snapshot_cfg = json.loads(json.dumps(self._collect()))
        messagebox.showinfo(self._tr("snapshot_title"), self._tr("snapshot_message"))

    def _snapshot_hotkey_loop(self):
        was_down = False
        while not self.snapshot_stop_ev.wait(0.06):
            is_down = bool(user32.GetAsyncKeyState(0x77) & 0x8000)  # F8
            if is_down and not was_down:
                cfg = json.loads(json.dumps(self.snapshot_cfg))
                rect, reason = get_game_client_rect(cfg.get("window_title_substring", "ROB RUN"))
                if rect:
                    threading.Thread(
                        target=self._capture_roi_snapshot,
                        args=(cfg, rect),
                        daemon=True,
                    ).start()
                else:
                    self.log(f"Zrzut ROI pomini?ty: gra nie jest aktywna ({reason}).")
            was_down = is_down

    def _capture_roi_snapshot(self, cfg, rect):
        roi = effective_roi_ratios(cfg, rect)
        box = make_roi_box(rect, roi)
        try:
            os.makedirs(os.path.dirname(DEBUG_ROI_PATH), exist_ok=True)
            with mss.mss() as sct:
                raw = sct.grab(box)
                frame = np.array(raw)
                mss.tools.to_png(raw.rgb, raw.size, output=DEBUG_ROI_PATH)
            px, ratio = analyze_red_bar(frame)
            banner_px, text_ratio = _RAID_DETECTOR.measure(frame) if _RAID_DETECTOR is not None else (0, 0.0)
            text_match, recognized, score = self.ocr.recognize(frame)
            ocr_label = "niedost?pny" if text_match is None else ("dopasowanie" if text_match else "brak dopasowania")
            self.log(
                f"Zrzut ROI [{cfg.get('resolution_preset', 'Auto (okno)')}] -> {DEBUG_ROI_PATH} "
                f"({box['width']}x{box['height']}) px={px} ratio={ratio:.4f} "
                f"banner_px={banner_px} text_ratio={text_ratio:.4f} OCR={ocr_label} score={score:.3f}"
            )
            self.state_q.put(("ocr", f"OCR: {ocr_label} {score:.2f}"))
        except Exception as e:
            self.log(f"Zrzut ROI nieudany: {type(e).__name__}: {e}")

    def on_close(self):
        self.stop_ev.set()
        self.snapshot_stop_ev.set()
        try:
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
        except Exception:
            pass
        self.root.destroy()

    def on_toggle(self):
        if self.worker and self.worker.is_alive():
            self.stop_ev.set()
            self.start_btn.set_text(self._tr("start"), "start")
            self._set_status("ZATRZYMYWANIE", "#f5bb55", "Zatrzymywanie monitoringu")
            return
        cfg = self._collect()
        if not cfg.get("ntfy_topic"):
            messagebox.showwarning(self._tr("missing_topic_title"), self._tr("missing_topic_message"))
            return
        try:
            path = save_config(cfg)
            self.log(f"Zapisano konfigurację: {path}")
            self._set_autostart(cfg.get("auto_start_monitoring", False))
        except Exception as e:
            self.log(f"Problem z konfiguracją: {e}")
        self.stop_ev.clear()
        self.start_btn.set_text(self._tr("stop"), "stop")
        self._set_status("URUCHAMIANIE", "#42d392", "Czekam na okno gry")
        snap = json.loads(json.dumps({k: v for k, v in cfg.items() if not str(k).startswith("_")}))
        self.worker = threading.Thread(target=self._loop, args=(snap,), daemon=True)
        self.worker.start()

    def _loop(self, cfg):
        last_seen = last_raw = 0.0
        last_ocr = 0.0
        ocr_confirmed_until = 0.0
        active = False
        sent_count = 0
        retry_at = 0.0
        retry_delay = 2.0
        last_reason = None
        was_fg = False
        monitor_error = False
        if _RAID_DETECTOR is not None:
            _RAID_DETECTOR.cfg.cooldown_sec = max(1.0, float(cfg.get("cooldown_seconds", 10.0)))
        self.log(f"Start ({cfg['window_title_substring']}, preset={cfg['resolution_preset']})")
        try:
            if _RAID_DETECTOR is None:
                raise RuntimeError(f"Raid detector unavailable: {_RAID_DETECTOR_ERR}")
            if cfg.get("prevent_sleep", True):
                flags = 0x80000000 | 0x00000001 | 0x00000002
                if not ctypes.windll.kernel32.SetThreadExecutionState(flags):
                    self.log("WARN: Windows rejected the stay-awake setting.")
            with mss.mss() as sct:
                while not self.stop_ev.is_set():
                    rect, reason = get_game_client_rect(cfg["window_title_substring"])
                    if not rect:
                        if was_fg or reason != last_reason:
                            self.log("Gra poza fokusem lub zminimalizowana; monitoring czeka.")
                            last_reason = reason
                            was_fg = False
                        active = False
                        self.ui_q.put((0, False))
                        self._set_status("PAUZA", "#f5bb55", "Gra nie jest na wierzchu — czekam")
                        time.sleep(0.5)
                        continue

                    last_reason = "ok"
                    roi = effective_roi_ratios(cfg, rect)
                    box = make_roi_box(rect, roi)
                    min_px, max_px, reset_px = scaled_pixel_bounds(cfg, box)
                    if not was_fg:
                        self.log(f"Okno {rect['width']}x{rect['height']} ROI=({box['left']},{box['top']},{box['width']}x{box['height']}) min={int(min_px)}")
                        was_fg = True

                    frame = np.array(sct.grab(box))
                    px, ratio = analyze_red_bar(frame)
                    banner_px, text_ratio = (_RAID_DETECTOR.measure(frame) if _RAID_DETECTOR is not None else (0, 0.0))
                    now_mono = time.monotonic()
                    text_confirmed = now_mono < ocr_confirmed_until
                    if banner_px >= 600 and text_ratio >= 0.015 and now_mono - last_ocr >= 1.0:
                        last_ocr = now_mono
                        text_match, ocr_text, ocr_score = self.ocr.recognize(frame)
                        if text_match:
                            ocr_confirmed_until = now_mono + 3.0
                            text_confirmed = True
                            self.log(f"OCR MATCH score={ocr_score:.2f}")
                        if text_match is None:
                            self.state_q.put(("ocr", f"OCR: fallback pikselowy ({self.ocr.reason})"))
                        else:
                            self.state_q.put(("ocr", f"OCR: {'match' if text_match else 'szukam'} {ocr_score:.2f}"))

                    try:
                        _rb_eval = eval_raid_banner(
                            frame, game_focused=True, game_minimized=False,
                            self_on_top=False, text_confirmed=text_confirmed,
                        )
                    except Exception as _rb_e:
                        _rb_eval = {"triggered": False, "reason": f"err:{_rb_e}", "banner_px": banner_px, "delta_px": 0, "text_ratio": text_ratio, "hits": 0}
                    self._last_banner_eval = _rb_eval
                    now_wall = time.time()
                    if now_wall - last_raw >= 2.0:
                        self.log(
                            f"RAW px={px} ratio={ratio:.4f} active={int(active)} "
                            f"| BANNER trig={int(bool(_rb_eval.get('triggered')))} "
                            f"px={banner_px} d={_rb_eval.get('delta_px', 0)} "
                            f"txt={text_ratio:.4f} OCR={int(text_confirmed)} "
                            f"h={_rb_eval.get('hits', 0)} r={_rb_eval.get('reason', '')}"
                        )
                        last_raw = now_wall

                    matched = (min_px <= px <= max_px) and (cfg["min_red_ratio"] <= ratio <= cfg["max_red_ratio"])
                    if matched:
                        last_seen = now_wall
                        if not active:
                            active = True
                            self.log("Czerwony obszar wykryty; sprawdzam komunikat.")
                    elif active and (now_wall - last_seen > cfg["raid_hold_seconds"]) and (px < reset_px):
                        active = False
                        sent_count = 0
                        retry_at = 0.0
                        retry_delay = 2.0
                        self.log("Red banner cleared; alert ended.")

                    if active and _RAID_DETECTOR is not None and _RAID_DETECTOR.has_pending_alert():
                        self._set_status("RAID", "#ff5d70", "Komunikat potwierdzony — wysyłam ntfy", "#ff5d70")
                        if now_mono >= retry_at and sent_count < int(cfg.get("max_burst", 999999)):
                            ok, result = self._dispatch_alert(cfg, "YOUR BASE IS BEING RAIDED \U0001f6a8\U0001f6a8\U0001f6a8")
                            if ok:
                                sent_count += 1
                                self.pings += 1
                                retry_at = 0.0
                                retry_delay = 2.0
                                self.state_q.put(("network", "ntfy: online"))
                                self.log(f"ALARM #{sent_count} sent (banner={banner_px}, OCR={int(text_confirmed)})")
                            elif result == "ntfy_error":
                                retry_at = now_mono + retry_delay
                                self.state_q.put(("network", f"ntfy: retry za {retry_delay:.0f}s"))
                                self.log(f"ntfy did not respond; retrying in {retry_delay:.0f}s")
                                retry_delay = min(60.0, retry_delay * 2.0)
                            else:
                                self.log(f"Alert zablokowany: {result}")
                    elif active:
                        self._set_status("SZUKAM", "#42a5f5", "Gra aktywna — czekam na komunikat")
                    else:
                        self._set_status("MONITORING", "#42d392", "Gra aktywna — monitoring działa")

                    self.ui_q.put((px, active))
                    time.sleep(max(0.05, float(cfg.get("check_interval", 0.25))))
        except Exception as e:
            monitor_error = True
            self.log(f"Błąd monitoringu: {type(e).__name__}: {e}")
            self._set_status("BŁĄD", "#ff5d70", "Monitoring zatrzymany — sprawdź dziennik zdarzeń")
        finally:
            try:
                ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
            except Exception:
                pass
            self.log("Monitoring zatrzymany.")
            if monitor_error:
                self._set_status("BŁĄD", "#ff5d70", "Monitoring zatrzymany — sprawdź dziennik zdarzeń")
            else:
                self._set_status("STOP", "#f5bb55", "Monitoring wyłączony")


def main():
    enable_dpi()
    root = tk.Tk()
    app = AlarmApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    if "--monitor" in sys.argv:
        root.after(1200, app.on_toggle)
    root.mainloop()

if __name__ == "__main__":
    main()

