"""Optional Windows OCR verification for the Rob Run raid banner."""

from __future__ import annotations

import asyncio
from difflib import SequenceMatcher
import io
import re
import threading

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

try:
    from winrt.windows.media.ocr import OcrEngine
    from winrt.windows.graphics.imaging import BitmapDecoder
    from winrt.windows.storage.streams import DataWriter, InMemoryRandomAccessStream
except Exception as exc:  # WinRT OCR is optional; color detection remains available.
    OcrEngine = BitmapDecoder = DataWriter = InMemoryRandomAccessStream = None
    OCR_IMPORT_ERROR = str(exc)
else:
    OCR_IMPORT_ERROR = None


class RaidTextRecognizer:
    """Recognize the fixed English raid phrase, with tolerant OCR matching."""

    target = "yourbaseisunderattack"

    def __init__(self) -> None:
        self._local = threading.local()
        self.available = OcrEngine is not None
        self.reason = "Windows OCR dostępny" if self.available else "Windows OCR niedostępny"

    def _engine(self):
        engine = getattr(self._local, "engine", None)
        if engine is None and self.available:
            engine = OcrEngine.try_create_from_user_profile_languages()
            self._local.engine = engine
            if engine is None:
                self.reason = "Brak języka OCR w Windows"
        return engine

    @staticmethod
    async def _recognize(png_data: bytes, engine) -> str:
        stream = InMemoryRandomAccessStream()
        writer = DataWriter(stream)
        writer.write_bytes(png_data)
        await writer.store_async()
        writer.detach_stream()
        stream.seek(0)
        decoder = await BitmapDecoder.create_async(stream)
        bitmap = await decoder.get_software_bitmap_async()
        result = await engine.recognize_async(bitmap)
        return result.text or ""

    @classmethod
    def _matches(cls, text: str) -> tuple[bool, float]:
        normalized = re.sub(r"[^a-z]", "", (text or "").lower())
        if not normalized:
            return False, 0.0
        min_len = max(10, len(cls.target) - 6)
        max_len = len(cls.target) + 7
        best = 0.0
        for start in range(len(normalized)):
            for size in range(min_len, max_len + 1):
                candidate = normalized[start : start + size]
                if len(candidate) < min_len:
                    continue
                best = max(best, SequenceMatcher(None, cls.target, candidate).ratio())
        return best >= 0.73, best

    def recognize(self, frame_bgra: np.ndarray) -> tuple[bool | None, str, float]:
        """Return match, OCR text, and similarity. None means OCR was unavailable."""
        engine = self._engine()
        if engine is None:
            return None, "", 0.0
        try:
            if frame_bgra is None or frame_bgra.ndim != 3 or frame_bgra.shape[2] < 3:
                return False, "", 0.0
            rgb = frame_bgra[:, :, :3][:, :, ::-1]
            image = Image.fromarray(rgb, mode="RGB")
            image = image.resize((image.width * 4, image.height * 4), Image.Resampling.LANCZOS)
            image = ImageEnhance.Contrast(image).enhance(1.45)
            image = image.filter(ImageFilter.SHARPEN)
            buf = io.BytesIO()
            image.save(buf, format="PNG")
            text = asyncio.run(self._recognize(buf.getvalue(), engine))
            matched, score = self._matches(text)
            return matched, text, score
        except Exception as exc:
            self.reason = f"OCR błąd: {type(exc).__name__}"
            return None, "", 0.0
