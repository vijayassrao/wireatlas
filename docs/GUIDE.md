# WireAtlas user guide

Start with the fictional training drawing. You can learn the controls without uploading a document. Treat every detected connection as a suggestion and check it against the original drawing. WireAtlas is for document review only.

**In the app**, choose **Take a tour** for five guided steps. You can reopen the tour under **Help**. [See the mobile Help Center](help-mobile.png).

![The sample drawing and its searchable connection table](overview.png)

## Getting started

### How do I open WireAtlas?

1. On the GitHub repository page, choose **Code → Download ZIP** and extract the folder. Install Python 3.11 or 3.12. For scanned drawings, install Tesseract with English language data and add it to PATH.
2. Open a terminal in the extracted folder containing app.py. Run **python -m venv .venv**.
3. Activate the environment. On macOS or Linux use **source .venv/bin/activate**. In Windows PowerShell use **.venv\Scripts\Activate.ps1**.
4. Run **python -m pip install -r requirements.txt**, then **python app.py**. Keep the terminal open.
5. Visit **http://127.0.0.1:8765** in a browser on that computer. Stop the server with Ctrl+C after saving your work.

Opening index.html directly skips the server. If you already have a working preview link, open it and start with the sample.

### How do I trace my first wire?

1. Choose **Sample**. The training document opens with 14 candidates on two pages. Save any current review before switching.
2. Under **Connections**, search for **W-102** and select its row. On a phone, scroll below the drawing to find the table.
3. Check that page 1 shows a green path from **J102** to **P122**. Amber boxes identify the source labels.
4. Use **+** to zoom, drag to pan, **Locate** to return to the selected path and **Fit** to see the whole sheet.
5. Clear the search to restore all 14 rows. Choose **Save review** if you want to reopen this work later.

### Where are the controls on mobile?

On a phone the viewer appears above Connections. Swipe outside the drawing to scroll the page. Drag inside it to move the sheet. Use **+** and **−** to zoom. Rotate the phone for a wider view. On larger screens the table sits beside the viewer.

Select **Help** to reopen this guide. On a keyboard, press **?** outside a text field. Press **Escape** to close help and return to your work.

## Uploads and page selection

### Is my document private?

Check the processing label before uploading. **Local processing** sends your file to the server on your computer. **Cloud preview** sends the full file to a cloud computer for previews and analysis, even when you select just one page. Use only trusted, non-confidential test files in the cloud.

Follow your organization's rules. Keep review files private because they contain rendered page images and connection details. Help searches run in your browser.

### Which files and diagram types can I use?

Choose **Wiring** for electrical connections or **Venn circles** for overlapping circular outlines. Then choose **Upload PDF / image**. Use an unlocked PDF, PNG, JPEG or TIFF up to 50 MiB and 80 pages. A single page starts immediately. A multi-page document opens the page picker.

Venn mode gives each detected circle a number and highlights overlapping pairs. It cannot determine set membership. To try another mode, save your review, switch modes and upload the source again.

### How do I select only page 9 or a few sheets?

1. Select **Clear all**. Type **9** in the page search and check page 9.
2. For more pages, clear the search and check additional thumbnails. Search hides other cards without deselecting them. Check the selected count.
3. Select **Trace selected**. One selected page from a nine-page PDF keeps its original page number.

**Whole document** checks every page. **Find wiring diagrams** replaces the selection with likely wiring pages. It can miss diagrams and include unrelated pages. Inspect the thumbnails before tracing. Text search uses embedded PDF text, so use page numbers for scans.

### How do I change the chosen pages or groups later?

Save the current review first. Upload the original document again, change the selection or group names in the picker and run **Trace selected**. Opening a saved review restores the analyzed sheets only.

## Reading and correcting results

### What do the columns and colors mean?

**Trace ID** is the wire label. A question mark means no label was matched. **From** and **To** show the two endpoint references in drawing order. For example, J101:4 means connector J101, pin 4. Drawing order does not indicate current direction.

**Pg** is the original page number. **Panel** distinguishes detected image panels on that page. **Grid** shows the endpoint cells on the generated A1–F8 overlay. Turn on **Grid** to see it. To use the drawing's printed zones, choose **Edit** and enter them in **Printed zones**.

