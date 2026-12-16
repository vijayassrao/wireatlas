"""Create a fictional two-sheet training document."""

import pymupdf as pdf


def sample():
    doc = pdf.open()
    ink = (0.11, 0.21, 0.32)
    for n, title in enumerate(["Lighting panel", "Auxiliary panel"]):
        p = doc.new_page(width=1000, height=640)

        def label(x, y, text, size=15, font="hebo"):
            p.insert_text((x, y), text, fontsize=size, fontname=font, color=ink)

        label(47, 60, title.upper(), 23)
        label(735, 58, f"TRAINING DRAWING    /    0{n+1}", 14)
        p.draw_line((46, 81), (954, 81), color=ink)
        for i in range(7):
            y = 133 + i * 69
            z = y + [0, 20, -12, 0, 19, 0, -10][i]
            k = 100 * (n + 1) + i + 1
            for x, h, ref in [(54, y, f"J{k}"), (836, z, f"P{k+20}")]:
                p.draw_rect(
                    (x, h - 21, x + 110, h + 21), color=ink, fill=(0.94, 0.96, 0.98)
                )
                label(x + 33, h + 6, ref, 17)
            mid = 530 + (i % 3) * 65
            pts = (
                [(164, y), (836, y)]
                if y == z
                else [(164, y), (mid, y), (mid, z), (836, z)]
            )
            p.draw_polyline(pts, color=ink, width=1.8)
            for pt in (pts[0], pts[-1]):
                p.draw_circle(pt, 4, color=ink, fill=(1, 1, 1))
            label(339, y - 10, f"W-{k}", 16, "cour")
        label(48, 610, "SYNTHETIC    /    FOR SOFTWARE TESTING ONLY", 12, "cour")
    return doc.tobytes()


if __name__ == "__main__":
    from pathlib import Path

    Path("training.pdf").write_bytes(sample())


def split_example():
    """Nonconsecutive wiring pages share an off-sheet ID."""
    with pdf.open() as doc:
        for i, title in enumerate(
            ["Cover", "Wiring diagram • source", "Notes", "Wiring diagram • return"]
        ):
            p = doc.new_page(width=700, height=400)
            p.insert_text((40, 50), title, fontsize=21)
            if i % 2 == 0:
                p.insert_text(
                    (40, 130),
                    "Training example. Choose pages 2 and 4 and group them together.",
                    fontsize=15,
                )
                continue
            for j, (a, b, w) in enumerate(
                [("J101", "X301", "W-501"), ("J102", "X302", "W-502")]
                if i == 1
                else [("X301", "P401", "W-501"), ("X302", "P402", "W-502")]
            ):
                y = 155 + j * 100
                p.insert_text((45, y + 5), a, fontsize=16)
                p.insert_text((600, y + 5), b, fontsize=16)
                p.insert_text((290, y - 9), w, fontsize=16)
                p.draw_line((102, y), (590, y), width=1.6)
        return doc.tobytes()
