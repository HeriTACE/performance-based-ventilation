"""Turn the D3.5 selection matrix into a design guide: a decision tree a designer can walk.

Path through the graph: archetype -> heritage value -> envelope with its airtightness (n50) -> system family
with its ranked concept and control combinations. Every node says why: the numbers are computed from the
matrix, the hand-written principles come from guide.toml.

usage:
  python build_guide.py                               # guide.html, guide.md, scored_matrix.csv in out/
  python build_guide.py --docx D3.5.docx --write-tsv  # read Table 4.5 from Word and store it as selection_matrix.tsv
  python build_guide.py --archetype BE-A1 --hv 3.2 [--junction-f 0.61] [--exclude "Central ventilation with heat recovery"]
                                                      # also print the advice for one specific case
Python 3.11+, standard library only.
"""
import argparse
import csv
import html
import json
import re
import sys
import tomllib
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
NUM = re.compile(r"-?\d+(?:[.,]\d+)?")
STATUS = {"ok": "meets all criteria", "comfort": "fails comfort only (existing radiators)", "no": "rejected"}


# ------------------------------------------------------------------ reading
def read_tsv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.reader(f, delimiter="\t") if any(c.strip() for c in r)]


def read_docx(path):
    """Rows of the first Word table whose header has 'Archetype' and 'Vent'. Paragraphs in a cell -> '; '."""
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    root = ET.fromstring(zipfile.ZipFile(path).read("word/document.xml"))

    def cell(tc):  # paragraphs and line breaks inside a cell -> "; "
        parts = []
        for p in tc.iter(w + "p"):
            parts.append("".join((e.text or "") if e.tag == w + "t" else "; " if e.tag in (w + "br", w + "cr") else ""
                                 for e in p.iter()))
        return "; ".join(s.strip("; ") for s in parts if s.strip("; "))

    for tbl in root.iter(w + "tbl"):
        rows = [[cell(tc) for tc in tr.findall(w + "tc")] for tr in tbl.iter(w + "tr")]
        if rows and "Archetype" in " ".join(rows[0]) and "Vent" in " ".join(rows[0]):
            return [r for r in rows if any(c.strip() for c in r)]
    sys.exit(f"{path}: no selection matrix table found")


# Header patterns (regex, case-sensitive), so small changes in the column titles do not matter.
COLS = {"num": r"^#", "arch": r"Archetype", "hv": r"\bHV\b", "n50": r"n50", "vent": r"Vent", "ctrl": r"Control",
        "co2": r"CO[₂2]", "comfort": r"[Cc]omfort", "rh10": r"RH10", "rh90": r"RH90", "pe": r"Primary",
        "f": r"Critical"}


NOTE_MARKS = "ᵃᵇᶜᵈᵉ"


def num(s):
    m = NUM.search(s or "")
    return float(m.group().replace(",", ".")) if m else None


def parse(rows):
    head = rows[0]
    idx = {}
    for k, pat in COLS.items():
        hits = [i for i, h in enumerate(head) if re.search(pat, h.strip())]
        if not hits:
            sys.exit(f"matrix header: no column matches '{pat}' ({k}); header is {head}")
        idx[k] = hits[0]
    out = []
    for r in rows[1:]:
        g = lambda k: r[idx[k]].strip() if idx[k] < len(r) else ""
        if not g("vent"):
            continue
        arch = re.match(r"([A-Z]{2}-A\d+)\s*(?:\((\w+)\))?", g("arch"))
        vent = re.match(r"(V\d+)(\.\d+)?\s*(?:\((\w)\))?", g("vent"))
        f = g("f")
        f_vals = NUM.findall(f)
        out.append(dict(
            num=g("num"), archetype=arch[1], envelope=arch[2] or "as built",
            hv=["HV" + h for h in re.split(r"[;/,\s]+", g("hv").replace("HV", "")) if h],
            n50=num(g("n50")), concept=vent[1] + (vent[2] or ""), base=vent[1], window=vent[3],
            control=g("ctrl"), co2=num(g("co2")), comfort=num(g("comfort")), comfort_mark="*" in g("comfort"),
            rh10=num(g("rh10")), rh90=num(g("rh90")), pe=num(g("pe")), pe_lower=">" in g("pe"),
            pe_vent="‡" in g("pe"), approx="≈" in g("co2") + g("comfort"),
            f1=float(f_vals[0].replace(",", ".")) if f_vals else None,
            f1_str=f_vals[0].replace(",", ".") if f_vals else None,  # as written, e.g. 0.60
            f_marks="".join(ch for ch in f if ch in NOTE_MARKS),  # footnote marks, see [f_notes] in guide.toml
            f3=float(f_vals[1].replace(",", ".")) if len(f_vals) > 1 else None,
            f3_le="≤" in f or "<=" in f, dagger="†" in f,
            f1_gt=f.strip().startswith(">")))  # "> 1.00": more than any junction can reach
    return out


