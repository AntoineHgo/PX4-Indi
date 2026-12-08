# PAGECHECK P7.7 (rendered 60 dpi contact sheets, final build 63 PDF pages)
Page ids are PDF page numbers (front matter is roman-numbered, so printed number = PDF page - 8 from the first chapter page).
p1 | OK (title)
p2 | OK, content note: abstract is a "Placeholder" text (wording, not layout; left)
p3-p4 | OK (contents)
p5 | defect: contents overflowed so one "Bibliography" line sat alone on a nearly empty page | fixed (enlargethispage in toc before the Bibliography entry, main.tex); page removed, 64 -> 63 pages
p6 | OK (list of figures and tables, now contents end + Bibliography entry)
p7-p8 | OK (list of figures, list of tables)
p9-p62 | OK: no "??", no text in margins, no clipped figures or tables, headers match chapters, captions all have figures, no raw LaTeX
p13 (Fig 3.1) , p22 (Fig 4.1) , p41 (Fig 7.2) | OK at 60 dpi; diagram text is small but vector and legible when zoomed
p17 to p18 (Table 4.1) | defect: table on its own page with blank space (did not fit under the text) | switched float to [!htbp] in 04, 05, 09; table still does not fit, left (cosmetic)
p24-p25 (Table 5.1), p44-p45 (Table 9.1) | same float gap, same [!htbp] change; remaining gap is normal float behaviour, left
p53-p54 (Traceability tables) | cosmetic: narrow ragged justified cells, last row of table C.1 splits to next page with repeated header; left (reflow would change content layout, no clipping)