A green line shows the selected path. Amber boxes mark the labels used to identify it. **Unresolved** means an endpoint could not be identified. Verify both the geometry and the labels.

### How do I correct or delete a connection?

Select a row and choose **Edit**. Correct the trace ID, endpoints or printed zones. Choose **Save** to update the row or **Cancel** to discard the change. The original evidence boxes stay in place.

If the path itself is wrong, save a backup review, then delete the incorrect row and draw a replacement. **Delete** removes the row and its manual links from the current review immediately. The source file stays unchanged.

### How do I draw a missed wire?

1. Choose the correct sheet using the page menu. Zoom in until the endpoints are clear.
2. Select **+ Trace**. Tap the start, each bend in order and the final endpoint. Dragging pans the page.
3. Use **Undo** to remove the last point. **Cancel trace** discards the unfinished route.
4. Select **Finish**, enter the From and To references and any known trace ID or zones, then choose **Save**.
5. Choose **Save review** to keep the new route after closing the tab.

## Across multiple pages

### How do I follow a wire across sheets?

1. Choose **Wiring** and then **Try linked pages** to open the four-page example.
2. Choose **Find wiring diagrams**. Verify that pages 2 and 4 are checked.
3. Check **Selected pages form one wiring diagram**. Choose **Trace selected**.
4. Select **W-501** on page 2. Under the viewer, find **Cross-page review** and select the page 4 match.
5. Compare both paths. The example links J101 on page 2 to P401 on page 4 through X301.

For several drawings in one PDF, leave the single-diagram checkbox off. Give related sheets the same group name and leave unrelated sheets blank. Keep different revisions separate.

### What if there is no continuation or the labels differ?

Automatic suggestions use matching wire IDs or terminal references within the same group. A candidate route needs one segment per sheet and a single unbranched chain of matching identifiers. Repeated IDs can create misleading suggestions.

For a verified continuation, select a row and choose **Choose a trace on another page** under Cross-page review. Select the other segment and choose **Link traces**. To undo, choose the same segment and select **Remove manual link**. The manual link works in both directions. A manual link alone does not establish an automatic route.

## Saving and exporting

### Should I save a review or export CSV?

**Save review** downloads a JSON file containing the analyzed sheet images, completed connections, groups and manual links. Finish any draft first. Use **Open review** to restore a trusted WireAtlas JSON file. Save again after each editing session.

**Export CSV** downloads the rows matching your current search for use in a spreadsheet. Clear the search first to export all rows. CSV cannot restore the diagram or edits. Check your browser's Downloads folder for both files.

## Troubleshooting

### Why are there no matches or missing wires?

Clear the Connections search and check the page selector. If a sheet is missing, upload the original again and select it explicitly. If it has zero traces, inspect the drawing with **Fit** and **+**. A sheet with no matches can still contain wires.

For a scan, try a clearer, straightened original. For a very wide sheet, prefer the original vector PDF over a screenshot. Diagonal lines, dense labels, branches and unclear crossings can defeat detection. Use **+ Trace** to record missing routes manually.

### Why is OCR unavailable or reading an ID incorrectly?

OCR converts printed text in an image into searchable labels. For local use, check **tesseract --version** and **tesseract --list-langs** in the terminal. Install Tesseract and its English data if needed, then restart the server and reopen the original file.

Compare similar characters such as 0 and O, or 8 and B, at high zoom. Correct the row using **Edit**. Zooming changes the view only. It does not rerun detection.

### Why will my file or preview not open?

Check that the file is supported, unlocked and within the size and page limits. Try a smaller PDF if analysis times out. If **Sample** also fails locally, restart **python app.py** and refresh the browser after saving any work.

A private cloud preview requires the owning account and a running preview server. The public repository contains the code and guide. For a preview sign-in failure, use the local setup on a computer or read this guide on GitHub.

### Why are some rows missing from my export?

The Connections search filters the CSV. Clear the search, check the row count and export again. Save a JSON review separately if you need to return to the drawing.