# ------------------------------------------------------------------ scoring
def score(rows, cfg, junction_override=None):
    warnings = []
    for r in rows:
        case = f"{r['archetype']} {r['envelope']}"
        base = cfg["criteria"]["baseline"].get(case)
        r["fails"] = []
        if r["co2"] < cfg["criteria"]["co2_min"]:
            r["fails"].append(("IAQ", f"CO₂ Cat. II {r['co2']:.1f} % < {cfg['criteria']['co2_min']:g} %"))
        if base is None:
            warnings.append(f"row {r['num']}: no baseline for '{case}' in guide.toml; comfort and RH90 not checked")
        else:
            if "comfort_min" in base and r["comfort"] is not None and r["comfort"] < base["comfort_min"]:
                r["fails"].append(("comfort", f"comfort {r['comfort']:.1f} % < baseline {base['comfort_min']:g} %"))
            if "rh90_max" in base and r["rh90"] is not None and r["rh90"] > base["rh90_max"]:
                r["fails"].append(("RH90", f"RH90 {r['rh90']:.1f} % > baseline {base['rh90_max']:g} %"))
            if "comfort_min" in base and r["comfort_mark"] != any(k == "comfort" for k, _ in r["fails"]):
                warnings.append(f"row {r['num']}: comfort marker (*) in the matrix disagrees with the "
                                f"baseline {base['comfort_min']:g} % in guide.toml")
        kinds = {k for k, _ in r["fails"]}
        r["status"] = "ok" if not kinds else "comfort" if kinds == {"comfort"} else "no"
        # As built: the matrix marks with † a combination in which some zone is not mould-safe. With a designer's
        # own junction f, compare with the critical f of the worst zone (class 1) instead.
        r["junction_f"] = junction_override
        # None: not yet known (the matrix has no critical f for this row yet)
        if r["f1"] is None:
            r["mould_safe"] = None
        elif r["f1_gt"]:  # needs more than f = 1.00: no junction is mould-safe there
            r["mould_safe"] = False
        else:
            r["mould_safe"] = (not r["dagger"]) if junction_override is None else junction_override >= r["f1"]
    return warnings


def family_of(base, cfg):
    return next((fam["name"] for fam in cfg["families"] if base in fam["codes"]), "Other")


def label(r, cfg):
    """Code of an option, e.g. V12.1 (T) + C2; shown second, after name()."""
    v = r["concept"] + (f" ({r['window']})" if r["window"] else "")
    return f"{v} + {r['control']}"


def nm(cfg, kind, code):
    """Readable name of a code from [names.<kind>] in guide.toml; the code itself when there is none."""
    return cfg.get("names", {}).get(kind, {}).get(code, code)


def name(r, cfg):
    """Readable name of an option: concept, control and, when it matters, the windows."""
    return (f"{nm(cfg, 'concepts', r['base'])}, {nm(cfg, 'controls', r['control'])}"
            + (f", {nm(cfg, 'windows', r['window'])}" if r["window"] else ""))


def country(arch):
    return arch.split("-")[0]


def hv_name(cfg, arch, hv):
    """The heritage scenario behind a code is defined per country (D3.5 Table 4.2)."""
    return cfg.get("heritage_by_country", {}).get(country(arch), {}).get(hv) or cfg["heritage"].get(hv, hv)


def hv_tokens(arch, hvs):
    """Filter tokens: HV2 in Belgium is another scenario than HV2 in Estonia."""
    return " ".join(f"{country(arch)}-{h}" for h in hvs)


def named(r, cfg):
    return f"{name(r, cfg)} ({label(r, cfg)})"


def by_principle(table):
    """Options grouped by airflow principle (base concept, e.g. V1 conventional, V8 cascade); the table is
    ranked, so the group with the best option comes first and each group stays ranked."""
    groups = {}
    for r in table:
        groups.setdefault(r["base"], []).append(r)
    return list(groups.items())


def short_name(r, group, cfg):
    """Name of an option under its principle heading: control, and variant and windows where they differ."""
    out = nm(cfg, "controls", r["control"])
    if "." in r["concept"] and len({g["concept"] for g in group}) > 1:
        out += f", variant {r['concept'].split('.', 1)[1]}"
    return out + (f", {nm(cfg, 'windows', r['window'])}" if r["window"] else "")


def rank(rows):
    order = {"ok": 0, "comfort": 1, "no": 2}
    return sorted(rows, key=lambda r: (order[r["status"]], r["pe"]))


# ------------------------------------------------------------------ graph
class Node:
    def __init__(self, level, title, ctx, rows):
        self.level, self.title, self.ctx, self.rows = level, title, ctx, rows
        self.why, self.principles, self.children, self.table = [], [], [], None
        self.kind, self.short, self.sub = "", "", ""  # box text, set by build()


def principle_level(p):
    keys = [k for k in ("archetype", "hv", "envelope", "family", "concept", "control") if k in p]
    lv = {"archetype": 1, "hv": 2, "envelope": 3, "family": 4, "concept": 4, "control": 4}
    return max((lv[k] for k in keys), default=0)


def attach_principles(node, cfg):
    for p in cfg.get("principle", []):
        if principle_level(p) != node.level:
            continue
        c = node.ctx
        if "archetype" in p and p["archetype"] != c.get("archetype"):
            continue
        if "hv" in p and p["hv"] not in c.get("hv", []):
            continue
        if "envelope" in p and p["envelope"] != c.get("envelope"):
            continue
        if "family" in p and p["family"] != c.get("family"):
            continue
        if "concept" in p and not any(p["concept"] in (r["base"], r["concept"]) for r in node.rows):
            continue
        if "control" in p and not any(r["control"] == p["control"] for r in node.rows):
            continue
        tag = " · ".join(([p["concept"]] if "concept" in p else [])
                         + ([f"{nm(cfg, 'controls', p['control'])} ({p['control']})"] if "control" in p else []))
        node.principles.append(((tag + ": " if tag else "") + p["text"], p.get("source", "")))


