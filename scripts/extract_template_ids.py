"""Extract Rithmic template_id table from Reference_Guide.pdf.

Run with: docker exec booksmart-booksmart-1 python /app/scripts/extract_template_ids.py
"""

import pypdf

reader = pypdf.PdfReader("/tmp/refguide.pdf")
text = "".join(p.extract_text() or "" for p in reader.pages)

# Look for lines that mention 'template' + number
lines = text.split("\n")
for i, line in enumerate(lines):
    low = line.lower()
    if "get  instrument" in low or "market  data  update  by" in low or "search" in low:
        # Print surrounding context — template IDs are often in adjacent lines
        start = max(0, i - 2)
        end = min(len(lines), i + 5)
        print("--- context ---")
        for j in range(start, end):
            print(f"{j}: {lines[j].rstrip()}")
 