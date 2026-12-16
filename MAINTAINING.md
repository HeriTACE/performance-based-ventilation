# Maintaining the tool

How the page is built from the selection matrix, how to update it when results change, and how it is published.
For what the page shows and how to use it, see [README.md](README.md).

## Files

| File | What it is |
|---|---|
| `selection_matrix.tsv` | The matrix (D3.5 Table B.5), tab-separated. Refresh it from Word with `--docx ... --write-tsv` (see Updating the results) or paste rows in; markers `*`, `>`, `†`, `‡`, `≈` and `(≤ 0.20)` are read as they are, and an empty cell or `[ ]` means not yet available. Several HV codes in one cell: `2; 3.1; 3.2` or `2 / 3`. |
| `guide.toml` | Title and status banner, the criteria and exceptions per case, code labels, readable names, heritage values per country, how the control strategies work, airtightness, the funding statement, system families, the descriptions in the information windows (`[about.*]`, with their sources in `[sources]`) and the hand-written principles. Each principle is shown at the most specific box it matches and keeps its source. |
| `build_guide.py` | The script, Python 3.11+, standard library only. It also computes the layout of the graph. |
| `guide_template.html` | Page layout (CSS and a small script); `build_guide.py` writes the boxes, lines and explanations as plain HTML into it. Restyle here. Without JavaScript (file previews, Word) the graph still shows, with the explanations listed below it; in a browser, clicking a box opens them in a drawer and the inputs at the top work. |
| `assets/` | HeriTACE logo and EU emblem (original images from D7.2, not modified) and the web fonts Poppins and Nunito Sans with their licences. The build embeds them in the page, so it works offline. |
| `tools/` | Helpers for updates: `docx_text.py` (the deliverable as plain text, to read notes and code tables), `xlsx_dump.py` (search a workbook, e.g. for the airtightness behind n50), `zenodo_record.py` (the DOIs of every archived version), `brand_assets.py` (makes `assets/` from the D7.2 file). |
| `out/` | Generated: `guide.html` (the page), `guide.md` (same content as text), `scored_matrix.csv` (every row with its status and reasons). Keep it committed, so an archived release holds a ready-to-use page. |
| `LICENSE`, `CITATION.cff`, `.zenodo.json` | Licence (CC BY 4.0), citation and Zenodo metadata (authors, keywords, licence). |
| `.github/workflows/pages.yml` | Builds the page and publishes it on GitHub Pages on every push to `main`. |

## Run

```
python build_guide.py
python build_guide.py --docx "D3.5.docx" --write-tsv  # read Table B.5 from Word and store it in selection_matrix.tsv
python build_guide.py --archetype BE-A1 --hv 3.3 --junction-f 0.61 --exclude "Mechanical exhaust with trickle vents"
```

The last line also prints the ranked options for one case: the designer's archetype and heritage value,
optionally the f-value of their critical junction and the system families that are impossible in their building.

## How the script judges a row

The script first rounds every result to a whole number, halves up (`whole()`), also when the matrix holds decimals; the
page shows the same whole numbers. The critical f keeps two decimals (rounded up in D3.5) and q50 one.

- **meets CO₂ and comfort**: CO₂ Cat. II ≥ `co2_min` and comfort ≥ `comfort_min` (`[criteria]` in `guide.toml`, the same
  for every case). RH90 is reported, not used to exclude.
- **fails comfort only**: acceptable IAQ, but the existing radiators are too small.
- **rejected**: CO₂ not met.
- **mould**, next to these: `mould()` in `build_guide.py`. Not mould-safe when the row has a † or a critical f above 1.00,
  or when its footnote mark has `unsafe` in `[f_notes]` (Estonia: the bathroom). With the f-value of the reader's
  weakest junction, that is compared with the critical f. A dashed box gets its verdict from `mould` in `[[not_simulated]]`.

The page applies the same rules in the browser when the reader fills something in: `mould()`, `summary()` and `layout()` in
`guide_template.html` mirror `mould()`, `count_text()` with `energy_text()`, and the placement in `to_html()`. Change both
sides together; without any choice, the script must give exactly the text and positions of the static page.

A case with `comfort_checked = false` in `[criteria.cases."<archetype> <envelope>"]` is not checked on comfort; its
`note` says why. `remarks` there hold what every reader of the case must know, such as a zone that is not counted: they
show in the boxes, windows and Compare. `[baseline_energy]` gives the energy use without ventilation system. Archetypes in `energy_relative` get the mark ‡ on their energy. Rows without an envelope scenario get the envelope `as built`. Heritage names
come from `[heritage_by_country.<country>]`, falling back to `[heritage]`. Within a system, options are ranked by
status, then by energy; a tie goes to the mould-safe option, then to the lowest critical f (`rank()`). The script warns when the `*` marker in the matrix disagrees with the comfort
limit.

## Updating the results