def fmt_pe(r):
    """> lower bound (existing radiators too small); ‡ primary energy of the ventilation energy relative to the
    original state (Estonian case)."""
    return (">" if r["pe_lower"] else "") + f"{r['pe']:.1f}" + (" ‡" if r.get("pe_vent") else "")


def f_num(r):
    """Critical f as a plain number for the page script; empty when not yet available."""
    return "" if r["f1"] is None else f"{r['f1']:.3f}"


def fmt_f(r):
    if r["f1"] is None:
        return "–"
    return f"> {r['f1_str']}" if r.get("f1_gt") else r["f1_str"]


def notes(r, cfg, key):
    """The [f_notes] entries of a row's footnote marks, as '<mark> <key>' strings."""
    return [f"{m} {cfg.get('f_notes', {}).get(m, {}).get(key, '')}".strip() for m in r.get("f_marks", "")]


def explain_case(node, cfg):
    """Envelope level: limits used, best picks, and the effect of the control strategy."""
    rows, c = node.rows, node.ctx
    case = f"{c['archetype']} {c['envelope']}"
    base = cfg["criteria"]["baseline"].get(case, {})
    node.why.append(f"{airtightness(c['archetype'], rows[0]['n50'], cfg)[0]}. {cfg['envelopes'].get(c['envelope'], '')}.")
    limits = [f"CO₂ Cat. II ≥ {cfg['criteria']['co2_min']:g} %"]
    limits += [f"comfort ≥ {base['comfort_min']} %"] if "comfort_min" in base else []
    limits += [f"RH90 ≤ {base['rh90_max']} %"] if "rh90_max" in base else []
    node.why.append("Limits: " + ", ".join(limits) + " (baseline of this case)."
                    + (f" {base['note']}" if base.get("note") else ""))
    for m in sorted({m for r in rows for m in r.get("f_marks", "")}):  # how the critical f was derived here
        node.why.append(f"{m} {cfg.get('f_notes', {}).get(m, {}).get('text', '')}")
    ok = [r for r in rows if r["status"] == "ok"]
    if not ok:
        node.why.append("No combination meets all criteria in this case.")
        return
    low = min(ok, key=lambda r: r["pe"])
    node.why.append(f"Lowest energy: {named(low, cfg)}, {fmt_pe(low)} kWh/m²·year, {family_of(low['base'], cfg)}.")
    known = [r for r in ok if r["f1"] is not None]
    reach = [r for r in known if not r.get("f1_gt")]  # a junction can make these mould-safe
    if known and not reach:
        node.why.append("Mould: in every acceptable combination the worst zone needs f > 1.00, which no junction "
                        "reaches; see the principle below.")
    if reach:
        robust = min(reach, key=lambda r: r["f1"])
        node.why.append(f"Most mould-robust: {named(robust, cfg)} (needs junction f ≥ {robust['f1_str']}, "
                        f"{fmt_pe(robust)} kWh/m²·year).")
    if len(known) < len(ok):
        node.why.append("Mould: the critical f-value is not yet available for "
                        + ("these combinations" if not known else f"{len(ok) - len(known)} of them")
                        + ", so mould safety is not yet assessed.")
    if reach:
        safe = [r for r in known if r["mould_safe"]]
        marks = sorted({x for r in known for x in notes(r, cfg, "label")})
        node.why.append(f"With the existing junctions: {len(safe)} of {len(known)} acceptable combinations are mould-safe "
                        "in every zone" + (f" ({'; '.join(marks)})" if marks else "")
                        + ("." if safe else "; improve the junctions or add post-ventilation."))
    # control effect: per concept with at least two acceptable controls, which control is cheapest
    wins, n = Counter(), 0
    for key in sorted({(r["concept"], r["window"]) for r in ok}, key=str):
        grp = [r for r in ok if (r["concept"], r["window"]) == key]
        if len(grp) > 1:
            n += 1
            wins[min(grp, key=lambda r: r["pe"])["control"]] += 1
    if n:
        node.why.append("Control strategy: " + ", ".join(f"{nm(cfg, 'controls', k)} ({k}) is cheapest in {v} of {n} concepts"
                                                         for k, v in wins.most_common()) + ".")


def explain_family(node, cfg, fam):
    rows = node.rows
    ok = [r for r in rows if r["status"] == "ok"]
    node.why.append(f"Needs {fam['needs']}." if fam else "")
    node.why.append(f"{len(ok)} of {len(rows)} combinations meet all criteria.")
    if ok:
        pes = [r["pe"] for r in ok]
        rng = f"{min(pes):.1f}" if min(pes) == max(pes) else f"{min(pes):.1f}–{max(pes):.1f}"
        node.why.append(f"Primary energy of those: {rng} kWh/m²·year"
                        + (" (‡: only the ventilation energy relative to the original state)." if rows[0].get("pe_vent") else "."))
    reasons = Counter(k for r in rows for k, _ in r["fails"])
    if reasons:
        node.why.append("Failures: " + ", ".join(f"{k} in {v}" for k, v in reasons.most_common()) + ".")
    for base, grp in by_principle(rank(rows)):  # airflow principles, best first
        ok_g = [r for r in grp if r["status"] == "ok"]
        pes = [r["pe"] for r in ok_g]
        rng = ("" if not pes else f", {min(pes):.1f} kWh/m²·year" if min(pes) == max(pes)
               else f", {min(pes):.1f}–{max(pes):.1f} kWh/m²·year")
        short, desc = nm(cfg, "concepts", base), cfg["concepts"].get(base, base)
        node.why.append(f"Airflow principle {desc if desc.lower() != short.lower() else short} ({base}): "
                        f"{len(ok_g)} of {len(grp)} meet all criteria{rng}.")
    node.why = [w for w in node.why if w]


