# WireAtlas

A diagram review tool that turns labeled wiring diagrams into a searchable connection table. Select a row to highlight the route and its reference labels on the original sheet. The included two-page drawing is entirely synthetic.

## Upload and review

Choose **Wiring** for wire routes or **Venn circles** for pairs of overlapping circular outlines. Tap **Upload PDF / image** and select a file. One mode applies to all pages per run. To check both modes, save the review and open the original again in the other mode. Use the page selector to find pages with matches. The table covers the whole document. Tap a row to locate the trace.

Venn mode assigns circle numbers per page. It can miss faint, elliptical or highly cluttered outlines and can mistake other circles for diagrams. Verify each pair visually. It does not extract region contents or solve set relationships.

**Cloud preview** sends the file to the cloud computer for processing. Use only trusted, non-confidential test documents there. For confidential material, follow organizational policy and use only approved local systems. The preview is temporary. Save reviews before closing or refreshing.

## Run locally

Use Python 3.11 or 3.12. Install Tesseract with English language data and make sure the executable is on PATH for scan recognition. On Debian or Ubuntu the packages are `tesseract-ocr` and `tesseract-ocr-eng`. Digital PDF extraction works without Tesseract.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

On Windows PowerShell activate with `.venv\Scripts\Activate.ps1`. Open **http://127.0.0.1:8765** in a browser on the same computer. Stop with Ctrl+C.

## Review workflow

1. Try the sample or select **Upload PDF / image** for a trusted PDF, PNG, JPEG or TIFF. Limits are 50 MiB and 80 pages. Split large documents to retain finer detail.
2. Search by wire, endpoint, page or grid. Select any row to switch sheets and highlight the route in green and source labels in amber. Zoom with the wheel and drag to pan. Fit resets the view. Locate centers the selected route.
3. Turn on **Grid** for six rows A–F and eight columns 1–8. Each row lists the two endpoint cells. Use **Edit** to enter printed zones, correct IDs or remove false matches. Editing text preserves the original evidence boxes. Redraw incorrect geometry.
4. For missing connections choose **+ Trace**, click the start, bends and end, then Finish and enter the IDs.
5. **Export CSV** saves the filtered table. Clear search first for all rows. Use **Save review** to download all rendered pages and completed traces, including manual edits, in a JSON file. **Open review** reads it in your browser. CSV alone cannot restore traces. Protect review files like the original document.

## How it works and where it fails

PyMuPDF reads positioned words and vector segments. For pages missing usable text or lines, OpenCV isolates horizontal and vertical strokes and Tesseract attempts local OCR. Nearby segment endpoints are merged, simple chains are followed through bends, and nearby alphanumeric references are matched to endpoints. A nearby label supplies the wire ID, with a preference for common wire prefixes. Tune ID and WIRE in tracing.py for different conventions. A question mark means no wire ID was matched.

From and To describe geometric order along the dominant axis, not electrical direction. The generated grid is independent of printed sheet zones. There is no automatic cross-sheet continuity, symbol interpretation or reliable handling of branches, buses, broken lines, mixed raster/vector pages or rotated text. Crossing interiors are not joined. The viewer zooms a capped raster preview. Very wide sheets and large documents can lose small text. OCR can miss or misread entire connections.

**For document indexing only.** Verify every result against approved source material. Do not rely on this prototype for maintenance or safety decisions.

## Privacy and testing

Run on an approved local machine. Never submit restricted documents to a hosted copy or commit them to Git. By default the server binds to loopback, works in memory and uses no remote services. Browser state, operating system buffers and downloaded CSVs may retain data. Use only trusted files. The server is single-user and does not sandbox document parsers.

Run `python -m unittest -v` for synthetic regression tests. Run `python sample.py` to generate training.pdf for import. The sample exercises 14 simple routes across two pages. Its results do not predict accuracy on other drawings.

## Versions and project records

Current version **v0.2.0**. See the [changelog](CHANGELOG.md) for version-specific updates and [project notes](docs/PROJECT.md) for design decisions, reproducible checks, known gaps and instructions for opening older versions. The [maintenance checklist](AGENTS.md) covers future updates.