1. Update Table B.5 in the deliverable. Copy the Word file first if it is open (Word locks it), then:
   `python build_guide.py --docx copy.docx --write-tsv`. This stores the table in `selection_matrix.tsv` and
   rebuilds `out/`. Check `git diff selection_matrix.tsv`: only the rows you changed should differ.
   The table should hold whole numbers rounded from the original results: rounding a value that was already rounded
   can be one off (98.46 → 98.5 → 99).
2. Read the warnings it prints. When a criterion does not apply to a new case, or its energy is not the total
   primary energy, say so in `[criteria]` of `guide.toml`. Check the counts in the README table and the principles
   against the new results.
3. New codes (an archetype, heritage value, envelope, concept V16, control C6 ...) need a name in `guide.toml`:
   `[archetypes]`, `[heritage_by_country.<country>]`, `[envelopes]` and `[names.envelopes]`, `[concepts]` and
   `[names.concepts]`, `[controls]` and `[names.controls]`, and the concept in a `[[families]]` list. Use
   `python tools/docx_text.py copy.docx d35.txt` to read the code tables and notes of Annex B. New findings go in
   as `[[principle]]` entries with their source.
4. q50 of a new envelope: q50 = V50 / A, with V50 from the airtightness sheet of the building's workbook
   (`python tools/xlsx_dump.py workbook.xlsx "V50"` finds it) and A the area of outer walls, roofs, doors and windows
   (no party walls, no surfaces in contact with the ground). The matrix column must be q50: a Word table that still has
   n50 is refused and leaves `selection_matrix.tsv` as it is. n50 goes in `[n50]` as extra information. An archetype in
   `[q50_unconfirmed]` gets no airtightness band; remove it once the partners confirm the area.
5. Critical f-values come with the full result files of a case; until then leave the cell empty or `[ ]`. A value
   above 1, written `> 1.00`, means no junction reaches it: the script shows it as not mould-safe whatever the
   junction f. Explain such a case (which room, why) in a `[[principle]]`, as for EE-A1 (note ᵃ).
6. For a new concept or variant, add its name to `[names.concepts]` or, with a suffix such as V1.2, `[names.layouts]`,
   and its one-line description to `[variant_help]`. Use the names of D3.5 Section 7.2, not "variant 2".
7. When a system is possible with an envelope but was not simulated with it, list it in `[[not_simulated]]`, so the page
   shows it as a dashed box; remove it there once the matrix has its results. An envelope without any results, such as RB2
   for BE-A1 (HV3.2), also needs `hv` there. The build warns when such a heritage value still has results in the matrix.
   `[[left_out]]` lists systems that the page does not offer for a heritage value, even when they were simulated (now:
   decentralised units for the Belgian HV2, HV3.2 and HV3.3). Their results stay in the matrix and in `scored_matrix.csv`.
8. Give a new airflow principle a text, and where useful a strong point (`plus`) and point of attention (`minus`) per code,
   in `[[about.principles]]`: it has its own window. Describe every new archetype, heritage value (per country), envelope and system in `[about.*]`: a short text, facts
   and where to find more. The build prints `no description` for a box without one. Follow D3.5 where deliverables differ.
9. Open `out/guide.html` in a browser and check the new boxes, then commit and push: the live page rebuilds.
10. When the guide is final, remove `status` and `status_text` from `guide.toml` (the "In development" banner).

### Adding the Italian cases

Prepared in `guide.toml`: the Palazzetto (IT-A1), heritage values HV1 to HV3, the envelope RB1 (`BS1_RB` in the matrix is
read as RB1) and the five systems. The names of V1.1 and V1.2 (one unit for the building, one per apartment) are
proposed codes.

- The same code can mean something else per country: in `[envelopes]`, `[names.*]` and `[about.*]` a key
  `"<archetype> <code>"` or `"<country> <code>"` goes before `"<code>"`.
- An envelope simulated with several airtightness levels gets one box per q50. Then give each its n50 as
  `"IT-A1 RB1 <q50>"` in `[n50]`.
- Rows without CO₂, comfort or energy are left out with a message, so a partly filled table can be used.
- To decide with the partners: whether comfort is checked (`comfort_checked`), whether the energy is the total primary
  energy (`energy_relative`), and the code of the exhaust system, which has no trickle vents (V2 puts it in that family).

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

## Visual identity

The page follows D7.2 and the D3.5 figures: palette as CSS variables at the top of `guide_template.html`, one colour per
control strategy (`--c1` to `--c5`), filled / open / grey for the status, marker shape for the variant. The licensed
HeriTACE fonts (Ginóra Sans, Avenir Next LT Pro) are not used; Poppins and Nunito Sans are their open fallbacks. D7.2 asks
that the logo is not modified and that the EU emblem is at least as prominent as other logos.

## To refine

- Principles marked "to be refined" in `guide.toml`, notably how each HV scenario maps to an envelope scenario.
- The airtightness band limit (q50 = 9 m³/(h·m²)) lies between simulated values; move it in `guide.toml` when more cases exist.