def airtightness(arch, value, cfg):
    """Text, band index and band of an envelope's airtightness: n50 in h⁻¹, or the measure the archetype's
    results use instead ([airtightness_measure] in guide.toml, e.g. qE50), which gets no band."""
    m = cfg.get("airtightness_measure", {}).get(arch)
    if m:
        return f"{m['name']} = {value:g} {m['unit']}", None, {}
    bi, band = band_of(value, cfg)
    return f"n50 = {value:.2f} h⁻¹", bi, band


def band_of(n50, cfg):
    """Airtightness band of a case ([[airtightness]] in guide.toml)."""
    return next(((i, b) for i, b in enumerate(cfg.get("airtightness", []))
                 if b.get("min", float("-inf")) <= n50 < b.get("max", float("inf"))), (None, {}))


def build(rows, cfg):
    """Graph: archetype -> heritage value -> envelope (one simulated case, with its n50) -> system families.
    Several heritage values can lead to the same envelope: those are separate boxes with lines into one case."""
    root = Node(0, cfg.get("title", "Design guide"), {}, rows)
    attach_principles(root, cfg)
    for arch in sorted({r["archetype"] for r in rows}):
        ra = [r for r in rows if r["archetype"] == arch]
        na = Node(1, f"{cfg['archetypes'].get(arch, arch)} ({arch})", {"archetype": arch}, ra)
        na.why.append(f"{len(ra)} combinations simulated, {sum(r['status'] == 'ok' for r in ra)} meet all criteria.")
        na.kind, na.short, na.sub = "Archetype", cfg["archetypes"].get(arch, arch), arch
        attach_principles(na, cfg)
        root.children.append(na)
        na.cases = []
        for env in sorted({r["envelope"] for r in ra}, key=lambda e: next(r["n50"] for r in ra if r["envelope"] == e)):
            rc = [r for r in ra if r["envelope"] == env]
            tight, bi, band = airtightness(arch, rc[0]["n50"], cfg)
            hvs = sorted({h for r in rc for h in r["hv"]})
            nc = Node(3, f"{nm(cfg, 'envelopes', env)} ({env}), {tight}",
                      {"archetype": arch, "envelope": env, "hv": hvs}, rc)
            nc.kind, nc.short = "Envelope and airtightness", nm(cfg, "envelopes", env)
            nc.sub = tight + (f", {band['name']}" if band.get("name") else "") + f" · {env}"
            nc.band = bi
            if band:
                nc.why.append(f"{band['label']}: {band.get('text', '')}")
            measure = cfg.get("airtightness_measure", {}).get(arch, {})
            if measure.get("note"):
                nc.why.append(measure["note"])
            explain_case(nc, cfg)
            attach_principles(nc, cfg)
            add_families(nc, rc, cfg)
            na.cases.append(nc)
        na.hvs = []
        for hv in sorted({h for r in ra for h in r["hv"]}):
            rh = [r for r in ra if hv in r["hv"]]
            nh = Node(2, f"{hv_name(cfg, arch, hv)} ({hv})", {"archetype": arch, "hv": [hv]}, rh)
            nh.kind, nh.short, nh.sub = "Heritage value", hv_name(cfg, arch, hv), hv
            nh.targets = [c for c in na.cases if hv in c.ctx["hv"]]
            nh.why.append("Leads to the envelope " + "; ".join(c.title for c in nh.targets) + ".")
            attach_principles(nh, cfg)
            na.hvs.append(nh)
    return root


def add_families(parent, rows, cfg):
    """Last column: one node per system family, with the ranked options."""
    for fam in cfg["families"] + [{"name": "Other", "codes": [], "needs": ""}]:
        rf = [r for r in rows if family_of(r["base"], cfg) == fam["name"]]
        if not rf:
            continue
        nf = Node(parent.level + 1, f"{fam['name']}: {cfg['archetypes'].get(parent.ctx['archetype'], '')}, "
                  f"{parent.title[0].lower()}{parent.title[1:]}", {**parent.ctx, "family": fam["name"]}, rf)
        nf.kind, nf.short, nf.sub = "System", fam["name"], fam.get("code", "")
        explain_family(nf, cfg, fam)
        attach_principles(nf, cfg)
        nf.table = rank(rf)
        parent.children.append(nf)


