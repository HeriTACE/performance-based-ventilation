"""Turn the D3.5 selection matrix into a design guide: a decision tree a designer can walk.

Path through the graph: archetype -> heritage value -> envelope with its airtightness (q50) -> system family
with its ranked concept and control combinations. Every node says why: the numbers are computed from the
matrix, the hand-written principles come from guide.toml.

usage:
  python build_guide.py                               # guide.html, guide.md, scored_matrix.csv in out/
  python build_guide.py --docx D3.5.docx --write-tsv  # read Table B.5 from Word into selection_matrix.tsv
  python build_guide.py --archetype BE-A1 --hv 3.2 [--junction-f 0.61] [--exclude "Central ventilation with heat recovery"]
                                                      # also print the advice for one specific case
Python 3.11+, standard library only.
"""
import argparse
import base64
import csv
import html
import json
import re
import sys
import tomllib
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from math import floor
from pathlib import Path

HERE = Path(__file__).resolve().parent
NUM = re.compile(r"-?\d+(?:[.,]\d+)?")
STATUS = {"ok": "meets CO₂ and comfort", "comfort": "fails comfort only (existing radiators)", "no": "rejected"}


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
COLS = {"num": r"^#", "arch": r"Archetype", "hv": r"\bHV\b", "q50": r"q50", "vent": r"Vent", "ctrl": r"Control",
        "co2": r"CO[₂2]", "comfort": r"[Cc]omfort", "rh10": r"RH10", "rh90": r"RH90", "pe": r"Primary",
        "f": r"Critical"}


NOTE_MARKS = "ᵃᵇᶜᵈᵉ"


def num(s):
    m = NUM.search(s or "")
    return float(m.group().replace(",", ".")) if m else None


def whole(s):
    """A result as a whole number, halves up (round() would give 94 for 94.5): the models cannot resolve smaller
    differences, so D3.5 rounds a result before it compares it with a limit (Section 7.4.4)."""
    v = num(s)
    return None if v is None else floor(v + 0.5)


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
            num=g("num"), archetype=arch[1],
            envelope=re.sub(r"^BS(\d+)_RB$", r"RB\1", arch[2] or "as built"),  # D2.1 writes BS1_RB, D3.5 RB1
            hv=["HV" + h for h in re.split(r"[;/,\s]+", g("hv").replace("HV", "")) if h],
            q50=num(g("q50")), concept=vent[1] + (vent[2] or ""), base=vent[1], window=vent[3],
            control=g("ctrl"), co2=whole(g("co2")), comfort=whole(g("comfort")), comfort_mark="*" in g("comfort"),
            rh10=whole(g("rh10")), rh90=whole(g("rh90")), pe=whole(g("pe")), pe_lower=">" in g("pe"),
            pe_vent="‡" in g("pe"), approx="≈" in g("co2") + g("comfort"),
            f1=float(f_vals[0].replace(",", ".")) if f_vals else None,
            f1_str=f_vals[0].replace(",", ".") if f_vals else None,  # as written, e.g. 0.60
            f_marks="".join(ch for ch in f if ch in NOTE_MARKS),  # footnote marks, see [f_notes] in guide.toml
            f3=float(f_vals[1].replace(",", ".")) if len(f_vals) > 1 else None,
            f3_le="≤" in f or "<=" in f, dagger="†" in f,
            f1_gt=f.strip().startswith(">")))  # "> 1.00": more than any junction can reach
    return out


def complete(rows, cfg):
    """Rows that can be judged; a row a partner has not finished yet is left out, with a message."""
    def missing(r):
        need = ["co2", "pe"] + (["comfort"] if comfort_limit(r["archetype"], r["envelope"], cfg) is not None else [])
        return [k for k in need if r[k] is None]
    for r in rows:
        if missing(r):
            print(f"left out: row {r['num']} ({r['archetype']} {r['concept']} {r['control']}) has no {', '.join(missing(r))} yet")
    return [r for r in rows if not missing(r)]


# ------------------------------------------------------------------ scoring
def case_of(arch, env, cfg):
    """Remarks and exceptions of a case ([criteria.cases] in guide.toml); empty for most cases."""
    return cfg["criteria"].get("cases", {}).get(f"{arch} {env}", {})


def comfort_limit(arch, env, cfg):
    """The comfort limit of a case in %, or None when comfort is reported but not checked."""
    return cfg["criteria"]["comfort_min"] if case_of(arch, env, cfg).get("comfort_checked", True) else None


def remarks(arch, env, cfg):
    """What every reader of a case must know, e.g. a zone that is not counted: shown wherever the case appears."""
    return case_of(arch, env, cfg).get("remarks", [])


def fixed(r, cfg):
    """(few words, sentence) when better junctions cannot settle the mould verdict of a row; otherwise None."""
    if r["f1"] is None:
        return "mould not yet assessed", "mould is not yet assessed: the critical f-value is not available yet"
    if r["f1_gt"]:  # needs more than f = 1.00
        return "no junction is enough against mould", f"not mould-safe: the worst zone needs f > {r['f1_str']}, which no junction reaches"
    for m in r["f_marks"]:  # a zone outside the critical f that is never mould-safe
        if unsafe := cfg.get("f_notes", {}).get(m, {}).get("unsafe"):
            return unsafe, cfg["f_notes"][m]["warning"] + ("; with the junctions of this envelope, another zone is not either" if r["dagger"] else "")
    return None


def mould(r, cfg, f=None):
    """Mould verdict of a row: (mould-safe?, few words, sentence). Without f, with the junctions of the simulated envelope:
    the † of the matrix. With f, the weakest junction of the designer's building against the critical f of the worst zone
    (class 1), as in D3.5 Chapter 10. The critical f is rounded up to two decimals, so just below it is "at the limit".
    mould() in guide_template.html follows the same rule for the f that a reader fills in."""
    if fix := fixed(r, cfg):
        return False, *fix
    if f is None:
        return ((False, "junctions need improving", "with the junctions of this envelope, at least one zone is not mould-safe († in D3.5)")
                if r["dagger"] else (True, "mould-safe", "mould-safe with the junctions of this envelope"))
    if f >= r["f1"] - 1e-9:
        return True, "mould-safe", f"mould-safe with your junctions: it needs f ≥ {r['f1_str']}"
    if f > r["f1"] - 0.01 + 1e-9:
        return False, "at the limit for mould", f"your junction (f = {f:g}) is at the limit: the f needed is {r['f1_str']}, rounded up to two decimals"
    return False, "junctions need improving", f"needs f ≥ {r['f1_str']}, your weakest junction has f = {f:g}"


