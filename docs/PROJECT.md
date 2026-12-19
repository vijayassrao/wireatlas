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

## v0.3.0 • Embedded diagram extraction

1. Reproduced missing diagrams on a mixed text and image page. Extract PDF image objects at source resolution before choosing the existing vector or page OCR fallback.
2. Estimate character height, group glyphs, run batched OCR and use label colors, aligned terminals, nearby connector headings and supported horizontal and vertical stroke runs. Check dashed runs for continuity. Consult unambiguous text variants from the document for likely OCR confusions. Verify suggestions manually.
3. Transform paths and boxes back to page coordinates. Show panel index and generated grid in CSV and UI. Open the first matched page. Large vector-only sheets can use SVG for zoom under the payload cap.
4. Nine unit tests passed including A3 and 9000-point wide sheets. The public example returned 18 complete candidates and one unresolved lead across two panels. Chromium testing at 375 and 1366 pixels included row selection and CSV export. Desktop checks also covered a fresh upload and deep zoom.
5. The panel detector assumes horizontal color-tagged labels and aligned pins. Limits include 24 megapixels per embedded image, 700 grouped labels per OCR panel and 300 wire anchors. Larger or denser images can fall back to page OCR. Diagonal runs, unlabeled conductors, rotated raster text, branches and multiple drawing conventions still need review.

## v0.3.0 • Page selection and continuity

1. Inventory generates previews from the whole file, indexes embedded PDF text and estimates likely sheets from captions, label patterns and line density. Both inventory and trace requests transmit the whole file in cloud mode. The analyzer limits OCR, vocabulary lookup and route extraction to checked page numbers. Single images and single-page files proceed immediately.
2. Choose Find wiring diagrams or Whole document. The search filter only changes displayed cards. Clear all before selecting individual results. The original sheet numbers are retained independently of the internal page index.
3. Group checked pages together or enter a shared group name on related sheets. Leave different revisions separate. Cross-page suggestions compare wire and terminal IDs within each group. Review weak matches manually. A candidate end-to-end route requires a nonbranching chain with exact normalized wire and terminal matches and a single segment per participating page. Unlabeled off-sheet arrows and branches are not inferred.
4. Tap a matching trace to jump to its page. Manual links use stable row IDs and are stored in both directions. Export CSV for the review table and Save review for a reopenable copy. Keep files private.
5. Twelve unit tests passed. Chromium at 375 and 1366 pixels verified search, selection, linking 2 to 4, candidate route display, navigation, manual links, CSV output and JSON restore. Selecting page 9 alone on the public example produced 19 rows. Suggestions included false positives. External authentication and physical devices remain untested.

### Release validation

The local release passed 12 unit tests. Chromium checks at 390 and 1380 pixels covered the synthetic demo, selecting nonconsecutive pages, navigating the shared terminal, CSV export and restoring a saved review. Only synthetic examples are bundled. The temporary preview's external sample loader was removed from the release. No physical phone or restricted drawings were used.

## v0.4.0 • Guided navigation and Help Center

1. Keep the in-app answers and GitHub guide together in docs/GUIDE.md. The server embeds its text in the page. The browser renders category headings, article titles, paragraphs, numbered steps and bold labels. Search runs locally in the browser.
2. Test a new session with the synthetic sample. Start the tour, search W-102, select it and finish. Verify the selected row and search survive. Dismiss the introductory banner and use Help to restart. Only the banner preference is stored in local storage.
3. Search for missing wires and try a nonexistent term. Use Show all articles to recover. Open editing help from an unsaved edit, close it with Escape and verify the edited text remains. Repeat in the page picker with two checked pages.
4. All 15 unit tests passed. Chromium at 390 and 1380 pixels passed the walkthrough, help search, no-results recovery, contextual help, keyboard access, linked sheets, CSV export and review restore checks. Physical devices and external sign-in were not tested.
5. When changing a control, update the guide and tour together. Run python -m unittest -v to verify the embedded guide, unique shortcut targets and tour controls. Use only synthetic examples for documentation images.

## v0.4.1 • Drafting-desk interface (unreleased)

1. Add CSS in index.html for a distinct drawing workspace and connection ledger. The decorative backdrop sits outside the original PDF. The existing Grid control alone displays generated review coordinates.
2. Adapt the toolbar and panel ordering on narrow screens and make button focus visible. Honor reduced motion and keep fonts, assets, and scripts local. Do not change page controls, tracing, review storage, upload rules, CSP, or document analysis.
3. Static checks confirmed that removing the added style block reproduces the prior index.html byte for byte, including its JavaScript and 77 element IDs. The unchanged JavaScript parsed successfully. Nine sampled interface foreground/background or focus/surface pairs ranged from 5.87:1 to 12.60:1; this is not a full accessibility audit.
4. All 15 tests passed with `python -m unittest -v` against the interface commit `e9945d1`, in an isolated environment with the declared dependencies. Browser layout and interaction checks remain pending. For browser verification, start `python app.py`. At 1440 × 900 and 390 × 844, open the synthetic sample, search for W-203, select it, then toggle Grid, zoom and Fit. Open Help by keyboard, close it with Escape, and ensure selections and focus remain usable. Confirm that horizontal overflow is confined to the table and that CSV export and saved-review reopening work as before. Use only synthetic inputs.
5. The visual refresh adds no dependencies and requires no review-file migration. Physical devices and external sign-in were not tested in the initial review.