# ------------------------------------------------------------------ output
def row_cells(r, cfg):
    concept = cfg["concepts"].get(r["base"], r["base"])
    var = cfg.get("variants", {}).get(f"{r['archetype']} {r['concept']}")
    win = cfg.get("windows", {}).get(r["window"] or "", "")
    what = concept + (f"; {var}" if var else "") + (f"; {win}" if win else "")
    if r["f1"] is None:
        mould = "not yet assessed"
    elif r.get("f1_gt"):
        mould = f"not mould-safe: the worst zone needs f > {r['f1']:.2f}, which no junction reaches"
    elif r["junction_f"] is None:
        mould = "safe" if r["mould_safe"] else "not safe in one zone (†)"
    else:
        mould = f"safe at f = {r['junction_f']:g}" if r["mould_safe"] else f"needs f ≥ {r['f1']:.3f}"
        mould += " (†: check the other zones)" if r["dagger"] else ""
    if r["f1"] is not None and r.get("f_marks"):  # how the critical f was derived, e.g. bathroom excluded
        mould += "; " + "; ".join(notes(r, cfg, "label"))
    why = "; ".join(t for _, t in r["fails"]) or "–"
    ax = "≈" if r.get("approx") else ""
    return [named(r, cfg), what, cfg["controls"].get(r["control"], r["control"]), f"{ax}{r['co2']:.1f}",
            f"{ax}{r['comfort']:.1f}", f"{r['rh90']:.1f}" if r["rh90"] is not None else "–", fmt_pe(r), fmt_f(r),
            mould, why]


HEAD = ["Option", "Concept", "Control", "Time in CO₂ Category II, %", "Thermal comfort, %",
        "Humidity, 90th percentile, %", "Primary energy, kWh/m²·year", "Junction f needed",
        "Mould, existing junctions", "Why not"]
DRAWER_COLS = [0, 1, 7, 4, 5, 6, 8, 9, 10]  # status, option, PE, CO2, comfort, RH90, critical f, mould, why not


def to_md(root, cfg):
    out = []

    def node(n, depth):
        out.append("#" * depth + " " + n.title)
        out.extend(f"- {w}" for w in n.why)
        out.extend(f"> {t} *({s})*" for t, s in n.principles)
        if n.table:
            out.append("")
            out.append("| Status | " + " | ".join(HEAD) + " |")
            out.append("|" + "---|" * (len(HEAD) + 1))
            out.extend(f"| {STATUS[r['status']]} | " + " | ".join(row_cells(r, cfg)) + " |" for r in n.table)
        out.append("")

    node(root, 1)
    if cfg.get("status"):  # same banner as on the page
        out[1:1] = ["", f"**{cfg['status']}.** {cfg.get('status_text', '')}", ""]
    for na in root.children:
        node(na, 2)
        for nh in na.hvs:
            node(nh, 3)
        for nc in na.cases:
            node(nc, 3)
            for nf in nc.children:
                node(nf, 4)
    return "\n".join(out)


def prin_html(ps):
    return "".join(f'<div class="pr">{html.escape(t)} <small>({html.escape(s)})</small></div>' for t, s in ps)


COLW = [180, 230, 240, 480]                 # column widths (px): archetype, heritage value, envelope, system
GAP, BOX_H, HEAD_H, ROW_H, VGAP = 70, 100, 118, 19, 14
GROUP_H = 24                                 # principle heading in a system box (19 px + border and gap)


def x_of(col):
    return sum(COLW[:col]) + GAP * col