def score(rows, cfg, junction_override=None):
    warnings = []
    for r in rows:
        r["fails"] = []
        r["pe_vent"] = r["pe_vent"] or r["archetype"] in cfg["criteria"].get("energy_relative", [])
        if r["co2"] < cfg["criteria"]["co2_min"]:
            r["fails"].append(("IAQ", f"CO₂ Cat. II {r['co2']} % < {cfg['criteria']['co2_min']:g} %"))
        limit = comfort_limit(r["archetype"], r["envelope"], cfg)
        if limit is not None:
            low = r["comfort"] < limit
            if low:
                r["fails"].append(("comfort", f"comfort {r['comfort']} % < {limit:g} %"))
            if r["comfort_mark"] != low:
                warnings.append(f"row {r['num']}: comfort marker (*) in the matrix disagrees with the limit of {limit:g} %")
        kinds = {k for k, _ in r["fails"]}
        r["status"] = "ok" if not kinds else "comfort" if kinds == {"comfort"} else "no"
        r["junction_f"] = junction_override
        r["mould"] = mould(r, cfg, junction_override)
        r["mould_safe"] = None if r["f1"] is None else r["mould"][0]
    return warnings


def leave_out(rows, cfg):
    """Take the heritage values for which a system is left out ([[left_out]] in guide.toml) off its rows. A row without
    any heritage value left is not shown; its results are still used as an indication for another envelope."""
    for r in rows:
        out = left_out_for(r["archetype"], family_of(r["base"], cfg), cfg)
        r["left_out"] = "; ".join(f"{h}: {out[h]}" for h in r["hv"] if h in out)
        r["hv"] = [h for h in r["hv"] if h not in out]


def left_out_for(arch, family, cfg):
    """{heritage value: reason} for a system family."""
    return {h: x["reason"] for x in cfg.get("left_out", []) if x["country"] == country(arch) and x["family"] == family
            for h in x["hv"]}


def family_of(base, cfg):
    return next((fam["name"] for fam in cfg["families"] if base in fam["codes"]), "Other")


def label(r, cfg):
    """Code of an option, e.g. V12.1 (T) + C2; shown second, after name()."""
    v = r["concept"] + (f" ({r['window']})" if r["window"] else "")
    return f"{v} + {r['control']}"


def pick(table, arch, code, default=None):
    """Entry of a guide.toml table for a code; the same code can mean something else per archetype or country."""
    return next((table[k] for k in (f"{arch} {code}", f"{country(arch)} {code}", code) if k in table), default)


def nm(cfg, kind, code, arch=""):
    """Readable name of a code from [names.<kind>] in guide.toml; the code itself when there is none."""
    return pick(cfg.get("names", {}).get(kind, {}), arch, code, code)


def concept_name(r, cfg):
    """Readable name of a concept with its variant, e.g. Conventional, office as exhaust room."""
    layout = pick(cfg["names"]["layouts"], r["archetype"], r["concept"])
    return nm(cfg, "concepts", r["base"], r["archetype"]) + (f", {layout}" if layout else "")


def name(r, cfg):
    """Readable name of an option: concept with variant, control and, when it matters, the windows."""
    return (f"{concept_name(r, cfg)}, {nm(cfg, 'controls', r['control'])}"
            + (f", {nm(cfg, 'windows', r['window'])}" if r["window"] else ""))


def country(arch):
    return arch.split("-")[0]


def hv_name(cfg, arch, hv):
    """The heritage scenario behind a code is defined per country (D3.5 Table B.2)."""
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
        out += f", {nm(cfg, 'layouts', r['concept'], r['archetype'])}"
    return out + (f", {nm(cfg, 'windows', r['window'])}" if r["window"] else "")


def variant(r, cfg):
    """Variant number of a concept: V1.2 -> 2; without a suffix from [variant_of] in guide.toml."""
    return int(r["concept"].split(".")[1]) if "." in r["concept"] else cfg.get("variant_of", {}).get(r["base"], 1)


def rank(rows):
    """Best first: by status, then energy. Equal energy (whole numbers) is a tie: mould-safe first, then the lowest f needed."""
    order = {"ok": 0, "comfort": 1, "no": 2}
    return sorted(rows, key=lambda r: (order[r["status"]], r["pe"], not r["mould"][0], r["f1"] or 9))


def lowest(rows, cfg):
    """The lowest energy use in a list of rows, with every option that has it."""
    best = [r for r in rank(rows) if r["pe"] == min(x["pe"] for x in rows)]
    return f"{fmt_pe(best[0])} kWh/(m²·year) with " + "; ".join(named(r, cfg) for r in best)


# ------------------------------------------------------------------ graph
class Node:
    def __init__(self, level, title, ctx, rows):
        self.level, self.title, self.ctx, self.rows = level, title, ctx, rows
        self.why, self.principles, self.children, self.table = [], [], [], None
        self.kind, self.short, self.sub = "", "", ""  # box text, set by build()
        self.text, self.facts, self.more = "", [], []  # what the box represents: [about.*] in guide.toml
        self.parts = []  # further lists in the explanation: (heading, [(name, text), ...])
        self.like = ""  # only for a system that was not simulated: its results with another envelope


def describe(node, cfg, kind, code, default=""):
    """What the box represents, from [about.<kind>] in guide.toml."""
    about = pick(cfg["about"][kind], node.ctx["archetype"], code, {})
    node.text = about.get("text", default)
    node.facts = about.get("facts", []) + node.facts
    node.more = about.get("more", [])
    if not about:
        print(f"no description: add [about.{kind}.\"{code}\"] to guide.toml ({node.ctx['archetype']})")


def count_text(rows, with_mould=True):
    """The result of a group of options in one line; summary() in guide_template.html writes the same."""
    ok, fail = [r for r in rows if r["status"] == "ok"], sum(r["status"] == "comfort" for r in rows)
    return (f"{len(ok)} of {len(rows)} meet CO₂ and comfort"
            + (f", {sum(r['mould'][0] for r in ok) or 'none'} mould-safe" if ok and with_mould else "")
            + (f"; {fail} fail{'s' if fail == 1 else ''} comfort" if fail else ""))


def energy_text(rows):
    """Lowest energy use, and the lowest of the mould-safe options when that is another one."""
    ok = [r for r in rows if r["status"] == "ok"]
    if not ok:
        return ""
    low, safe = min(r["pe"] for r in ok), [r["pe"] for r in ok if r["mould"][0]]
    return (f"energy from {low} kWh/(m²·year)" + (" ‡" if ok[0].get("pe_vent") else "")
            + (f", mould-safe from {min(safe)}" if safe and min(safe) > low else ""))


