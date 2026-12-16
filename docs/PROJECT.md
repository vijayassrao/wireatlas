# Project notes

## v0.1.0 • Local review prototype

### Design decisions

1. Generate two fictional training sheets with sample.py so the workflow is reproducible without private data.
2. Serve index.html from app.py on loopback. Keep input bytes in memory. Export only when requested.
3. Use tracing.py to read PDF strokes and words. When geometry or text is missing, use OpenCV and local Tesseract. Snap endpoints, follow simple chains and leave interior crossings separate.
4. Match nearby labels to the path. Treat every result as a candidate. Use the generated grid to locate evidence when printed zones are unavailable.
5. Keep the original sheet visible during corrections. Save the reviewed table as CSV before switching files.

### Reproduce the checks

1. Follow the [setup guide](../README.md). Run `python -m unittest -v`. All five tests passed for this version, covering training routes, crossings, branches, vertical traces and missing OCR.
2. Start the app and confirm 14 sample rows. Select W-203. Verify page 2, J203 and P223. Zoom, toggle the grid and edit the wire ID.
3. Search for the edited ID and export. Confirm one data row and the Edited method. Clear search, draw a trace, save it and confirm 15 rows. These browser checks passed in Chromium.
4. Run `python sample.py` and open training.pdf. The digital sample produced all 14 expected connections. To compare OCR, run the following in the project directory with Tesseract installed.

```python
import pymupdf
from sample import sample
from tracing import analyze

with pymupdf.open(stream=sample()) as doc:
    image = doc[0].get_pixmap(matrix=pymupdf.Matrix(2, 2)).tobytes("png")
    for row in analyze(image)[0]["rows"]:
        print(row["wire"], row["src"], row["dst"])
```

The flattened first page yielded four of seven routes in the initial test. OCR results vary by environment. These synthetic checks cannot establish accuracy on legacy drawings.

### Open work

- Test additional synthetic scans with skew, low contrast and alternative label conventions.
- Add explicit handling for junctions and off-page references before attempting multi-sheet tracing.
- Evaluate tiled rendering for exceptionally wide sheets.

### Retrieve an earlier version

Use the GitHub tag selector to view its files or download the source archive. In a local clone, run `git worktree add --detach ../wireatlas-v0.1.0 v0.1.0` to inspect the first version in a separate folder without changing current work. Substitute the desired tag and a fresh folder for other versions.
