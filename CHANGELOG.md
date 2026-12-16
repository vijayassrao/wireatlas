# WireAtlas changelog

## v0.3.0

- Search PDF text, preview sheets and choose which pages to trace. Original page numbers stay visible.
- Inspect embedded wiring panels using OCR, including some dashed routes, and zoom into large vector sheets.
- Group sheets to review possible continuations. Follow matching IDs across pages, link segments manually and export candidate routes to CSV.
- Try the built-in four-page example to see a wire continue from page 2 to page 4.

Save open reviews before upgrading. Install the requirements and restart the local server. No new dependencies are required. Existing reviews open without groups. Reanalyze the source to select groups. Check all suggested connections against the original drawing.

## v0.2.0

- Upload non-confidential PDFs and images in the authenticated preview. The local server still runs on loopback by default.
- Choose Wiring or experimental Venn circles before upload. The page picker lists trace counts, including zero-result pages. Venn detection highlights overlapping circular outlines and assigns temporary IDs. It does not interpret set membership.
- Save and reopen all rendered pages and completed traces in a private JSON review file. CSV remains available for filtered rows.

Upgrade by downloading v0.2.0, installing requirements and restarting the server. Export older unsaved work before refreshing. No database migration is needed.

## v0.1.0

First review prototype. No upgrade steps are needed.

- Import PDF and image sheets locally. Use PDF geometry where available and attempt OCR on scans.
- Inspect candidate connections in a searchable table with page numbers and generated grid locations.
- Select a row to see its route and reference labels. Pan, zoom, correct IDs, enter printed zones or draw a missed route.
- Export the filtered table to CSV. Edits last only for the current tab.

Check each route manually. Scan recognition is incomplete and multi-sheet continuity is unsupported. See [test results and limitations](docs/PROJECT.md).