def without_ventilation(arch, env, cfg):
    """Primary energy of the same building without ventilation system, as text, or "" when D3.5 does not give it."""
    v = cfg.get("baseline_energy", {}).get(f"{arch} {env}")
    return f"{v:g} kWh/(m²·year)" if v else ""


def result_line(n):
    if not n.rows:
        return "No results of its own: not simulated in D3.5."
    st = Counter(r["status"] for r in n.rows)
    return (f"{st['ok']} of {len(n.rows)} combinations meet CO₂ and comfort"
            + (f", {st['comfort']} need extra emitter capacity" if st["comfort"] else "") + ".")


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
    return (">" if r["pe_lower"] else "") + f"{r['pe']}" + (" ‡" if r.get("pe_vent") else "")


def fmt_rh(r, cfg):
    if r["rh90"] is None:
        return "–"
    return f"{r['rh90']}" + (" (high humidity)" if r["rh90"] > cfg["criteria"]["rh90_high"] else "")


MARKS = {  # explained in the tooltip of an option and below the table in its window
    "f needed": "the temperature factor that the worst junction needs to stay free of mould (class 1, worst zone). "
                "“> 1.00” is more than any junction reaches. D3.5 Annex E gives the airflow a room needs per f-value.",
    "ᵃ": "how the critical f was derived (Estonia: without the bathroom, see the warning in the boxes).",
    "> before an energy use": "lower bound: the existing radiators are too small to keep the rooms comfortable.",
    "‡": "only the ventilation energy relative to the original state (Estonia), not the total primary energy of the building.",
}


def marks(r):
    """The marks that an option carries, as keys of MARKS."""
    return [k for k, on in (("ᵃ", "ᵃ" in r.get("f_marks", "")), ("> before an energy use", r["pe_lower"]),
                            ("‡", r.get("pe_vent"))) if on]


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


def explain_case(node, cfg, q50):
    """Envelope level: limits used, best picks, and the effect of the control strategy."""
    rows, c = node.rows, node.ctx
    n50 = cfg.get("n50", {}).get(f"{c['archetype']} {c['envelope']}{c['q50']}")
    tight, _, band = airtightness(c["archetype"], q50, cfg)
    tight = tight if rows else tight.replace("=", "≈") + " (assumed)"
    node.facts.append(["Airtightness", tight + (f", n50 = {n50:.2f} h⁻¹" if n50 else "") + ". "
                       + (band.get("text") or cfg.get("q50_unconfirmed", {}).get(c["archetype"], ""))])
    if base := without_ventilation(c["archetype"], c["envelope"], cfg):
        node.facts.append(["Without ventilation system", f"{base} of primary energy, with windows opened by hand; this misses the CO₂ requirement"])
    describe(node, cfg, "envelopes", c["envelope"], pick(cfg["envelopes"], c["archetype"], c["envelope"], ""))
    if not rows:
        return
    limit = comfort_limit(c["archetype"], c["envelope"], cfg)
    node.why.append(f"Requirements: CO₂ Cat. II ≥ {cfg['criteria']['co2_min']:g} %"
                    + (f" and comfort ≥ {limit:g} %" if limit is not None else "") + " of the occupied hours.")
    note = case_of(c["archetype"], c["envelope"], cfg).get("note")
    node.why += ([note] if note else []) + [x["text"] for x in remarks(c["archetype"], c["envelope"], cfg)]
    rh = [r["rh90"] for r in rows if r["rh90"] is not None]
    if rh:
        high = cfg["criteria"]["rh90_high"]
        node.why.append(f"Humidity (RH90, reported only): {min(rh)}–{max(rh)} %, above {high:g} % in "
                        f"{sum(x > high for x in rh)} of {len(rh)} combinations"
                        + (f" ({case_of(c['archetype'], c['envelope'], cfg).get('rh90_note', 'high humidity')})"
                           if max(rh) > high else "") + ".")
    for m in sorted({m for r in rows for m in r.get("f_marks", "")}):  # how the critical f was derived here
        node.why.append(f"{m} {cfg.get('f_notes', {}).get(m, {}).get('text', '')}")
    ok = [r for r in rows if r["status"] == "ok"]
    if not ok:
        node.why.append("No combination meets CO₂ and comfort in this case.")
        return
    node.why.append(f"Lowest energy: {lowest(ok, cfg)}.")
    safe, open_ = [r for r in ok if r["mould"][0]], [r for r in ok if not fixed(r, cfg)]
    node.why.append(f"Mould, with the junctions of this envelope: {len(safe) or 'none'} of the {len(ok)} combinations that meet CO₂ and "
                    f"comfort {'is' if len(safe) < 2 else 'are'} mould-safe in every zone that was assessed"
                    + ("." if safe or not open_ else "; improve the junctions first."))
    if safe and len(safe) < len(ok):
        node.why.append(f"Lowest energy of the mould-safe ones: {lowest(safe, cfg)}.")
    if open_:
        robust = min(open_, key=lambda r: (r["f1"], r["pe"]))
        node.why.append(f"Least demanding for the junctions: {named(robust, cfg)} (needs f ≥ {robust['f1_str']}, "
                        f"{fmt_pe(robust)} kWh/(m²·year)).")
    if n := sum(r["f1"] is None for r in ok):
        node.why.append(f"Mould: the critical f-value is not yet available for {n} of them.")
    node.why.append("To lower the f a room needs: D3.5 Annex E gives design charts and look-up tables of the airflow per "
                    "f-value and room type (full data set on Zenodo, DOI to come).")
    # control effect: per concept with at least two acceptable controls, which control is cheapest
    wins, n = Counter(), 0
    for key in sorted({(r["concept"], r["window"]) for r in ok}, key=str):
        grp = [r for r in ok if (r["concept"], r["window"]) == key]
        if len(grp) > 1:
            n += 1
            wins.update({r["control"] for r in grp if r["pe"] == min(x["pe"] for x in grp)})
    if n:
        node.why.append("Control strategy: lowest energy with " + ", ".join(
            f"{nm(cfg, 'controls', k)} ({k}) in {v} of {n} concepts" for k, v in wins.most_common())
            + (" (a tie counts for both)" if wins.total() > n else "") + ".")


