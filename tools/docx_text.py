"""Plain text of a Word file: paragraphs, and table rows with tab-separated cells.

Use it to read the notes and code tables of the deliverable (D3.5 Annex B) when the matrix changes, e.g. to
see new codes (V16, C6 ...) or new footnotes that need a name or a principle in guide.toml.

usage: python tools/docx_text.py D3.5.docx out.txt
Close the file in Word first, or copy it: Word locks an open document. Standard library only.
"""
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def ptext(p):
    return "".join(t.text or "" for t in p.iter(W + "t"))


def main(src, dst):
    body = ET.fromstring(zipfile.ZipFile(src).read("word/document.xml")).find(W + "body")
    out = []
    for el in body:
        if el.tag == W + "p":
            out.append(ptext(el))
        elif el.tag == W + "tbl":
            out.append("[TABLE]")
            for tr in el.iter(W + "tr"):
                out.append("\t".join(" / ".join(ptext(p) for p in tc.iter(W + "p")) for tc in tr.findall(W + "tc")))
            out.append("[/TABLE]")
    open(dst, "w", encoding="utf-8").write("\n".join(out))
    print(f"{len(out)} lines -> {dst}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