def to_html(root, cfg):
    """The graph as static HTML: boxes placed absolutely, lines in one SVG, one detail section per box.
    Positions are computed here, so the page shows without JavaScript; the script only adds the inputs,
    the drawer and the filters."""
    e, ids = html.escape, iter(range(10**6))
    boxes, edges, details, compare = [], [], [], {}

    def status(rows):
        st = {r["status"] for r in rows}
        return "ok" if "ok" in st else "comfort" if "comfort" in st else "no"

    def detail(n, nid):
        st = Counter(r["status"] for r in n.rows)
        h = (f'<section class="detail" id="d{nid}"><h2>{e(n.title)}</h2><p class="hint">{st["ok"]} of {len(n.rows)} '
             f'combinations meet all criteria' + (f', {st["comfort"]} need extra emitter capacity' if st["comfort"] else "")
             + ".</p>")
        h += "<ul>" + "".join(f"<li>{e(w)}</li>" for w in n.why) + "</ul>" if n.why else ""
        h += prin_html(n.principles)
        if n.table:
            head = ["Status"] + HEAD
            h += "<table><tr>" + "".join(f"<th>{e(head[i])}</th>" for i in DRAWER_COLS) + "</tr>"
            for r in n.table:
                c = [STATUS[r["status"]]] + row_cells(r, cfg)
                h += (f'<tr><td class="st {r["status"]}">{e(c[0])}</td>'
                      + "".join(f"<td>{e(c[i])}</td>" for i in DRAWER_COLS[1:]) + "</tr>")
            h += "</table>"
        details.append(h + "</section>")

    def place(n, col, y, h, attrs):
        nid = next(ids)
        n.box = (nid, col, y, h)
        detail(n, nid)
        st = Counter(r["status"] for r in n.rows)
        head = (f'<div class="k">{e(n.kind)}</div><div class="t">{e(n.short)}</div>'
                + (f'<div class="s">{e(n.sub)}</div>' if n.sub else "")
                + f'<div class="b">{st["ok"]} of {len(n.rows)} meet all criteria</div>')
        a = "".join(f' data-{k}="{e(v)}"' for k, v in attrs.items())
        style = f'left:{x_of(col)}px;top:{y:.0f}px;width:{COLW[col]}px;height:{h:.0f}px'
        if not n.table:
            boxes.append(f'<a class="node {status(n.rows)}" id="b{nid}" href="#d{nid}"{a} style="{style}">{head}</a>')
            return
        # system box: a block (buttons cannot sit inside a link) whose header links to the explanation
        envn = nm(cfg, "envelopes", n.ctx["envelope"])
        case = cfg["criteria"]["baseline"].get(f"{n.ctx['archetype']} {n.ctx['envelope']}", {})
        common = dict(case=f"{cfg['archetypes'].get(n.ctx['archetype'], '')}, {envn[:1].lower()}{envn[1:]}",
                      case_code=f"{n.ctx['archetype']} {n.ctx['envelope']}",
                      limits=dict(co2=cfg["criteria"]["co2_min"], comfort=case.get("comfort_min"),
                                  rh90=case.get("rh90_max")))

        def opts(rows):
            return [dict(name=name(r, cfg), principle=nm(cfg, "concepts", r["base"]), code=label(r, cfg),
                         st=r["status"], co2=r["co2"], comfort=r["comfort"], rh90=r["rh90"], pe=r["pe"],
                         lower=r["pe_lower"], vent=r.get("pe_vent", False), approx=r.get("approx", False),
                         f=r["f1"], fgt=r.get("f1_gt", False), dagger=r["dagger"], notes=notes(r, cfg, "warning"),
                         hv=hv_tokens(r["archetype"], r["hv"]).split(),
                         why="; ".join(t for _, t in r["fails"]))
                    for r in rows]

        def button(key, small):
            return (f'<button type="button" class="cmp{" sm" if small else ""}" data-box="{key}" '
                    f'aria-pressed="false">+ compare</button>')

        compare[f"b{nid}"] = dict(name=n.short, sys="", opts=opts(n.table), **common)
        inner = (f'<a class="hd" href="#d{nid}">{head}</a>{button(f"b{nid}", False)}'
                 '<div class="oh"><span class="l">Option</span><span class="c">code</span>'
                 '<span class="f" title="temperature factor the worst junction needs">f needed</span>'
                 '<span class="pe" title="primary energy, kWh/m²·year">energy</span></div>')
        for base, grp in by_principle(n.table):  # one heading per airflow principle, each comparable on its own
            vis = [r for r in grp if r["status"] != "no"]
            k = sum(r["status"] == "ok" for r in grp)
            key = f"b{nid}-{base}"
            compare[key] = dict(name=nm(cfg, "concepts", base), sys=n.short, opts=opts(grp), **common)
            inner += (f'<div class="g" title="{e(cfg["concepts"].get(base, base))}"><span class="l">'
                      f'{e(nm(cfg, "concepts", base))}</span><span class="gn">'
                      f'{f"{k} of {len(grp)} meet all criteria" if vis else "all rejected"}</span>{button(key, True)}</div>')
            inner += "".join(
                f'<div class="o" data-st="{r["status"]}" data-f="{f_num(r)}" '
                f'data-fgt="{1 if r.get("f1_gt") else 0}" '
                f'data-hv="{hv_tokens(r["archetype"], r["hv"])}" title="{e(named(r, cfg))}">'
                f'<i class="dot {r["status"]}"></i><span class="l">{e(short_name(r, grp, cfg))}'
                f'{" †" if r["dagger"] else ""}{r.get("f_marks", "")}</span><span class="c">{e(label(r, cfg))}</span>'
                f'<span class="f">{fmt_f(r)}</span><span class="pe">{e(fmt_pe(r))}</span></div>' for r in vis)
        rej = sum(r["status"] == "no" for r in n.table)
        inner += (f'<div class="more">{f"+ {rej} rejected (see explanation) · " if rej else ""}'
                  f'energy: primary energy, kWh/m²·year</div>')
        inner += "".join(f'<div class="warn">{e(w)}</div>' for w in box_warnings(n.table))
        boxes.append(f'<div class="node {status(n.rows)} sys" id="b{nid}" data-d="#d{nid}"{a} style="{style}">'
                     f'{inner}</div>')

    def box_warnings(table):  # one line per footnote mark of the options in a system box
        return sorted({w for r in table for w in notes(r, cfg, "warning")})

    def mid(n):
        return n.box[2] + n.box[3] / 2

    def line(a, b):
        x1, x2 = x_of(a.box[1]) + COLW[a.box[1]], x_of(b.box[1])
        y1, y2, xm = mid(a), mid(b), (x1 + x2) / 2
        edges.append(f'<path data-a="b{a.box[0]}" data-b="b{b.box[0]}" '
                     f'd="M{x1} {y1:.0f} C{xm:.0f} {y1:.0f},{xm:.0f} {y2:.0f},{x2} {y2:.0f}"/>')

    def bands(cases):
        return " ".join(f"b{c.band}" for c in cases if c.band is not None)

    y0 = 0
    for na in root.children:
        arch = na.ctx["archetype"]
        y = y0
        for nc in na.cases:  # systems first: the tallest column sets the height
            top = y
            for nf in nc.children:
                h = (HEAD_H + ROW_H * (sum(r["status"] != "no" for r in nf.table) + len(box_warnings(nf.table)))
                     + GROUP_H * len(by_principle(nf.table)))
                place(nf, 3, y, h, {"arch": arch, "hv": hv_tokens(arch, nc.ctx["hv"]), "band": bands([nc]),
                                    "fam": nf.ctx["family"]})
                y += h + VGAP
            place(nc, 2, (top + y - VGAP) / 2 - BOX_H / 2, BOX_H,
                  {"arch": arch, "hv": hv_tokens(arch, nc.ctx["hv"]), "band": bands([nc])})
            y += 2 * VGAP
        # heritage values next to the envelope they lead to, without overlapping
        groups = {}  # heritage values with the same envelope(s) form a group, centred on its envelope(s)
        for nh in na.hvs:
            groups.setdefault(sum(map(mid, nh.targets)) / len(nh.targets), []).append(nh)
        end = y0 - VGAP
        for centre, grp in sorted(groups.items()):
            span = len(grp) * BOX_H + (len(grp) - 1) * VGAP
            yy = max(centre - span / 2, end + VGAP)
            for nh in grp:
                place(nh, 1, yy, BOX_H, {"arch": arch, "hv": hv_tokens(arch, [nh.sub]), "band": bands(nh.targets)})
                yy += BOX_H + VGAP
            end = yy - VGAP
        bottom = max(y, end)
        place(na, 0, sum(map(mid, na.hvs)) / len(na.hvs) - BOX_H / 2, BOX_H,
              {"arch": arch, "hv": hv_tokens(arch, [n.sub for n in na.hvs]), "band": bands(na.cases)})
        for nh in na.hvs:
            line(na, nh)
            for nc in nh.targets:
                line(nh, nc)
        for nc in na.cases:
            for nf in nc.children:
                line(nc, nf)
        y0 = bottom + 50
    w, h = x_of(3) + COLW[3], y0 - 50
    heads = "".join(f'<div class="ch" style="left:{x_of(i)}px;width:{COLW[i]}px">{t}</div>' for i, t in
                    enumerate(["Archetype", "Heritage value", "Envelope and airtightness", "System and options"]))
    graph = (f'<div class="heads" style="width:{w}px">{heads}</div>'
             f'<div class="graph" style="width:{w}px;height:{h:.0f}px">'
             f'<svg width="{w}" height="{h:.0f}">{"".join(edges)}</svg>{"".join(boxes)}</div>')
    return graph, "".join(details), compare