def explain_family(node, cfg, fam, rows):
    """System level. rows: the results shown, of this envelope or, for a system not simulated with it, of another one."""
    if fam["needs"]:
        node.facts = [["Needs", fam["needs"]], ["Effect on the façade", fam["impact"]]]
        describe(node, cfg, "families", fam["name"])
    arch = node.ctx["archetype"]
    about = {c: p["text"] for p in cfg["about"]["principles"] for c in p["codes"]}
    items = []
    for base, grp in by_principle(rank(rows)):  # airflow principles, best first
        pes = [r["pe"] for r in grp if r["status"] == "ok"]
        here = {}  # what each variant does in this building
        for r in sorted(grp, key=lambda r: r["concept"]):
            if f"{arch} {r['concept']}" in cfg["variant_help"]:
                here[pick(cfg["names"]["layouts"], arch, r["concept"], "")] = cfg["variant_help"][f"{arch} {r['concept']}"]
        here = "; ".join(f"{k} ({v})" if k else v for k, v in here.items())
        items.append((f"{nm(cfg, 'concepts', base, arch)} ({base})",
                      about.get(base, cfg["concepts"].get(base, base) + ".") + (f"\nIn this building: {here}." if here else "")
                      + f"\n{count_text(grp, not node.like)}{f', {pe_range(pes)}' if pes else ''}."))
    node.parts = [("Airflow principles", items),
                  ("Control strategies", [(f"{nm(cfg, 'controls', c)} ({c})", cfg["control_help"].get(c, cfg["controls"].get(c, c)) + ".")
                                          for c in sorted({r["control"] for r in rows})])]
    if node.like:
        return
    ok = [r["pe"] for r in rows if r["status"] == "ok"]
    if ok:
        node.why.append(f"Primary energy of those: {pe_range(ok)}"
                        + (" (‡: only the ventilation energy relative to the original state)." if rows[0].get("pe_vent") else "."))
    reasons = Counter(k for r in rows for k, _ in r["fails"])
    if reasons:
        node.why.append("Failures: " + ", ".join(f"{k} in {v}" for k, v in reasons.most_common()) + ".")
    node.why += [x["text"] for x in remarks(arch, node.ctx["envelope"], cfg)]


def pe_range(pes):
    lo, hi = min(pes), max(pes)
    return (f"{lo}" if lo == hi else f"{lo}–{hi}") + " kWh/(m²·year)"


def airtightness(arch, q50, cfg):
    """Text, band index and band of an envelope's airtightness ([[airtightness]] in guide.toml). An archetype in
    [q50_unconfirmed] gets no band."""
    text = "q50 not yet available" if q50 is None else f"q50 = {q50:g} m³/(h·m²)"
    if q50 is None or arch in cfg.get("q50_unconfirmed", {}):
        return text, None, {}
    return text, *next((i, b) for i, b in enumerate(cfg["airtightness"])
                       if b.get("min", float("-inf")) <= q50 < b.get("max", float("inf")))


def build(rows, cfg):
    """Graph: archetype -> heritage value -> envelope (one simulated case, with its q50) -> system families.
    Several heritage values can lead to the same envelope: those are separate boxes with lines into one case."""
    every, rows = rows, [r for r in rows if r["hv"]]  # every: also the rows left out for their heritage value
    root = Node(0, cfg.get("title", "Design guide"), {}, rows)
    for arch in sorted({r["archetype"] for r in rows}):
        ra = [r for r in rows if r["archetype"] == arch]
        na = Node(1, f"{cfg['archetypes'].get(arch, arch)} ({arch})", {"archetype": arch}, ra)
        describe(na, cfg, "archetypes", arch)
        na.kind, na.short, na.sub = "Archetype", cfg["archetypes"].get(arch, arch), arch
        attach_principles(na, cfg)
        root.children.append(na)
        na.cases = []
        envs = {(r["envelope"], r["q50"]) for r in ra}
        # envelopes without any simulation for this archetype: shown with the results of another one as an indication
        extra = {x["envelope"]: x for x in cfg.get("not_simulated", [])
                 if x["archetype"] == arch and x["envelope"] not in {v for v, _ in envs}}
        for x in extra.values():
            envs.add((x["envelope"], next(r["q50"] for r in ra if r["envelope"] == x["like"])))
            for hv in x["hv"]:
                if any(hv in r["hv"] for r in ra):
                    print(f"warning: {arch} {hv} has results in the matrix and also leads to {x['envelope']}, which has none; correct one of them")
        envs = sorted(envs, key=lambda c: (c[1] is None, c[1] or 0, c[0] in extra, c[0]))  # airtight first, then those with results
        for env, q50 in envs:  # an envelope simulated with several airtightness levels: one box per level
            rc = [r for r in ra if (r["envelope"], r["q50"]) == (env, q50)]
            several = sum(x == env for x, _ in envs) > 1
            tight, bi, band = airtightness(arch, q50, cfg)
            tight = tight if rc else tight.replace("=", "≈")
            hvs = sorted({h for r in rc for h in r["hv"]}) if rc else extra[env]["hv"]
            envn = nm(cfg, "envelopes", env, arch)
            nc = Node(3, f"{envn} ({env}), {tight}", {"archetype": arch, "envelope": env, "hv": hvs,
                                                      "q50": "" if not several else " –" if q50 is None else f" {q50:g}"}, rc)
            nc.kind, nc.short = "Envelope and airtightness", envn
            nc.sub = tight + (f", {band['name']}" if band.get("name") else "") + f" · {env}"
            nc.band = bi
            explain_case(nc, cfg, q50)
            attach_principles(nc, cfg)
            add_families(nc, rc, cfg)
            add_not_simulated(nc, [r for r in every if r["archetype"] == arch], cfg)
            for fam in cfg["families"]:
                gone = [r for r in every if not r["hv"] and (r["archetype"], r["envelope"], r["q50"]) == (arch, env, q50)
                        and family_of(r["base"], cfg) == fam["name"]]
                if gone:
                    text = (f"{fam['name']} were simulated with this envelope too (combinations that meet "
                            f"CO₂ and comfort: {sum(r['status'] == 'ok' for r in gone)} of {len(gone)}), but they are left out here: "
                            f"{next(iter(left_out_for(arch, fam['name'], cfg).values()))}.")
                    nc.why.append(text)
                    nc.coverage = " ".join(filter(None, [nc.coverage, text]))
            na.cases.append(nc)
        na.hvs = []
        for hv in sorted({h for c in na.cases for h in c.ctx["hv"]}):
            rh = [r for r in ra if hv in r["hv"]]
            nh = Node(2, f"{hv_name(cfg, arch, hv)} ({hv})", {"archetype": arch, "hv": [hv]}, rh)
            nh.kind, nh.short, nh.sub = "Heritage value", hv_name(cfg, arch, hv), hv
            nh.targets = [c for c in na.cases if hv in c.ctx["hv"]]
            describe(nh, cfg, "heritage", hv)
            nh.more = cfg["about"]["heritage_more"].get(country(arch), [])
            nh.why.append("Leads to the envelope " + "; ".join(c.title for c in nh.targets) + ".")
            nh.why += [c.coverage for c in nh.targets if c.coverage]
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
        nf.kind, nf.short, nf.sub = "System", fam["name"], " · ".join(filter(None, [fam.get("code"), fam.get("facade")]))
        explain_family(nf, cfg, fam, rf)
        attach_principles(nf, cfg)
        nf.table = rank(rf)
        parent.children.append(nf)


