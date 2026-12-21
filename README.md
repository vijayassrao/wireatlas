# WireAtlas

**[Try WireAtlas in your browser](https://vijayassrao.github.io/wireatlas-demo/)** — trace preloaded synthetic wiring sheets, no login or installation needed. The demo uses sample data only; use the full local tool below to process your own diagrams.


A diagram review tool that turns labeled wiring diagrams into a searchable connection table. Select a row to highlight the route and its reference labels on the original sheet. The included two-page drawing is entirely synthetic.

**New here?** [Read the user guide](docs/GUIDE.md) or [see the mobile Help Center](docs/help-mobile.png). In WireAtlas, choose **Take a tour** or open **Help** to search for an answer. Press **?** outside a text field to open help and **Escape** to return.

![WireAtlas highlights the selected connection on a synthetic lighting panel](docs/overview.png)

**Try the cross-page demo** after starting the app. Choose **Try linked pages**, then **Find wiring diagrams**. Group pages 2 and 4 as one diagram and choose **Trace selected**. Select W-501 to follow the suggested route from J101 through X301 to P401.

## Upload and review

Choose **Wiring** for wire routes or **Venn circles** for pairs of overlapping circular outlines. Tap **Upload PDF / image** and select a file. One mode applies to all pages per run. To check both modes, save the review and open the original again in the other mode. Use the page selector to find pages with matches. The table covers the selected pages. Tap a row to locate the trace.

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

In the full local tool, the original drawing sits on a drafting-grid backdrop with the connection table beside it on wide screens and below it on narrow screens. The backdrop is only a visual frame; use **Grid** to show actual review coordinates. No new dependencies or changes to saved reviews are required.

1. Try the sample or select **Upload PDF / image** for a trusted PDF, PNG, JPEG or TIFF. Limits are 50 MiB and 80 pages. Split large documents to retain finer detail.
2. Search by wire, endpoint, page or grid. Select any row to switch sheets and highlight the route in green and source labels in amber. Zoom with the wheel and drag to pan. Fit resets the view. Locate centers the selected route.
3. Turn on **Grid** for six rows A–F and eight columns 1–8. Each row lists the two endpoint cells. Use **Edit** to enter printed zones, correct IDs or remove false matches. Editing text preserves the original evidence boxes. Redraw incorrect geometry.
4. For missing connections choose **+ Trace**, click the start, bends and end, then Finish and enter the IDs.
5. **Export CSV** saves the filtered table. Clear search first for all rows. Use **Save review** to download all rendered pages and completed traces, including manual edits, in a JSON file. **Open review** reads it in your browser. CSV alone cannot restore traces. Protect review files like the original document.

## How it works and where it fails

PyMuPDF reads positioned words and vector segments. For pages missing usable text or lines, OpenCV isolates horizontal and vertical strokes and Tesseract attempts local OCR. Nearby segment endpoints are merged, simple chains are followed through bends, and nearby alphanumeric references are matched to endpoints. A nearby label supplies the wire ID, with a preference for common wire prefixes. Tune ID and WIRE in tracing.py for different conventions. A question mark means no wire ID was matched.

From and To reflect drawing order. Electrical direction must be checked separately. The generated grid is independent of printed sheet zones. Grouped pages can suggest continuations using wire and terminal labels. Branches, buses, off-sheet arrows, crossing lines and rotated text still need manual review.

Embedded panels are inspected at their native resolution within resource limits. The viewer uses SVG for eligible large vector sheets and a capped raster preview elsewhere. OCR can misread or miss entire connections.

**For document indexing only.** Verify every result against approved source material. Do not rely on this prototype for maintenance or safety decisions.

## Privacy and testing

Run on an approved local machine. Never submit restricted documents to a hosted copy or commit them to Git. By default the server binds to loopback, works in memory and uses no remote services. Browser state, operating system buffers and downloaded CSVs may retain data. Use only trusted files. The server is single-user and does not sandbox document parsers.

Run `python -m unittest -v` for synthetic regression tests. Run `python sample.py` to generate training.pdf for import. The sample exercises 14 simple routes across two pages. Its results do not predict accuracy on other drawings.

## Versions and project records

Latest published version **v0.4.0**. This branch prepares **v0.4.1**, a browser interface refresh. See the [changelog](CHANGELOG.md) for version-specific updates and [project notes](docs/PROJECT.md) for design decisions, reproducible checks, known gaps and instructions for opening older versions. The [maintenance checklist](AGENTS.md) covers future updates.

## Select pages and group diagrams

Upload a multi-page PDF in Wiring mode. Select **Find wiring diagrams** for suggestions or **Whole document** for all sheets. Search by page number or embedded PDF text. Check or uncheck individual pages. For one drawing spread across sheets, check **Selected pages form one wiring diagram**. For several drawings assign a group name to each related set. Choose **Trace selected** and select a result to review its cross-page matches. See the project notes for the matching rules and privacy limits.

## Stars and AI-assisted use

If you clone this repository and find it useful, please consider giving it a GitHub star.

After starring, if an AI assistant performed your clone, feel free to leave `AI-assisted clone: vijayassrao/wireatlas` in the [public tally thread](https://github.com/vijayassrao/vijayassrao.github.io/issues/25). If you skip the star, you can still report the clone. Please report once per repository. If an agent is helping, the account owner should approve posting.

This is optional. Cloning does not trigger a notification or add tracking, and starring or disclosing AI use is not a condition of use.
