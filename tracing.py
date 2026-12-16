"""Page coordinates are PDF points or source pixels for plain images."""

from panels import image_rows, detect
import base64
import csv
import re
import subprocess
from math import dist, sqrt
from statistics import median

import cv2
import numpy as np
import pymupdf as pdf

ID = re.compile(r"(?=.*[A-Za-z])(?=.*\d)[A-Za-z0-9][A-Za-z0-9.:/_+-]{1,49}")
WIRE = re.compile(r"^(?:WIRE|W|CBL|NET|CABLE)[-_.]?\d", re.I)


def raster(gray, scale):
    """Separate long line strokes from lettering before local OCR."""
    ink = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]
    length = max(16, min(55, min(gray.shape) // 30))
    strokes = []
    mask = np.zeros_like(gray)
    for horizontal in (True, False):
        kernel = (length, 1) if horizontal else (1, length)
        lines = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones(kernel[::-1], np.uint8))
        mask |= lines
        for x, y, w, h, area in cv2.connectedComponentsWithStats(lines)[2][1:].tolist():
            if horizontal and w > h * 4:
                a, b = (x, y + h / 2), (x + w, y + h / 2)
            elif not horizontal and h > w * 4:
                a, b = (x + w / 2, y), (x + w / 2, y + h)
            else:
                continue
            strokes.append(tuple((i / scale, j / scale) for i, j in (a, b)))
    clean = gray.copy()
    clean[cv2.dilate(mask, np.ones((3, 3), np.uint8)) > 0] = 255
    try:
        data = subprocess.run(
            ["tesseract", "stdin", "stdout", "--psm", "11", "tsv"],
            input=cv2.imencode(".png", clean)[1].tobytes(),
            capture_output=True,
            timeout=60,
            check=True,
        )
    except (OSError, subprocess.SubprocessError):
        return strokes, [], "OCR unavailable • add traces manually"
    words = []
    for row in csv.DictReader(
        data.stdout.decode().splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE
    ):
        if row["text"]:
            x, y, w, h = [
                int(row[k]) / scale for k in ("left", "top", "width", "height")
            ]
            words.append((x, y, x + w, y + h, row["text"]))
    return strokes, words, "Scan / OCR"


def routes(lines, tol):
    # Snap nearby endpoints. Never join two strokes just because they cross.
    buckets, nodes, graph = {}, [], []

    def node(p):
        x, y = (int(t // tol) for t in p)
        for i in range(x - 1, x + 2):
            for j in range(y - 1, y + 2):
                for k in buckets.get((i, j), []):
                    if dist(p, nodes[k]) <= tol:
                        return k
        buckets.setdefault((x, y), []).append(len(nodes))
        nodes.append(p)
        graph.append(set())
        return len(nodes) - 1

    for a, b in lines:
        if dist(a, b) > tol:
            i, j = node(a), node(b)
            if i != j:
                graph[i].add(j)
                graph[j].add(i)
    for start, edges in enumerate(graph):
        if len(edges) != 1:
            continue
        prev, cur = start, next(iter(edges))
        path = [nodes[start], nodes[cur]]
        while len(graph[cur]) == 2:
            prev, cur = cur, next(iter(graph[cur] - {prev}))
            path.append(nodes[cur])
        if len(graph[cur]) == 1 and start < cur:
            yield path


def match(lines, words):
    refs = [(*w[:4], w[4]) for w in words if ID.fullmatch(w[4])]
    if not refs:
        return []
    unit = max(2, median(w[3] - w[1] for w in refs))

    def gap(p, w):
        x, y = p
        return dist(p, (max(w[0], min(x, w[2])), max(w[1], min(y, w[3]))))

    def nearest(pt):
        choices = [(gap(pt, w), w) for w in refs if not WIRE.match(w[4])]
        return min(choices, default=(float("inf"), None))

    rows = []
    for path in routes(lines, unit * 0.27):
        if dist(path[0], path[-1]) < unit * 3:
            continue
        axis = int(abs(path[0][1] - path[-1][1]) > abs(path[0][0] - path[-1][0]))
        if path[-1][axis] < path[0][axis]:
            path.reverse()
        da, a = nearest(path[0])
        db, b = nearest(path[-1])
        if any(
            abs(p[1 - axis] - (w[1 - axis] + w[3 - axis]) / 2) > unit * 1.35
            for p, w in [(path[0], a), (path[-1], b)]
            if w
        ):
            continue
        if max(da, db) > unit * 4 or a == b:
            continue
        labels = []
        for w in refs:
            if w in (a, b):
                continue
            x, y = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
            for (u, v), (r, s) in zip(path, path[1:]):
                dx, dy = r - u, s - v
                t = ((x - u) * dx + (y - v) * dy) / (dx * dx + dy * dy)
                if 0 < t < 1:
                    d = dist((x, y), (u + t * dx, v + t * dy))
                    if d < unit * 1.65:
                        labels.append((not WIRE.match(w[4]), d, w))
        tag = min(labels)[2] if labels else None
        rows.append(
            dict(
                wire=tag[4] if tag else "",
                src=a[4],
                dst=b[4],
                path=path,
                boxes=[w[:4] for w in (a, b, tag) if w],
            )
        )
    return sorted(rows, key=lambda r: r["path"][0][1])


def overlaps(gray, scale):
    """Return pairs of intersecting circular outlines in sheet coordinates."""
    ratio = min(1, 1100 / max(gray.shape))
    small = cv2.resize(gray, None, fx=ratio, fy=ratio, interpolation=cv2.INTER_AREA)
    size = min(small.shape)
    if size < 32:
        return []
    found = cv2.HoughCircles(
        cv2.GaussianBlur(small, (5, 5), 1.2),
        cv2.HOUGH_GRADIENT_ALT,
        1.5,
        max(10, size / 22),
        param1=180,
        param2=0.85,
        minRadius=max(6, size // 35),
        maxRadius=size // 2,
    )
    if found is None:
        return []
    circles = sorted(
        ([float(v) / (ratio * scale) for v in c] for c in found[0][:64]),
        key=lambda c: c[0],
    )
    rows = []
    for i, a in enumerate(circles):
        for j, b in enumerate(circles[:i]):
            if abs(a[2] - b[2]) < dist(a[:2], b[:2]) < a[2] + b[2]:
                bounds = [[x + d * r, y + d * r] for x, y, r in (b, a) for d in (-1, 1)]
                rows.append(
                    dict(
                        wire=f"Pair {len(rows)+1}",
                        src=f"Circle {j+1}",
                        dst=f"Circle {i+1}",
                        path=bounds,
                        circles=[b, a],
                    )
                )
    return rows


def analyze(raw, venn=False, selected=None):
    with pdf.open(stream=raw) as doc:
        if doc.needs_pass or not 1 <= len(doc) <= 80:
            raise ValueError
        numbers = list(range(1, len(doc) + 1)) if selected is None else selected
        if (
            not isinstance(numbers, list)
            or not numbers
            or any(type(n) is not int or not 1 <= n <= len(doc) for n in numbers)
            or numbers != sorted(set(numbers))
        ):
            raise ValueError("Invalid selection")
        pages = []
        vocab = (
            set(
                re.findall(
                    r"\b[A-Z0-9]{3,}\b",
                    " ".join(doc[n - 1].get_text() for n in numbers),
                )
            )
            if doc.is_pdf and not venn
            else set()
        )
        for n in numbers:
            page = doc[n - 1]
            width, height = page.rect.width, page.rect.height
            scale = min(
                3 if doc.is_pdf else 1.5,
                14000 / max(width, height),
                sqrt(min(12e6, 100e6 / len(numbers)) / (width * height)),
            )
            pix = page.get_pixmap(matrix=pdf.Matrix(scale, scale), colorspace=pdf.csRGB)
            gray = cv2.cvtColor(
                np.frombuffer(pix.samples, dtype=np.uint8).reshape(
                    pix.height, pix.width, 3
                ),
                cv2.COLOR_RGB2GRAY,
            )
            image = base64.b64encode(pix.tobytes("png")).decode()
            if venn:
                pages.append(
                    dict(
                        width=width,
                        height=height,
                        image=image,
                        mode="Venn circles",
                        rows=overlaps(gray, scale),
                    )
                )
                continue
            rot = page.rotation_matrix
            words = [
                (*tuple(pdf.Rect(w[:4]) * rot), w[4]) for w in page.get_text("words")
            ]
            lines = [
                (tuple(t[1] * rot), tuple(t[2] * rot))
                for d in page.get_drawings()
                if d["type"] != "f"
                for t in d["items"]
                if t[0] == "l"
            ]
            native = image_rows(page, vocab) if doc.is_pdf else []
            if not doc.is_pdf and page.number == 0:
                source = cv2.imdecode(
                    np.frombuffer(raw, np.uint8), cv2.IMREAD_GRAYSCALE
                )
                if source is not None and source.size <= 24e6:
                    try:
                        native = detect(source)
                    except (OSError, subprocess.SubprocessError):
                        native = []
                    for row in native:
                        for group in row["path"] + row["boxes"]:
                            for i in range(len(group)):
                                group[i] *= (
                                    height / source.shape[0]
                                    if i % 2
                                    else width / source.shape[1]
                                )
                        row["panel"] = 1
            mode = "Vector PDF"
            if native:
                mode = "Panel OCR"
            elif len(words) > 80 and len(lines) < 4 and not page.get_images():
                mode = "Text page"
            elif not lines or not any(ID.fullmatch(w[4]) for w in words):
                strokes, ocr, mode = raster(gray, scale)
                lines = strokes or lines
                if not any(ID.fullmatch(w[4]) for w in words):
                    words = ocr
            vector = [] if mode == "Text page" else match(lines, words)
            if len(words) > 100 and len(lines) < len(words) // 2:
                vector = [
                    r
                    for r in vector
                    if r["wire"] and (WIRE.match(r["wire"]) or len(r["path"]) > 2)
                ]
            # Vector source for deep zoom on large drawings. Keep raster fallback.
            if (
                doc.is_pdf
                and not page.get_images()
                and max(width, height) > 1000
                and lines
            ):
                svg = page.get_svg_image(text_as_path=True).encode()
                if len(svg) < 5000000:
                    image = "svg:" + base64.b64encode(svg).decode()
            pages.append(
                dict(
                    width=width,
                    height=height,
                    image=image,
                    mode=mode,
                    rows=native + vector,
                )
            )
        for n, result in zip(numbers, pages):
            result["number"] = n
        return pages