def add_not_simulated(case, rows, cfg):
    """Systems that are possible with this envelope but were not simulated with it ([[not_simulated]] in guide.toml):
    a box without options, so that missing results do not read as a missing possibility. rows: all of the archetype."""
    case.coverage = ""
    for x in cfg.get("not_simulated", []):
        if (x["archetype"], x["envelope"]) != (case.ctx["archetype"], case.ctx["envelope"]):
            continue
        done = " and ".join(f.short for f in case.children)
        case.coverage = ((f"D3.5 simulated only “{done}” with this envelope. The other systems are not excluded: they are "
                          if done else "D3.5 did not simulate this envelope for this archetype. The systems that suit it are ")
                         + f"shown with a dashed edge, with the results of {x['like']} as an indication."
                         + (f" {x['left_out']}" if "left_out" in x else ""))
        for fam in x["families"]:
            gone = left_out_for(x["archetype"], fam, cfg)
            if keep := [h for h in case.ctx["hv"] if h not in gone and len(case.ctx["hv"]) > 1 and gone.keys() & set(case.ctx["hv"])]:
                case.coverage += f" {fam} are shown only for {' and '.join(keep)}: {next(iter(gone.values()))} of the other heritage values."
        case.why.insert(0, case.coverage)
        for fam in (f for f in cfg["families"] if f["name"] in x["families"]):
            gone = left_out_for(x["archetype"], fam["name"], cfg)
            hvs = [h for h in case.ctx["hv"] if h not in gone]
            if not hvs:
                continue
            like = [r for r in rows if r["envelope"] == x["like"] and family_of(r["base"], cfg) == fam["name"]]
            pes = [r["pe"] for r in like if r["status"] == "ok"]
            n = Node(4, f"{fam['name']}: {cfg['archetypes'][x['archetype']]}, {case.title[0].lower()}{case.title[1:]}",
                     {**case.ctx, "hv": hvs, "family": fam["name"]}, [])
            n.kind, n.short = "System", fam["name"]
            n.proxy = dict(rows=rank(like), envelope=x["like"], note=x["compare"], mould=x["mould"], here=x["here"])
            only = f"only for {' and '.join(hvs)}" if len(hvs) < len(case.ctx["hv"]) else ""
            n.sub = " · ".join(filter(None, [fam.get("code"), fam["facade"], only]))
            n.like = f"with {x['like']}: {count_text(like, False)}"
            explain_family(n, cfg, fam, like)
            n.parts = [(f"{h}, as simulated with {x['like']}", items) for h, items in n.parts]
            n.why = ["Possible, but not simulated with this envelope in D3.5, so there are no results for it here.",
                     f"Indication, the same building {n.like}, {pe_range(pes)} ({nm(cfg, 'envelopes', x['like'], x['archetype']).lower()}).",
                     x["note"]]
            if only:
                n.why.insert(0, f"O{only[1:]}. Left out for " + " and ".join(h for h in case.ctx["hv"] if h in gone)
                             + f": {next(iter(gone.values()))}.")
            case.children.append(n)


# ------------------------------------------------------------------ output
def row_cells(r, cfg):
    concept = cfg["variant_help"].get(f"{r['archetype']} {r['concept']}") or cfg["concepts"].get(r["base"], r["base"])
    win = cfg.get("windows", {}).get(r["window"] or "", "")
    what = concept + (f"; {win}" if win else "")
    why = "; ".join(t for _, t in r["fails"]) or "–"
    ax = "≈" if r.get("approx") else ""
    return [named(r, cfg), what, cfg["controls"].get(r["control"], r["control"]), f"{ax}{r['co2']}",
            "–" if r["comfort"] is None else f"{ax}{r['comfort']}", fmt_rh(r, cfg), fmt_pe(r), fmt_f(r),
            r["mould"][2], why]


HEAD = ["Option", "Concept", "Control", "Time in CO₂ Category II [% of occupied hours]", "Thermal comfort [% of time]",
        "Humidity, 90th percentile [%]", "Primary energy use [kWh/(m²·year)]", "Junction f needed",
        "Mould", "Why not"]


def to_md(root, cfg):
    out = []

    def node(n, depth):
        out.append("#" * depth + " " + n.title)
        out.extend(["", n.text, ""] if n.text else [])
        out.extend(f"- **{k}**: {v}" for k, v in n.facts)
        if not n.like:
            out.append(f"- {result_line(n)}")
        out.extend(f"- {w}" for w in n.why)
        for head, items in n.parts:
            out.extend(["", f"**{head}**", ""] + [f"- **{k}**: {v.replace(chr(10), ' ')}" for k, v in items])
        out.extend(["", "**Where to find more**", ""] + [f"- {source(cfg, k)[0]}: {w}" + (f" ({u})" if (u := source(cfg, k)[1]) else "")
                                                         for k, w in n.more] + [""] if n.more else [])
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


def source(cfg, key):
    """Name and link (empty when not published yet) of a deliverable in [sources]."""
    return f"{key} {cfg['sources'][key]['title']}", cfg["sources"][key].get("url", "")


def prin_html(ps):
    return "".join(f'<div class="pr">{html.escape(t)} <small>({html.escape(s)})</small></div>' for t, s in ps)


