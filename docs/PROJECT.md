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

## v0.2.0 • Upload preview and review files

1. The sample-only preview omitted file selection. The new preview uses the same analyzer as the default local server. Set WIREATLAS_PREVIEW to the exact HTTPS origin only inside an owner-authenticated ChatGPT preview on port 3000. This mode binds all interfaces and depends on the platform for authentication. Never expose the server on an unprotected network. Leave the variable unset for local use.
2. File selection uses a separate confirmation in cloud mode. The server checks the request origin, a page key, file signatures and limits. The preview processes bytes in memory. Processing time and proxy limits may require splitting large PDFs. Results appear after all pages finish.
3. Wiring keeps the original matching logic. Venn mode detects circles with OpenCV and tests center distances against the sum and difference of radii. It considers up to 64 circles per sheet. Overlapping pairs get two colored outlines. Assigned numbers are local to each sheet.
4. Save review serializes rendered pages and completed rows to a browser download. Only reopen trusted review files. They contain visible document content. In-progress drawing points and zoom positions are excluded. Review files do not contain the original PDF.

### Validation

Run python -m unittest -v. All eight tests passed, including a cover page, separate circles and overlapping circles in both PDF and PNG. For the browser check, select Wiring and upload the generated training PDF. Verify seven traces on each page. Tap W-203 and save. Select Venn circles and upload an image of two overlapping circles. Check for one highlighted pair. Open the saved review and verify 14 restored rows and a highlighted route.

This sequence passed in Chromium at widths of 375 and 1366 pixels using touch emulation and requests routed to the preview listener with the configured origin. Physical phones and the external sign-in flow were not tested. A request without the required headers returned 403.
