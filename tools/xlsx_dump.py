"""Dump an Excel workbook to JSON and print the cells that match a pattern (values and formulas).

Used to find V50 behind the airtightness in the matrix (q50 = V50 / A since 15 December 2026, see MAINTAINING.md). In the Belgian workbooks
(MiddleClassTownhouse.xlsx, MultiFamilyTownhouse.xlsx) the sheet "Airtightness 2.0 " (note the trailing space)
gives V50 per envelope scenario. The extra n50 values in guide.toml are V50 / V, with V the heated volume of the simulation model
(the sum of the zone volumes, sim.V_tot in IDEAS), not the volume in the workbook:
  MCT_BS1_RB 4.16 h⁻¹ and MCT_BS3_RB 2.01 h⁻¹ (V = 837.5 m³); MFT_BS2_RB 1.41 h⁻¹ (V = 1350.75 m³).

usage: python tools/xlsx_dump.py WORKBOOK.xlsx "V50|n50|q50"
Writes WORKBOOK.xlsx.json next to the workbook ({sheet: {cell: [value, formula]}}); copy the workbook first if it
is open in Excel. Standard library only.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS = {"m": M}
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def dump(path, pattern):
    z = zipfile.ZipFile(path)
    strings = []
    if "xl/sharedStrings.xml" in z.namelist():
        strings = ["".join(t.text or "" for t in si.iter(f"{{{M}}}t"))
                   for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS)]
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    targets = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    out = {}
    for sheet in wb.find("m:sheets", NS):
        t = targets[sheet.get(REL)].lstrip("/")
        t = t if t.startswith("xl/") else "xl/" + t
        cells = {}
        for c in ET.fromstring(z.read(t)).iter(f"{{{M}}}c"):
            v, f = c.find("m:v", NS), c.find("m:f", NS)
            if v is None:
                continue
            cells[c.get("r")] = [strings[int(v.text)] if c.get("t") == "s" else v.text,
                                 f.text if f is not None else None]
        out[sheet.get("name")] = cells
        print(f"== {sheet.get('name')!r} ({len(cells)} cells)")
        for ref, (v, f) in cells.items():
            if re.search(pattern, str(v) + str(f or ""), re.I):
                print(f"  {ref}: {str(v)[:90]!r}" + (f"  ={f[:90]}" if f else ""))
    with open(path + ".json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    dump(*sys.argv[1:])