COLW = [180, 230, 240, 520]                 # column widths (px): archetype, heritage value, envelope, system
GAP, ROW_H, VGAP = 70, 19, 14
BOX_H, ENV_H = 100, 162                      # archetype and heritage value; envelope
HEAD_H, OPEN_H = 133, 114                    # system box without its options; dashed system box without its principles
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
        if "ok" in st:
            return "ok" if any(r["status"] == "ok" and r["mould"][0] for r in rows) else "mould"
        return "none" if not st else "comfort" if "comfort" in st else "no"

    def dot(r, like=""):  # the symbol of an option: CO₂ and comfort, and within "ok" also mould
        return "mould" if r["status"] == "ok" and (like or not r["mould"][0]) else r["status"]

    def more_html(n):
        h = "<ul>"
        for k, where in n.more:
            t, url = source(cfg, k)
            h += "<li>" + (f'<a href="{e(url)}" target="_blank" rel="noopener">{e(t)}</a>' if url else f"<b>{e(t)}</b>") + f": {e(where)}</li>"
        return h + "</ul>"

    def principle_window(n, key, base, grp):
        """The information window of one airflow principle in a system box: how it works, its options, and the rest folded."""
        arch, like = n.ctx["archetype"], n.proxy["envelope"] if n.like else ""
        about = next((p for p in cfg["about"]["principles"] if base in p["codes"]), {})
        envn = nm(cfg, "envelopes", n.ctx["envelope"], arch)
        h = (f'<section class="detail" id="d{key[1:]}"><div class="k">{e(n.short)}</div><h2>{e(nm(cfg, "concepts", base, arch))} ({base})</h2>'
             f'<p class="hint">{e(cfg["archetypes"].get(arch, arch))}, {e(envn[:1].lower() + envn[1:])} ({e(n.ctx["envelope"])})</p>'
             f'<p class="about">{e(about.get("text", cfg["concepts"].get(base, base) + "."))}</p><dl>')
        here = {}  # what each variant does in this building
        for r in sorted(grp, key=lambda r: r["concept"]):
            if text := cfg["variant_help"].get(f"{arch} {r['concept']}"):
                here[pick(cfg["names"]["layouts"], arch, r["concept"], "")] = text
        facts = [("In this building", "<br>".join(f"<b>{e(k[:1].upper() + k[1:])}</b>: {e(v)}" if k else e(v) for k, v in here.items())),
                 ("Strong point", e(about.get("plus", {}).get(base, ""))), ("Point of attention", e(about.get("minus", {}).get(base, "")))]
        h += "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in facts if v) + "</dl>"
        ckey = f"b{key[1:]}"
        base_e = without_ventilation(arch, like or n.ctx["envelope"], cfg)
        energy = energy_text(grp) if not like else energy_text(grp).split(",")[0]  # † of another envelope says nothing here
        h += (f"<h3>Results{' with ' + e(like) + ', as an indication' if like else ''}</h3>"
              + (f'<p class="pr">Not simulated with this envelope. {e(n.why[-1])}</p>' if like else "")
              + f'<p><b data-sum="{ckey}">{e(count_text(grp, not like))}</b><br>'
              f'<span data-en="{ckey}">{e(energy)}</span>'
              + (f"; without ventilation system this building uses {e(base_e)}{' with ' + e(like) if like else ''}" if base_e else "") + "</p>"
              "<table><tr><th>Option</th>" + "".join(f'<th class="n">{t}</th>' for t in (
                  f"Energy{' with ' + e(like) if like else ''}<br>[kWh/<wbr>(m²·year)]", "CO₂ Cat. II<br>[% of time]",
                  "Comfort<br>[% of time]", "RH90<br>[%]", "f needed")) + "</tr>")
        marked = [m for m in MARKS if m == "f needed" or any(m in marks(r) for r in grp)]
        for i, r in enumerate(grp):  # the same order as the options in the box and in Compare
            ax = "≈" if r.get("approx") else ""
            why = "; ".join(t for _, t in r["fails"])
            h += (f'<tr data-k="{ckey}|{i}"><td><i class="dot {dot(r, like)}"></i>{e(short_name(r, grp, cfg))}{r.get("f_marks", "")} '
                  f'<small>{e(label(r, cfg))}{"<br>" + e(why) if why else ""}'
                  f'<span class="m">{"" if like or r["mould"][0] else e(r["mould"][1])}</span></small></td>'
                  + "".join(f'<td class="n">{e(v)}</td>' for v in (
                      fmt_pe(r), f"{ax}{r['co2']}", "–" if r["comfort"] is None else f"{ax}{r['comfort']}",
                      "–" if r["rh90"] is None else f"{r['rh90']}", fmt_f(r))) + "</tr>")
        h += "</table>" + "".join(f'<p class="hint small">{e(k)}: {e(MARKS[k])}</p>' for k in marked)
        h += "".join(f'<p class="hint small">{e(w)}</p>' for _, w in box_notes(grp))
        h += ("<details><summary>The control strategies</summary><ul>" + "".join(
              f"<li><b>{e(nm(cfg, 'controls', k))} ({k})</b>: {e(cfg['control_help'].get(k, cfg['controls'].get(k, k)))}.</li>"
              for k in sorted({r["control"] for r in grp})) + "</ul></details>")
        h += (f"<details><summary>About this system: {e(n.short[:1].lower() + n.short[1:])}</summary><p>{e(n.text)}</p><dl>"
              + "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in n.facts) + "</dl>" + prin_html(n.principles)
              + (more_html(n) if n.more else "") + "</details>")
        details.append(h + "</section>")

    def detail(n, nid):
        """The information window of a box: what it is, its results, the design principles, where to find more."""
        h = f'<section class="detail" id="d{nid}"><div class="k">{e(n.kind)}</div><h2>{e(n.title)}</h2>'
        h += f'<p class="about">{e(n.text)}</p>' if n.text else ""
        h += "<dl>" + "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in n.facts) + "</dl>" if n.facts else ""
        h += f"<h3>Results</h3><p><b>{e(result_line(n))}</b></p>"
        h += "<ul>" + "".join(f"<li>{e(w)}</li>" for w in n.why) + "</ul>" if n.why else ""
        h += "<h3>Design principles</h3>" + prin_html(n.principles) if n.principles else ""
        h += "<h3>Where to find more</h3>" + more_html(n) if n.more else ""
        details.append(h + "</section>")

    def place(n, col, y, h, attrs):
        nid = next(ids)
        n.box = (nid, col, y, h)
        if not n.table and not n.like:
            detail(n, nid)
        own = " ".join(f"b{c.box[0]}" for c in n.children if not c.like)  # an envelope sums up its simulated systems
        base_e = without_ventilation(n.ctx["archetype"], n.ctx["envelope"], cfg) if col == 2 else ""
        head = (f'<div class="k">{e(n.kind)}</div><div class="t">{e(n.short)}</div>'
                + (f'<div class="s">{e(n.sub)}</div>' if n.sub else ""))
        if n.like:
            like = n.proxy["envelope"]
            envn = nm(cfg, "envelopes", like, n.ctx["archetype"])
            head += (f'<div class="b">possible, not simulated here; results with {e(like)} ({e(envn[:1].lower() + envn[1:])}):</div>'
                     f'<div class="b" data-sum="b{nid}">{e(count_text(n.proxy["rows"], False))}</div><div class="b">here: {e(n.proxy["here"])}</div>')
        elif col == 3:
            head += (f'<div class="b" data-sum="b{nid}">{e(count_text(n.rows))}</div>'
                     f'<div class="b" data-en="b{nid}">{e(energy_text(n.rows))}</div>')
        elif col == 2:
            head += (f'<div class="b" data-sum="{own}">{e(count_text(n.rows))}</div>' if n.rows else
                     '<div class="b">not simulated, see the dashed systems</div>')
            head += f'<div class="b">without ventilation system: {e(base_e)}</div>' if base_e else ""
        a = "".join(f' data-{k}="{e(v)}"' for k, v in attrs.items())
        a += f' data-col="{col}"'
        style = f'left:{x_of(col)}px;top:{y:.0f}px;width:{COLW[col]}px;height:{h:.0f}px'
        if not n.table and not n.like:
            boxes.append(f'<a class="node {status(n.rows) if col == 2 else "plain"}" id="b{nid}" href="#d{nid}"{a} style="{style}">{head}</a>')
            return
        # system box: a block (buttons cannot sit inside a link) whose header links to the explanation
        envn, q50 = nm(cfg, "envelopes", n.ctx["envelope"], n.ctx["archetype"]), n.ctx["q50"] and f", q50{n.ctx['q50']}"
        common = dict(case=f"{cfg['archetypes'].get(n.ctx['archetype'], '')}, {envn[:1].lower()}{envn[1:]}{q50}",
                      case_code=f"{n.ctx['archetype']} {n.ctx['envelope']}{q50}",
                      remarks=remarks(n.ctx["archetype"], n.ctx["envelope"], cfg),
                      base=cfg.get("baseline_energy", {}).get(f"{n.ctx['archetype']} {n.proxy['envelope'] if n.like else n.ctx['envelope']}"),
                      limits=dict(co2=cfg["criteria"]["co2_min"], rh90=cfg["criteria"]["rh90_good"],
                                  comfort=comfort_limit(n.ctx["archetype"], n.ctx["envelope"], cfg)))

        def opts(rows):
            return [dict(name=name(r, cfg), concept=concept_name(r, cfg), code=label(r, cfg),
                         st=r["status"], co2=r["co2"], comfort=r["comfort"], rh90=r["rh90"], pe=r["pe"],
                         lower=r["pe_lower"], vent=r.get("pe_vent", False), approx=r.get("approx", False),
                         ctrl=r["control"], control=nm(cfg, "controls", r["control"]), variant=variant(r, cfg),
                         win=nm(cfg, "windows", r["window"]) if r["window"] else "",
                         chelp=cfg["control_short"].get(r["control"], ""),
                         vhelp=cfg["variant_help"].get(f"{r['archetype']} {r['concept']}") or cfg["concepts"].get(r["base"], ""),
                         rhhigh=r["rh90"] is not None and r["rh90"] > cfg["criteria"]["rh90_high"],
                         f=r["f1"], fgt=r.get("f1_gt", False), notes=notes(r, cfg, "warning"),
                         mould=[False, *n.proxy["mould"]] if n.like and not fixed(r, cfg) else r["mould"], fixed=bool(fixed(r, cfg)),
                         hv=hv_tokens(r["archetype"], n.ctx["hv"] if n.like else r["hv"]).split(),
                         why="; ".join(t for _, t in r["fails"]))
                    for r in rows]

        def button(key, small):
            return (f'<button type="button" class="cmp{" sm" if small else ""}" data-box="{key}" '
                    f'aria-pressed="false">+ compare</button>')

        def group(base, grp, text):  # one airflow principle: its name opens its window, and it can be compared on its own
            key = f"b{nid}-{base}"
            principle_window(n, key, base, grp)
            compare[key] = dict(name=nm(cfg, "concepts", base, n.ctx["archetype"]), sys=n.short, opts=opts(grp), **common)
            return (f'<div class="g" data-p="#d{key[1:]}" title="{e(cfg["concepts"].get(base, base))}"><a class="l" href="#d{key[1:]}">'
                    f'{e(nm(cfg, "concepts", base, n.ctx["archetype"]))}</a><span class="gn" data-gn="{key}">{text}</span>{button(key, True)}</div>')

        if n.like:  # not simulated with this envelope: comparable with the results of another one, marked as such
            common |= dict(proxy=n.proxy["envelope"], proxy_note=n.proxy["note"])
            compare[f"b{nid}"] = dict(name=n.short, sys="", opts=opts(n.proxy["rows"]), **common)
            inner = "".join(group(base, grp, f"{sum(r['status'] == 'ok' for r in grp)} of {len(grp)} with {n.proxy['envelope']}")
                            for base, grp in by_principle(n.proxy["rows"]))
            boxes.append(f'<div class="node open" id="b{nid}"{a} style="{style}">'
                         f'<div class="hd">{head}</div>{button(f"b{nid}", False)}{inner}</div>')
            return
        compare[f"b{nid}"] = dict(name=n.short, sys="", opts=opts(n.table), **common)
        inner = (f'<div class="hd">{head}</div>{button(f"b{nid}", False)}'
                 '<div class="oh"><span class="l">Option</span><span class="c" title="code in D3.5">code</span>'
                 f'<span class="f" title="{e(MARKS["f needed"])}">f needed</span>'
                 '<span class="pe" title="primary energy use [kWh/(m²·year)]">energy</span></div>')
        for base, grp in by_principle(n.table):  # one heading per airflow principle, each comparable on its own
            inner += group(base, grp, f"{sum(r['status'] == 'ok' for r in grp)} of {len(grp)} meet CO₂ and comfort")
            inner += "".join(
                f'<div class="o" data-k="b{nid}-{base}|{i}" '
                f'title="{e(chr(10).join([named(r, cfg)] + [f"{k}: {MARKS[k]}" for k in marks(r)] + [r["mould"][2]]))}">'
                f'<i class="dot {dot(r)}"></i><span class="l">{e(short_name(r, grp, cfg))}{r.get("f_marks", "")}</span>'
                f'{"<span class=fc>fails comfort</span>" if r["status"] == "comfort" else ""}<span class="c">{e(label(r, cfg))}</span>'
                f'<span class="f">{fmt_f(r)}</span><span class="pe">{e(fmt_pe(r))}</span></div>' for i, r in enumerate(grp) if r["status"] != "no")
        rej = sum(r["status"] == "no" for r in n.table)
        inner += (f'<div class="more">{f"+ {rej} rejected (see the window of the principle) · " if rej else ""}'
                  f'energy: primary energy use [kWh/(m²·year)]</div>')
        inner += "".join(f'<div class="{k}">{e(w)}</div>' for k, w in box_notes(n.table))
        boxes.append(f'<div class="node {status(n.rows)} sys" id="b{nid}"{a} style="{style}">'
                     f'{inner}</div>')

    def box_notes(table):  # one line per footnote mark of the options in a system box, and per remark of the case
        return ([("warn", w) for w in sorted({w for r in table for w in notes(r, cfg, "warning")})]
                + [("warn" if x.get("warn") else "info", x["short"]) for x in remarks(table[0]["archetype"], table[0]["envelope"], cfg)])

    def mid(n):
        return n.box[2] + n.box[3] / 2

    def line(a, b):
        x1, x2 = x_of(a.box[1]) + COLW[a.box[1]], x_of(b.box[1])
        y1, y2, xm = mid(a), mid(b), (x1 + x2) / 2
        edges.append(f'<path{"" if b.rows else " class=open"} data-a="b{a.box[0]}" data-b="b{b.box[0]}" '
                     f'd="M{x1} {y1:.0f} C{xm:.0f} {y1:.0f},{xm:.0f} {y2:.0f},{x2} {y2:.0f}"/>')

    def bands(cases):
        return " ".join(f"b{c.band}" for c in cases if c.band is not None)

    y0 = 0  # layout() in guide_template.html places the boxes in the same way after filtering
    for na in root.children:
        arch = na.ctx["archetype"]
        y = y0
        for nc in na.cases:  # systems first: the tallest column sets the height
            top = y
            for nf in nc.children:
                h = (HEAD_H + ROW_H * (sum(r["status"] != "no" for r in nf.table) + len(box_notes(nf.table)))
                     + GROUP_H * len(by_principle(nf.table))) if nf.table else (
                         OPEN_H + GROUP_H * len(by_principle(nf.proxy["rows"])))
                hvs = sorted({v for r in nf.rows for v in r["hv"]}) or nf.ctx["hv"]  # a system can suit fewer heritage values than its envelope
                place(nf, 3, y, h, {"arch": arch, "hv": hv_tokens(arch, hvs), "band": bands([nc]),
                                    "fam": nf.ctx["family"]})
                y += h + VGAP
            place(nc, 2, (top + y - VGAP) / 2 - ENV_H / 2, ENV_H,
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
            '</option></select></label><label>f-value of your weakest junction, against mould <input id="fj" type="number" min="0" max="1" '
            'step="0.01" placeholder="e.g. 0.55"></label></div>'
            '<div class="row"><b>Possible in the building</b><span id="ff">' + " ".join(
                f'<label><input type="checkbox" checked value="{e(f["name"])}"> {e(f["name"])}</label>'
                for f in cfg["families"]) + "</span></div>")


