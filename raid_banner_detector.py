from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import threading
import numpy as np


@dataclass
class BannerDetectorConfig:
    delta_px_min: int = 300
    banner_px_min: int = 1200
    text_ratio_min: float = 0.08
    confirm_frames: int = 1
    hold_frames_for_static_banner: int = 2
    cooldown_sec: float = 10.0


class RaidBannerDetector:
    def __init__(self, cfg: BannerDetectorConfig | None = None) -> None:
        self.cfg = cfg or BannerDetectorConfig()
        self._lock = threading.Lock()
        self._prev_banner_px: int | None = None
        self._hits: int = 0
        self._static_hits: int = 0
        self._last_alert_ts: float = -1e9
        self._pending_alert: bool = False
        self._last_snapshot: dict = {}
        self._history: deque[int] = deque(maxlen=10)

    @staticmethod
    def measure(roi_bgr: np.ndarray) -> tuple[int, float]:
        """Return banner pixel count and bright-text ratio without changing detector state."""
        if roi_bgr is None or roi_bgr.size == 0 or roi_bgr.ndim != 3 or roi_bgr.shape[2] < 3:
            return 0, 0.0

        b = roi_bgr[:, :, 0].astype(np.int16)
        g = roi_bgr[:, :, 1].astype(np.int16)
        r = roi_bgr[:, :, 2].astype(np.int16)

        red_mask = (r >= 145) & (g <= 95) & (b <= 95) & ((r - g) >= 65)
        bright_mask = (r >= 175) & (g >= 150) & (b >= 145)

        banner_mask = red_mask.copy()
        banner_mask[1:, :] |= red_mask[:-1, :]
        banner_mask[:-1, :] |= red_mask[1:, :]
        banner_mask[:, 1:] |= red_mask[:, :-1]
        banner_mask[:, :-1] |= red_mask[:, 1:]

        banner_px = int(np.count_nonzero(banner_mask))
        text_px = int(np.count_nonzero(banner_mask & bright_mask))
        text_ratio = (text_px / banner_px) if banner_px > 0 else 0.0
        return banner_px, text_ratio

    def reset(self) -> None:
        with self._lock:
            self._prev_banner_px = None
            self._hits = 0
            self._static_hits = 0
            self._pending_alert = False

    def consume_pending_alert(self, now_ts: float) -> tuple[bool, dict]:
        with self._lock:
            snap = dict(self._last_snapshot)
            if not self._pending_alert:
                return False, snap
            if (now_ts - self._last_alert_ts) < self.cfg.cooldown_sec:
                return False, snap
            self._pending_alert = False
            self._last_alert_ts = now_ts
            snap["triggered"] = True
            snap["reason"] = "alert_consumed"
            return True, snap

    def has_pending_alert(self) -> bool:
        with self._lock:
            return self._pending_alert

    def acknowledge_pending_alert(self, now_ts: float) -> bool:
        """Clear a pending alert only after the notification endpoint accepted it."""
        with self._lock:
            if not self._pending_alert:
                return False
            self._pending_alert = False
            self._last_alert_ts = now_ts
            return True

    def evaluate(
        self,
        roi_bgr: np.ndarray,
        *,
        now_ts: float,
        game_focused: bool,
        game_minimized: bool,
        self_on_top: bool,
        text_confirmed: bool = False,
    ) -> dict:
        with self._lock:
            if game_minimized or not game_focused or self_on_top:
                self._hits = 0
                self._static_hits = 0
                res = {
                    "triggered": False,
                    "pending": self._pending_alert,
                    "reason": "paused_or_unfocused",
                    "banner_px": 0,
                    "delta_px": 0,
                    "text_ratio": 0.0,
                    "hits": 0,
                }
                self._last_snapshot = dict(res)
                return res

            if roi_bgr is None or roi_bgr.size == 0:
                res = {
                    "triggered": False,
                    "pending": self._pending_alert,
                    "reason": "empty_roi",
                    "banner_px": 0,
                    "delta_px": 0,
                    "text_ratio": 0.0,
                    "hits": 0,
                }
                self._last_snapshot = dict(res)
                return res

            banner_px, text_ratio = self.measure(roi_bgr)

            prev = self._prev_banner_px if self._prev_banner_px is not None else banner_px
            delta_px = banner_px - prev
            self._prev_banner_px = banner_px
            self._history.append(banner_px)

            base_banner_ok = (banner_px >= self.cfg.banner_px_min) and (
                text_ratio >= self.cfg.text_ratio_min or text_confirmed
            )
            jump_ok = base_banner_ok and (delta_px >= self.cfg.delta_px_min)

            if base_banner_ok and abs(delta_px) < self.cfg.delta_px_min:
                self._static_hits += 1
            else:
                self._static_hits = 0

            static_ok = base_banner_ok and (self._static_hits >= self.cfg.hold_frames_for_static_banner)
            looks_like_banner = jump_ok or static_ok

            if looks_like_banner:
                self._hits += 1
            elif not base_banner_ok:
                self._hits = max(0, self._hits - 1)

            cooldown_ok = (now_ts - self._last_alert_ts) >= self.cfg.cooldown_sec
            fired_now = False
            if (self._hits >= self.cfg.confirm_frames) and cooldown_ok:
                self._pending_alert = True
                fired_now = True
                self._hits = 0
                self._static_hits = 0

            reason = (
                "alert"
                if fired_now
                else ("pending" if self._pending_alert else ("confirming" if looks_like_banner else ("holding" if base_banner_ok else "idle")))
            )

            res = {
                "triggered": fired_now,
                "pending": self._pending_alert,
                "reason": reason,
                "banner_px": banner_px,
                "delta_px": delta_px,
                "text_ratio": round(text_ratio, 4),
                "hits": self._hits,
            }
            self._last_snapshot = dict(res)
            return res

