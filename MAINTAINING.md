# Maintaining the tool

How the page is built from the selection matrix, how to update it when results change, and how it is published.
For what the page shows and how to use it, see [README.md](README.md).

## Files

| File | What it is |
|---|---|
| `selection_matrix.tsv` | The matrix (D3.5 Table 4.5), tab-separated. Refresh it from Word with `--docx ... --write-tsv` (see Updating the results) or paste rows in; markers `*`, `>`, `†`, `‡`, `≈` and `(≤ 0.20)` are read as they are, and an empty cell or `[ ]` means not yet available. Several HV codes in one cell: `2; 3.1; 3.2` or `2 / 3`. |
| `guide.toml` | Title and status banner, limits per case (baseline comfort and RH90), code labels, readable names, heritage values per country, airtightness bands, system families and the hand-written principles. Each principle is shown at the most specific box it matches and keeps its source. |
| `build_guide.py` | The script, Python 3.11+, standard library only. It also computes the layout of the graph. |
| `guide_template.html` | Page layout (CSS and a small script); `build_guide.py` writes the boxes, lines and explanations as plain HTML into it. Restyle here. Without JavaScript (file previews, Word) the graph still shows, with the explanations listed below it; in a browser, clicking a box opens them in a drawer and the inputs at the top work. |
| `tools/` | Helpers for updates: `docx_text.py` (the deliverable as plain text, to read notes and code tables), `xlsx_dump.py` (search a workbook, e.g. for the airtightness behind n50), `zenodo_record.py` (the DOIs of every archived version). |
| `out/` | Generated: `guide.html` (the page), `guide.md` (same content as text), `scored_matrix.csv` (every row with its status and reasons). Keep it committed, so an archived release holds a ready-to-use page. |
| `LICENSE`, `CITATION.cff`, `.zenodo.json` | Licence (CC BY 4.0), citation and Zenodo metadata (authors, keywords, licence). |
| `.github/workflows/pages.yml` | Builds the page and publishes it on GitHub Pages on every push to `main`. |

## Run

```
python build_guide.py
python build_guide.py --docx "D3.5.docx" --write-tsv  # read Table 4.5 from Word and store it in selection_matrix.tsv
python build_guide.py --archetype BE-A1 --hv 3.3 --junction-f 0.61 --exclude "Mechanical extract with trickle vents"
```

The last line also prints the ranked options for one case: the designer's archetype and heritage value,
optionally the f-value of their critical junction and the system families that are impossible in their building.

## How the script judges a row

- **meets all criteria**: CO₂ Cat. II ≥ `co2_min`, comfort ≥ `comfort_min`, RH90 ≤ `rh90_max` of its case
  (`[criteria.baseline."<archetype> <envelope>"]` in `guide.toml`).
- **fails comfort only**: acceptable IAQ, but the existing radiators are too small.
- **rejected**: CO₂ or RH90 not met.

A case without `comfort_min` or `rh90_max` is not checked on that criterion; its `note` says why. Values that are
not yet available are not checked. Rows without an envelope scenario get the envelope `as built`. Heritage names
come from `[heritage_by_country.<country>]`, falling back to `[heritage]`. Within a system, options are ranked by
status, then by energy. The script warns when the `*` marker in the matrix disagrees with the limits in
`guide.toml`, and when a case has no limits at all.

## Updating the results

1. Update Table 4.5 in the deliverable. Copy the Word file first if it is open (Word locks it), then:
   `python build_guide.py --docx copy.docx --write-tsv`. This stores the table in `selection_matrix.tsv` and
   rebuilds `out/`. Check `git diff selection_matrix.tsv`: only the rows you changed should differ.
2. Read the warnings it prints. A new case needs a `[criteria.baseline."<archetype> <envelope>"]` entry in
   `guide.toml` (its comfort and RH90 limits, or a `note` when a criterion does not apply).
3. New codes (an archetype, heritage value, envelope, concept V16, control C6 ...) need a name in `guide.toml`:
   `[archetypes]`, `[heritage_by_country.<country>]`, `[envelopes]` and `[names.envelopes]`, `[concepts]` and
   `[names.concepts]`, `[controls]` and `[names.controls]`, and the concept in a `[[families]]` list. Use
   `python tools/docx_text.py copy.docx d35.txt` to read the code tables and notes of Annex B. New findings go in
   as `[[principle]]` entries with their source.
4. n50 of a new envelope: n50 = V50 / V, with V50 from the airtightness sheet of the building's workbook
   (`python tools/xlsx_dump.py workbook.xlsx "V50"` finds it) and V the heated volume of the simulation model.
   When a country's results give another measure (Estonia: qE50, leakage per envelope area), enter it as it is and
   add an `[airtightness_measure."<archetype>"]` entry with its name, unit and a note; it then gets no band.
5. Critical f-values come with the full result files of a case; until then leave the cell empty or `[ ]`. A value
   above 1, written `> 1.00`, means no junction reaches it: the script shows it as not mould-safe whatever the
   junction f. Explain such a case (which room, why) in a `[[principle]]`, as for EE-A1 (note ᵃ).
6. Open `out/guide.html` in a browser and check the new boxes, then commit and push: the live page rebuilds.
7. When the guide is final, remove `status` and `status_text` from `guide.toml` (the "In development" banner).

## Publishing (GitHub Pages and Zenodo)

1. Before a release: complete the metadata (authors and ORCIDs in `CITATION.cff` and `.zenodo.json`; funding,
   if the project has a grant number Zenodo knows) and raise `version` in `CITATION.cff`.
2. Repository: https://github.com/HeriTACE/performance-based-ventilation (public since 2026-12-03).
3. Live page: https://heritace.github.io/performance-based-ventilation/ (Settings > Pages > Source: GitHub
   Actions).
4. Zenodo archives every GitHub release through the GitHub integration (switched on for this repository). If the
   repository is not listed in Zenodo, an owner of the HeriTACE organisation grants Zenodo access (GitHub >
   Settings > Applications > Authorized OAuth Apps > Zenodo > Grant for HeriTACE). Use only this route: a manual
   upload on zenodo.org next to it would create a second record with another DOI. Records on zenodo.org are
   permanent (files cannot be removed).
5. Create a GitHub release, e.g. tag `v1.0.0`, "D3.5 submission". Zenodo assigns a version DOI; the concept DOI
   10.5281/zenodo.24784903 stays the same. `python tools/zenodo_record.py` lists the DOIs once Zenodo has
   archived the release. Cite the version DOI of v1.0.0 in D3.5 itself, the concept DOI elsewhere.

## To refine

- Principles marked "to be refined" in `guide.toml`, notably how each HV scenario maps to an envelope scenario.
- The airtightness band limit (3 h⁻¹) lies between simulated values; move it in `guide.toml` when more cases exist.