def filters_html(root, cfg):
    e = html.escape

    def sel(i, name, opts):
        return (f'<label>{name} <select id="{i}"><option value="">all</option>'
                + "".join(f'<option value="{e(v)}">{e(t)}</option>' for v, t in opts) + "</select></label>")
    archs = [(n.ctx["archetype"], f"{n.short} ({n.sub})") for n in root.children]
    hvs = sorted({(hv_tokens(n.ctx["archetype"], [h.sub]),
                   f"{cfg.get('countries', {}).get(country(n.ctx['archetype']), country(n.ctx['archetype']))}: "
                   f"{h.short} ({h.sub})") for n in root.children for h in n.hvs})
    bands = [(f"b{i}", b["label"]) for i, b in enumerate(cfg.get("airtightness", []))]
    return ('<div class="row"><b>Your building</b>' + sel("fa", "Archetype", archs)
            + sel("fh", "Heritage value", hvs) + sel("fb", "Airtightness", bands) + "</div>"
            '<div class="row"><b>Your constraints</b><label>Heat emitters <select id="fe"><option value="">not set</option>'
            '<option value="existing">existing radiators</option><option value="spare">spare capacity or extra emitters'
            '</option></select></label><label>f-value of your worst junction <input id="fj" type="number" min="0" max="1" '
            'step="0.01" placeholder="e.g. 0.55"></label></div>'
            '<div class="row"><b>Possible in the building</b><span id="ff">' + " ".join(
                f'<label><input type="checkbox" checked value="{e(f["name"])}"> {e(f["name"])}</label>'
                for f in cfg["families"]) + "</span></div>")


LEGEND = ("Options per system: green meets all criteria; amber fails only thermal comfort with the existing "
          "radiators, so it needs extra emitter capacity (its primary energy is then a lower bound, >); rejected "
          "options (not enough time in CO₂ Category II, or too humid) are counted, not listed. 'f needed': the "
          "temperature factor the worst junction needs to be mould-safe (class 1, worst zone). † with the existing "
          "junctions another zone is not mould-safe (D3.5 Table 4.5). ᵃ a note on how the critical f of that case "
          "was derived (Estonia: bathroom excluded, see the warning in its boxes). ‡ primary energy of the ventilation energy relative "
          "to the original state (Estonian case, Estonian weighting factors), not the total primary energy of the building. ≈ approximate value. – not yet available. Codes such as "
          "V1.1 + C4 refer to D3.5.")
INTRO = ("Read from left to right. Lines from several heritage values into one envelope: those values lead to the same "
         "renovation, so to the same simulated case. A lower n50 means more effort in airtightness; compare the systems "
         "behind each envelope. Set your constraints above: options that do not fit fade. Click a box for the explanation.")