INTRO = ("Read from left to right: your building, its heritage value, the envelope, then the ventilation systems that fit. "
         "Click a box or an airflow principle for the explanation.")


def data_uri(name, kind):
    return f"data:{kind};base64,{base64.b64encode((HERE / 'assets' / name).read_bytes()).decode()}"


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
        "__POPPINS__": data_uri("poppins.woff2", "font/woff2"),
        "__NUNITO__": data_uri("nunitosans.woff2", "font/woff2"),
        "__LOGO__": data_uri("heritace-logo.png", "image/png"),
        "__EMBLEM__": data_uri("eu-funded.png", "image/png"),
        "__FUNDING__": e(cfg["funding"]),
        "__INTRO__": e(INTRO),
        "__WARNINGS__": "".join(f'<div class="pr">⚠ {e(w)}</div>' for w in warnings),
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
                    "reasons", "left_out"])
        for r in rows:
            w.writerow([r["num"], r["archetype"], r["envelope"], " ".join(r["hv"]), family_of(r["base"], cfg),
                        r["concept"], r["window"] or "", r["control"], r["co2"], r["comfort"], r["rh90"], r["pe"],
                        r["pe_lower"], r["f1"], r.get("f1_gt", False), r["f3"], r["dagger"], r["junction_f"],
                        r["mould_safe"], r["status"],
                        "; ".join(t for _, t in r["fails"]), r["left_out"]])


