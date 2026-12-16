"""Lightweight page inventory. No tracing or OCR runs here."""

import re
import base64
import pymupdf as pdf
import cv2
import numpy as np


def inventory(raw):
    with pdf.open(stream=raw) as doc:
        if doc.needs_pass or not 1 <= len(doc) <= 80:
            raise ValueError
        result = []
        for page in doc:
            body = " ".join(page.get_text().split())
            scale = min(2, 660 / max(page.rect.width, page.rect.height))
            pix = page.get_pixmap(
                matrix=pdf.Matrix(scale, scale), colorspace=pdf.csGRAY
            )
            img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width)
            strokes = cv2.morphologyEx(
                (img < 225).astype(np.uint8), cv2.MORPH_OPEN, np.ones((1, 30), np.uint8)
            )
            horizontal = cv2.connectedComponents(strokes)[0] - 1
            hint = bool(
                re.search(
                    r"\b(wiring diagram|schematic|interconnect diagram|wire diagram)\b",
                    body,
                    re.I,
                )
            )
            tags = len(re.findall(r"\b(?:W[-.]?\d+|[A-Z]\d{2,}[A-Z]\d+)\b", body, re.I))
            likely = (
                hint
                or (
                    tags >= 2
                    and horizontal >= 1
                    and (
                        len(body) < 1000
                        or len(page.get_drawings()) > 30
                        and not re.search(r"\bTable \d", body, re.I)
                    )
                )
                or (len(body) < 600 and horizontal >= 6)
            )
            result.append(
                dict(
                    number=page.number + 1,
                    text=body[:50000],
                    likely=bool(likely),
                    thumb=base64.b64encode(
                        pix.tobytes("jpeg", jpg_quality=78)
                    ).decode(),
                )
            )
        return result
