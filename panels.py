from collections import Counter, namedtuple
import cv2 as cv
import numpy as np
import subprocess, re, os

Word = namedtuple("Word", "x y end text")


def labels(gray):
    ink = (gray < 175).astype("uint8")
    if gray.shape[0] > 1:
        ink -= cv.morphologyEx(ink, cv.MORPH_OPEN, np.ones((35, 1), np.uint8))
    stats = cv.connectedComponentsWithStats(ink)[2][1:].tolist()
    counts = Counter(
        h for x, y, w, h, a in stats if 5 <= h <= 90 and 0.2 * h < w < 1.4 * h
    )
    if not counts or counts.most_common(1)[0][1] < 16:
        return [], 0
    u = counts.most_common(1)[0][0]
    mask = np.zeros_like(ink)
    for x, y, w, h, a in stats:
        if 0.74 * u <= h <= 1.2 * u and 0.12 * u < w < 2 * u and a >= u:
            mask[y : y + h, x : x + w] = 1
    groups = cv.connectedComponentsWithStats(
        cv.dilate(mask, np.ones((1, int(0.92 * u) | 1), np.uint8))
    )[2][1:].tolist()
    crops = []
    for x, y, w, h, a in groups:
        if h > 1.35 * u or w > 16 * u:
            continue
        pad = int(0.92 * u) // 2
        left, right = x + pad, x + w - pad
        crop = gray[y : y + h, left:right]
        if crop.size:
            if w < 2 * u and 0.26 * u < crop.shape[1] < 1.4 * u:
                crop = cv.hconcat(
                    [
                        crop,
                        np.full((h, 5), 255, np.uint8),
                        crop,
                        np.full((h, 5), 255, np.uint8),
                        crop,
                    ]
                )
            crops.append((left, y + (h - 1) / 2, right, crop))
    if not crops or len(crops) > 700:
        return [], 0
    result = []
    for offset in range(0, len(crops), 85):
        part = crops[offset : offset + 85]
        canvas = np.full((len(part) * 72, 640), 255, np.uint8)
        for i, (*_, crop) in enumerate(part):
            patch = cv.resize(
                crop,
                (round(28 * crop.shape[1] / crop.shape[0]), 28),
                interpolation=cv.INTER_LINEAR,
            )
            if patch.shape[1] < 600:
                canvas[i * 72 + 20 : i * 72 + 48, 25 : 25 + patch.shape[1]] = patch
        proc = subprocess.run(
            [
                "tesseract",
                "stdin",
                "stdout",
                "--psm",
                "6",
                "-c",
                "tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
                "tsv",
            ],
            input=cv.imencode(".png", canvas)[1].tobytes(),
            capture_output=True,
            timeout=15,
            env=dict(os.environ, OMP_THREAD_LIMIT="1"),
        )
        for line in proc.stdout.decode().splitlines()[1:]:
            a = line.split("\t")
            if len(a) == 12 and a[11] and a[0] == "5":
                i = (int(a[7]) + int(a[9]) // 2) // 72
                if i < len(part):
                    result.append(
                        Word(
                            *part[i][:3],
                            (
                                a[11][0]
                                if len(set(a[11])) == 1
                                and part[i][2] - part[i][0] < 1.1 * u
                                else a[11]
                            )
                        )
                    )
    return result, u


COLORS = set(
    "WHT BLU RED GRN BLK YEL ORG BRN GRY VIO PNK W B R G WH BK RD BU GN YE".split()
)


def detect(gray, vocabulary=()):
    words, u = labels(gray)
    if not u:
        return []
    anchors = []
    for w in words:
        if len(w.text) < 4 or not re.search("[0-9]", w.text):
            continue
        for color in words:
            if (
                color.text in COLORS
                and 0 < color.x - w.end < 2 * u
                and abs(color.y - w.y) < 0.35 * u
            ):
                anchors.append(Word(w.x, w.y, color.end, w.text + " " + color.text))
    if len(anchors) < 2 or len(anchors) > 300:
        return []
    headers = [
        w
        for w in words
        if len(w.text) >= 3
        and not any(w.x == a.x and w.y == a.y for a in anchors)
        and (re.search("[0-9]", w.text) or "TB" in w.text)
        and re.search("[A-Z]", w.text)
    ]
    pins = {}
    for w in words:
        if len(w.text) > 2 or w.end - w.x > 2.2 * u:
            continue
        options = [
            h
            for h in headers
            if 0 < w.y - h.y < 24 * u and abs((h.x + h.end - w.x - w.end) / 2) < 9 * u
        ]
        if not any(
            abs((v.x + v.end - w.x - w.end) / 2) < 0.7 * u
            and u < abs(v.y - w.y) < 9 * u
            and len(v.text) <= 2
            for v in words
        ):
            continue
        options = [
            h
            for h in options
            if h.end - h.x > 1.9 * u and not re.match(r"^\d+R\d+$", h.text)
        ]
        if options:
            pins[w] = min(
                options,
                key=lambda h: (w.y - h.y) + abs(h.x + h.end - w.x - w.end) * 0.25,
            )
    ink = (gray < 180).astype("uint8")
    # Ignore text when measuring continuity of interrupted strokes.
    for w in words:
        if len(w.text) > 3:
            ink[max(0, int(w.y - 0.65 * u)) : int(w.y + 0.7 * u), w.x : w.end] = 0
    vertical = cv.morphologyEx(
        ink, cv.MORPH_CLOSE, np.ones((int(1.3 * u) | 1, 1), np.uint8)
    )

    def support(y, x1, x2):
        if x2 - x1 < 0.65 * u:
            return 0
        row = ink[max(0, round(y) - 2) : round(y) + 3, x1:x2]
        return float(row.sum(axis=1).max() / (x2 - x1))

    def box(w):
        return [w.x, w.y - u * 0.55, w.end, w.y + u * 0.55]

    def ref(w):
        raw = pins[w].text

        def similar(v):
            return len(v) == len(raw) and all(
                c == d
                or any(
                    c in group and d in group
                    for group in ("B8", "I1L", "O0", "UJ", "S5", "Z2")
                )
                for c, d in zip(v, raw)
            )

        choices = [v for v in vocabulary if similar(v)]
        name = choices[0] if len(choices) == 1 and raw not in choices else raw
        return name + ":" + w.text

    candidates = []
    for a in anchors:
        for direction in [1, -1]:

            def pos(w):
                return (w.x, w.end) if direction > 0 else (-w.end, -w.x)

            left, right = pos(a)
            local = [
                w
                for w in pins
                if 0 < left - pos(w)[1] < 11 * u and abs(w.y - a.y) < 0.4 * u
            ]
            if not local:
                continue
            start = max(local, key=lambda w: pos(w)[1])
            if (
                support(a.y, *sorted([direction * pos(start)[1], direction * left]))
                < 0.14
            ):
                continue
            for end in pins:
                x2 = pos(end)[0]
                if x2 - right < 4 * u:
                    continue
                other = [
                    b
                    for b in anchors
                    if abs(b.y - end.y) < 0.4 * u
                    and right < pos(b)[0]
                    and 0 < x2 - pos(b)[1] < 11 * u
                ]
                b = max(other, key=lambda v: pos(v)[1]) if other else None
                if b and a.text != b.text:
                    continue
                if any(
                    abs(v.y - end.y) < 0.4 * u and 0 < pos(end)[0] - pos(v)[1] < 4 * u
                    for v in pins
                ):
                    continue
                limit = pos(b)[0] if b else x2
                if limit - right < u:
                    continue
                y0, y1 = a.y, end.y
                turn = []
                if abs(y1 - y0) < u * 0.4:
                    score = support(y0, *sorted([direction * right, direction * limit]))
                    if score < 0.32:
                        continue
                elif abs(y1 - y0) > 2.5 * u:
                    lo, hi = sorted([direction * right, direction * limit])
                    top, bot = sorted([round(y0), round(y1)])
                    vert = ink[top : bot + 1, lo:hi].mean(axis=0)
                    best = 0
                    for col in np.where(vert > 0.36)[0]:
                        x = int(col) + lo
                        if vertical[top + 2 : bot - 2, x].mean() < 0.94:
                            continue
                        if (
                            vertical[max(0, top - u), x]
                            or vertical[min(len(ink) - 1, bot + u), x]
                        ):
                            continue
                        before = support(y0, *sorted([direction * right, x]))
                        after = support(y1, *sorted([x, direction * limit]))
                        value = min(before, after, float(vert[col]))
                        if value > best:
                            best = value
                            turn = [[x, y0], [x, y1]]
                    if best < 0.31:
                        continue
                    score = best
                else:
                    continue
                path = [[direction * pos(start)[1], y0], *turn, [direction * x2, y1]]
                first, last = (start, end) if direction == 1 else (end, start)
                if direction < 0:
                    path.reverse()

                row = dict(
                    wire=a.text,
                    src=ref(first),
                    dst=ref(last),
                    path=path,
                    boxes=[box(w) for w in [first, last, a] + ([b] if b else [])],
                )
                candidates.append((score + bool(b) * 0.2, a, b, first, last, row))
    used = set()
    rows = []
    for _, a, b, first, last, row in sorted(candidates, key=lambda v: -v[0]):
        if any(w in used for w in (a, b, first, last) if w):
            continue
        used.update([a, b, first, last])
        rows.append(row)
    # A labeled lead may stop at a junction instead of another pin.
    # Preserve only its supported span. Do not infer a path through a component.
    for tag in words:
        if not re.fullmatch(r"[A-Z]+[0-9]{2,}[A-Z][0-9]{2,}", tag.text):
            continue
        if any(a.x == tag.x and a.y == tag.y for a in anchors):
            continue
        terminals = [
            pin
            for pin in pins
            if 0 < tag.x - pin.end < 10 * u and abs(pin.y - tag.y) < 0.35 * u
        ]
        if not terminals:
            continue
        start = max(terminals, key=lambda v: v.end)
        if support(tag.y, start.end, tag.x) < 0.6:
            continue
        y = int(round(tag.y))
        horizontal = ink[y - 2 : y + 3, tag.end :].max(axis=0)
        outset = np.flatnonzero(horizontal)
        if len(outset) == 0 or outset[0] > u:
            continue
        horizontal[: outset[0]] = 1
        gap = np.where(horizontal == 0)[0]
        length = int(gap[0]) if len(gap) else len(horizontal)
        if length < 3 * u:
            continue
        x = tag.end + length - 1
        for sign in (1, -1):
            col = ink[y + sign :: sign, x]
            stop = np.where(col == 0)[0]
            if not len(stop) or stop[0] < 3 * u:
                continue
            bottom = y + sign * int(stop[0])
            edge = ink[bottom, x - 1 :: -1]
            gaps = np.where(edge == 0)[0]
            if len(gaps) and gaps[0] > 2 * u:
                xend = x - int(gaps[0])
                rows.append(
                    dict(
                        wire=tag.text,
                        src=ref(start),
                        dst="Unresolved",
                        path=[[start.end, y], [x, y], [x, bottom], [xend, bottom]],
                        boxes=[box(tag), box(start)],
                    )
                )
                break
    return sorted(rows, key=lambda r: r["path"][0][1])


def image_rows(page, vocabulary):
    """Transform each native raster separately, even on searchable pages."""
    import pymupdf as pdf

    items = sorted(page.get_image_info(xrefs=True), key=lambda a: a["bbox"][1])
    result = []
    section = 0
    for item in items:
        if (
            not item["xref"]
            or item["width"] < 320
            or item["height"] < 100
            or item["width"] * item["height"] > 24e6
        ):
            continue
        pix = pdf.Pixmap(page.parent, item["xref"])
        if not pix.colorspace:
            continue
        mono = pdf.Pixmap(pdf.csGRAY, pix)
        gray = np.frombuffer(mono.samples, np.uint8).reshape(
            mono.height, mono.width, mono.n
        )[:, :, 0]
        try:
            rows = detect(gray, vocabulary)
        except (OSError, subprocess.SubprocessError):
            continue
        if not rows:
            continue
        section += 1
        matrix = pdf.Matrix(*item["transform"]) * page.rotation_matrix

        def point(x, y):
            return list(pdf.Point(x / pix.width, y / pix.height) * matrix)

        for row in rows:
            row["path"] = [point(*pt) for pt in row["path"]]
            row["boxes"] = [
                list(
                    (
                        pdf.Rect(
                            a / pix.width, b / pix.height, c / pix.width, d / pix.height
                        )
                        * matrix
                    )
                )
                for a, b, c, d in row["boxes"]
            ]
            row["panel"] = section
            row["method"] = "Native image OCR + line evidence"
            result.append(row)
    # Cross-check confusable OCR characters only against another panel
    # on this sheet with the same pin. Preserve the original for review.
    refs = [
        (r["panel"], r[k].split(":"))
        for r in result
        for k in ("src", "dst")
        if ":" in r[k]
    ]
    for row in result:
        for key in ("src", "dst"):
            if ":" not in row[key]:
                continue
            raw, pin = row[key].split(":")

            def normalized(v):
                return v.translate(str.maketrans("BIUJ", "81JJ"))

            choices = {
                v
                for section, (v, q) in refs
                if section != row["panel"]
                and pin == q
                and normalized(v) == normalized(raw)
            }
            if len(choices) == 1:
                alternative = next(iter(choices))
                if (sum(c.isdigit() for c in alternative), alternative.count("J")) > (
                    sum(c.isdigit() for c in raw),
                    raw.count("J"),
                ):
                    row["method"] += " · check OCR " + raw
                    row[key] = alternative + ":" + pin
    return result