def advise(rows, cfg, a):
    hv = "HV" + a.hv.replace("HV", "")
    sel = [r for r in rows if r["archetype"] == a.archetype and hv in r["hv"]
           and family_of(r["base"], cfg) not in (a.exclude or [])]
    print(f"\nCase: {a.archetype} ({cfg['archetypes'].get(a.archetype, '?')}), {hv} "
          f"({hv_name(cfg, a.archetype, hv)})" + (f", excluded: {', '.join(a.exclude)}" if a.exclude else ""))
    for x in cfg.get("not_simulated", []):
        if x["archetype"] == a.archetype and hv in x.get("hv", []):
            print(f"Envelope {x['envelope']} was not simulated for this archetype. Possible, with {x['like']} as an indication: "
                  + ", ".join(f for f in x["families"] if f not in (a.exclude or [])))
            return
    if not sel:
        print("No simulated combination matches this case. Closest data: other heritage values of this archetype.")
        return
    for env in sorted({r["envelope"] for r in sel}):
        print(f"\nEnvelope {env}: {pick(cfg['envelopes'], a.archetype, env, '')}")
        for x in cfg.get("not_simulated", []):
            if (x["archetype"], x["envelope"]) == (a.archetype, env):
                print("  Possible but not simulated with this envelope: "
                      + ", ".join(f for f in x["families"] if f not in (a.exclude or [])
                                  and hv not in left_out_for(a.archetype, f, cfg)))
        for i, r in enumerate(rank([r for r in sel if r["envelope"] == env]), 1):
            why = "; ".join(t for _, t in r["fails"])
            print(f"  {i:2d}. {label(r, cfg):18s} {family_of(r['base'], cfg):24s} PE {fmt_pe(r):>6s} "
                  f"[{STATUS[r['status']]}] {r['mould'][2]}" + (f" – {why}" if why else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--matrix", default=HERE / "selection_matrix.tsv", type=Path)
    ap.add_argument("--docx", type=Path, help="read Table B.5 from the Word deliverable instead of the TSV")
    ap.add_argument("--write-tsv", action="store_true",
                    help="with --docx: also write the table to --matrix (selection_matrix.tsv), so the repository "
                         "holds the matrix the guide was built from")
    ap.add_argument("--config", default=HERE / "guide.toml", type=Path)
    ap.add_argument("--out", default=HERE / "out", type=Path)
    ap.add_argument("--archetype"), ap.add_argument("--hv")
    ap.add_argument("--junction-f", type=float, help="f-value of your critical junction (class 1); D3.5 Annex E gives the airflow a room needs per f-value")
    ap.add_argument("--exclude", nargs="*", help='system families that are not possible, e.g. "Central ventilation with heat recovery"')
    a = ap.parse_args()
    cfg = tomllib.loads(a.config.read_text(encoding="utf-8"))
    table = read_docx(a.docx) if a.docx else read_tsv(a.matrix)
    rows = parse(table)
    if a.write_tsv:
        if not a.docx:
            sys.exit("--write-tsv needs --docx")
        with open(a.matrix, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, delimiter="\t", lineterminator="\n").writerows(table)
        print(f"{len(table) - 1} rows from {a.docx.name} -> {a.matrix}")
    rows = complete(rows, cfg)
    leave_out(rows, cfg)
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