def write_outputs(root, rows, cfg, out, warnings):
    out.mkdir(exist_ok=True)
    (out / "guide.md").write_text(to_md(root, cfg), encoding="utf-8")
    graph, details, compare = to_html(root, cfg)
    e = html.escape
    fill = {
        "__TITLE__": e(root.title),
        "__SUBTITLE__": f'<p class="subtitle">{e(cfg["subtitle"])}</p>' if cfg.get("subtitle") else "",
        "__STATUS__": (f'<p class="status" role="note"><b>{e(cfg["status"])}.</b> {e(cfg.get("status_text", ""))}</p>'
                       if cfg.get("status") else ""),
        "__LEGEND__": e(LEGEND),
        "__INTRO__": e(INTRO),
        "__PRINCIPLES__": prin_html(root.principles) + "".join(f'<div class="pr">⚠ {e(w)}</div>' for w in warnings),
        "__FILTERS__": filters_html(root, cfg),
        "__GRAPH__": graph,
        "__DETAILS__": details,
        "/*__COMPARE__*/{}": json.dumps(compare, ensure_ascii=False).replace("</", "<\\/"),
    }
    page = (HERE / "guide_template.html").read_text(encoding="utf-8")
    for k, v in fill.items():
        page = page.replace(k, v)
    (out / "guide.html").write_text(page, encoding="utf-8")
    with open(out / "scored_matrix.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["#", "archetype", "envelope", "hv", "family", "concept", "window", "control", "co2", "comfort",
                    "rh90", "pe", "pe_lower_bound", "f1", "f1_more_than", "f3", "dagger", "junction_f", "mould_safe",
                    "status",
                    "reasons"])
        for r in rows:
            w.writerow([r["num"], r["archetype"], r["envelope"], " ".join(r["hv"]), family_of(r["base"], cfg),
                        r["concept"], r["window"] or "", r["control"], r["co2"], r["comfort"], r["rh90"], r["pe"],
                        r["pe_lower"], r["f1"], r.get("f1_gt", False), r["f3"], r["dagger"], r["junction_f"],
                        r["mould_safe"], r["status"],
                        "; ".join(t for _, t in r["fails"])])


def advise(rows, cfg, a):
    hv = "HV" + a.hv.replace("HV", "")
    sel = [r for r in rows if r["archetype"] == a.archetype and hv in r["hv"]
           and family_of(r["base"], cfg) not in (a.exclude or [])]
    print(f"\nCase: {a.archetype} ({cfg['archetypes'].get(a.archetype, '?')}), {hv} "
          f"({hv_name(cfg, a.archetype, hv)})" + (f", excluded: {', '.join(a.exclude)}" if a.exclude else ""))
    if not sel:
        print("No simulated combination matches this case. Closest data: other heritage values of this archetype.")
        return
    for env in sorted({r["envelope"] for r in sel}):
        print(f"\nEnvelope {env}: {cfg['envelopes'].get(env, '')}")
        for i, r in enumerate(rank([r for r in sel if r["envelope"] == env]), 1):
            if r["f1"] is None:
                m = " mould safety not yet assessed"
            elif r.get("f1_gt"):
                m = f" not mould-safe: worst zone needs f > {r['f1']:.2f}"
            if r.get("f_marks"):
                m += " (" + "; ".join(notes(r, cfg, "label")) + ")"
            elif r["junction_f"] is None:
                m = " mould-safe" if r["mould_safe"] else " not mould-safe in one zone (†)"
            else:
                m = " mould-safe in worst zone" if r["mould_safe"] else f" needs f ≥ {r['f1']:.3f}"
                m += " (†: check the other zones)" if r["dagger"] else ""
            why = "; ".join(t for _, t in r["fails"])
            print(f"  {i:2d}. {label(r, cfg):18s} {family_of(r['base'], cfg):24s} PE {fmt_pe(r):>6s} "
                  f"[{STATUS[r['status']]}]{m}" + (f" – {why}" if why else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--matrix", default=HERE / "selection_matrix.tsv", type=Path)
    ap.add_argument("--docx", type=Path, help="read Table 4.5 from the Word deliverable instead of the TSV")
    ap.add_argument("--write-tsv", action="store_true",
                    help="with --docx: also write the table to --matrix (selection_matrix.tsv), so the repository "
                         "holds the matrix the guide was built from")
    ap.add_argument("--config", default=HERE / "guide.toml", type=Path)
    ap.add_argument("--out", default=HERE / "out", type=Path)
    ap.add_argument("--archetype"), ap.add_argument("--hv")
    ap.add_argument("--junction-f", type=float, help="f-value of your critical junction (class 1)")
    ap.add_argument("--exclude", nargs="*", help='system families that are not possible, e.g. "Central ventilation with heat recovery"')
    a = ap.parse_args()
    cfg = tomllib.loads(a.config.read_text(encoding="utf-8"))
    table = read_docx(a.docx) if a.docx else read_tsv(a.matrix)
    if a.write_tsv:
        if not a.docx:
            sys.exit("--write-tsv needs --docx")
        with open(a.matrix, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, delimiter="\t", lineterminator="\n").writerows(table)
        print(f"{len(table) - 1} rows from {a.docx.name} -> {a.matrix}")
    rows = parse(table)
    warnings = score(rows, cfg)
    root = build(rows, cfg)
    write_outputs(root, rows, cfg, a.out, warnings)
    for w in warnings:
        print("warning:", w)
    print(f"{len(rows)} rows -> {a.out / 'guide.html'}, guide.md, scored_matrix.csv")
    if a.archetype and a.hv:
        if a.junction_f is not None:
            score(rows, cfg, a.junction_f)
        advise(rows, cfg, a)


if __name__ == "__main__":
    main()
