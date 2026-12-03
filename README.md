# Performance-based ventilation for heritage buildings: selection and comparison tool

heriTACE, deliverable D3.5.

**Use it:** online at https://heritace.github.io/performance-based-ventilation/, or open `out/guide.html` in a web browser (Edge, Chrome, Firefox, Safari). It works offline and needs no
installation. Previews inside other programs (file previews, some chat or document viewers) show the guide but do
not run its script, so the inputs, the explanation drawer and the Compare tab only work in a browser.

Turns the D3.5 selection matrix into a graph a designer can walk from left to right:
archetype → heritage value → envelope and airtightness (n50) → system family with its ranked options.

- **Forks** are only the questions that change which simulation applies: archetype, heritage value and the
  envelope it leads to. Heritage values that lead to the same envelope each get a box, with crossing lines into
  one envelope box. The n50 of each envelope is shown with its band, so the systems behind a low and a high n50
  can be compared: what effort in airtightness means for ventilation.
- **Constraints** that only qualify an option are not forks: whether it needs extra emitter capacity (amber) and
  the junction f it needs to be mould-safe (f ≥ x on every option). The designer sets them at the top of the page
  (heat emitters, f of the worst junction, possible systems); options that do not fit fade, and each system box
  counts what still fits.
- **Airflow principles inside each system.** A system box groups its options under their airflow principle
  (conventional, hall supply, cascade, active overflow ...), best principle first; under a heading the options
  differ only in control, variant and windows. The system's explanation has one summary line per principle.
- **Names first, codes second.** Boxes and tables lead with readable names (`[names.*]` in `guide.toml`, the
  archetype, heritage and family names); the D3.5 codes (BE-A1, HV3.3, RB3, V1.1 + C4) follow in grey.
- **Compare tab.** "+ compare" on a system box, or on one airflow principle inside it (up to five selections in
  all), adds it to the Compare tab: one strip chart per measure (primary energy, time in CO₂ Category II,
  thermal comfort, humidity, junction f needed), a row per selection, a dot per option. Each row shows the limit of its own case; filled dots fit the constraints set at the
  top, open dots do not. A summary table and a table of all values follow the charts.

| File | What it is |
|---|---|
| `selection_matrix.tsv` | The matrix (Table 4.5), tab-separated. Refresh it from Word with `--docx ... --write-tsv` (see Updating the results) or paste rows in; markers `*`, `>`, `†`, `‡`, `≈` and `(≤ 0.20)` are read as they are, and an empty cell or `[ ]` means not yet available. Several HV codes in one cell: `2; 3.1; 3.2` or `2 / 3`. |
| `guide.toml` | Limits per case (baseline comfort and RH90), code labels, readable names, airtightness bands, system families and the hand-written principles. Each principle is shown at the most specific box it matches and keeps its source. |
| `build_guide.py` | The script, Python 3.11+, standard library only. It also computes the layout of the graph. |
| `guide_template.html` | Page layout (CSS and a small script); `build_guide.py` writes the boxes, lines and explanations as plain HTML into it. Restyle here. Without JavaScript (file previews, Word) the graph still shows, with the explanations listed below it; in a browser, clicking a box opens them in a drawer and the inputs at the top work. |
| `LICENSE` | Creative Commons Attribution 4.0 International (CC BY 4.0), for the whole repository. |
| `CITATION.cff`, `.zenodo.json` | Citation and Zenodo metadata (authors, keywords, licence). |
| `.github/workflows/pages.yml` | Builds the guide and publishes it on GitHub Pages. |
| `tools/` | Helpers for updates: `docx_text.py` (the deliverable as plain text, to read notes and code tables), `xlsx_dump.py` (search a workbook, e.g. for the airtightness behind n50), `zenodo_record.py` (the DOIs of every archived version). |
| `out/` | Generated: `guide.html` (the graph), `guide.md` (same content as text), `scored_matrix.csv` (every row with its status and reasons). |

## Run

```
python build_guide.py
python build_guide.py --docx "D3.5.docx" --write-tsv  # read Table 4.5 from Word and store it in selection_matrix.tsv
python build_guide.py --archetype BE-A1 --hv 3.3 --junction-f 0.61 --exclude "Mechanical extract with trickle vents"
```

The last line also prints the ranked options for one case: the designer's archetype and heritage value,
optionally the f-value of their critical junction and the system families that are impossible in their building.

## How a row is classified

- **meets all criteria**: CO₂ Cat. II ≥ 95 %, comfort ≥ baseline, RH90 ≤ baseline (limits in `guide.toml`).
- **fails comfort only**: acceptable IAQ, but the existing radiators are too small; acceptable with extra emitter
  capacity, PE is then a lower bound (D3.8).
- **rejected**: CO₂ or RH90 not met; counted in the system box, listed in its explanation.

Not yet available values (empty cells or `[ ]`) are not checked: an option without a critical f shows "–" and
"mould safety not yet assessed", and the junction-f input does not fade it. A case without `comfort_min` or `rh90_max`
in `guide.toml` (the Estonian case: ideal heaters, RH90 pending) is not checked on that criterion; its `note` says
why. ‡ marks ventilation energy relative to the original state (Estonia), not total primary energy. Heritage
values are named per country (`[heritage_by_country]`): HV2 in Estonia is another scenario than HV2 in Belgium.
Where the matrix gives the heritage value per concept, the heritage filter fades the options it does not allow.

Within a system, options are ranked by status, then by primary energy. Mould: f ≥ x is the critical f (class 1,
worst zone); † marks a row where, with the existing junctions, another zone is not mould-safe. The script warns
when the `*` marker in the matrix disagrees with the limits in `guide.toml`.

## To refine

- Principles marked "to be refined" in `guide.toml`, notably how each HV scenario maps to an envelope scenario.
- The airtightness band limit (3 h⁻¹) lies between simulated values; move it in `guide.toml` when more cases exist.
- New archetypes or envelope scenarios need a `[criteria.baseline."<archetype> <envelope>"]` entry.

## Licence and citation

- Everything in this repository (software, data and texts) is licensed under CC BY 4.0, see `LICENSE`:
  you may share and adapt it for any purpose, with credit to the authors and a link to the licence.
- Cite through the Zenodo concept DOI [10.5281/zenodo.24784903](https://doi.org/10.5281/zenodo.24784903), which
  always resolves to the latest version; each release also has its own DOI (v0.0.1:
  [10.5281/zenodo.24784904](https://doi.org/10.5281/zenodo.24784904)). `CITATION.cff` holds the citation metadata.

## Publishing (GitHub Pages and Zenodo)

Check first: the dissemination level of D3.5 (the matrix may only be made public when the deliverable is), and
agreement within the consortium on the licences and the author list.

1. Before a release: complete the metadata (authors and ORCIDs in `CITATION.cff` and `.zenodo.json`; funding,
   if the project has a grant number Zenodo knows) and raise `version` in `CITATION.cff`.
2. Repository: https://github.com/HeriTACE/performance-based-ventilation (public since 2026-12-03). Keep
   `out/` committed so an archived release holds a ready-to-use guide.
3. Live page: https://heritace.github.io/performance-based-ventilation/ (Settings > Pages > Source: GitHub
   Actions). The workflow `.github/workflows/pages.yml` rebuilds it on every push to `main`.
4. Zenodo: log in with GitHub (or link GitHub under Profile > GitHub) and switch the repository on. If it is not
   listed, an owner of the HeriTACE organisation grants Zenodo access (GitHub > Settings > Applications >
   Authorized OAuth Apps > Zenodo > Grant for HeriTACE, or approve the request under the organisation's
   Third-party access). Use only this route: a manual upload on zenodo.org next to it would create a second
   record with another DOI. Records on zenodo.org are permanent (files cannot be removed); test on
   https://sandbox.zenodo.org first if in doubt.
5. Create a GitHub release, e.g. tag `v1.0.0`, "D3.5 submission". Zenodo archives it and assigns two DOIs: one for
   this version and a concept DOI that always resolves to the latest version. Put the concept DOI in
   `CITATION.cff` and cite it in D3.5, together with the GitHub Pages link.
6. After each matrix update: follow Updating the results below, commit and push (the live page updates), and
   publish a new release when the update should be archived (new version DOI, same concept DOI). Raise `version`
   in `CITATION.cff` with it; `python tools/zenodo_record.py` lists the DOIs once Zenodo has archived it.

## Updating the results

1. Update Table 4.5 in the deliverable. Copy the Word file first if it is open (Word locks it), then:
   `python build_guide.py --docx copy.docx --write-tsv`. This stores the table in `selection_matrix.tsv` and
   rebuilds `out/`. Check `git diff selection_matrix.tsv`: only the rows you changed should differ.
2. Read the warnings it prints. A new case needs a `[criteria.baseline."<archetype> <envelope>"]` entry in
   `guide.toml` (its comfort and RH90 limits, or a `note` when a criterion does not apply); a row whose `*` marker
   disagrees with the limits is reported.
3. New codes (an archetype, heritage value, envelope, concept V16, control C6 ...) need a name in `guide.toml`:
   `[archetypes]`, `[heritage_by_country.<country>]`, `[envelopes]` and `[names.envelopes]`, `[concepts]` and
   `[names.concepts]`, `[controls]` and `[names.controls]`, and the concept in a `[[families]]` list. Use
   `python tools/docx_text.py copy.docx d35.txt` to read the code tables and notes of Annex B. New findings go in
   as `[[principle]]` entries with their source.
4. n50 of a new envelope: n50 = V50 / V, with V50 from the airtightness sheet of the building's workbook
   (`python tools/xlsx_dump.py workbook.xlsx "V50"` finds it) and V the heated volume of the simulation model.
5. Critical f-values come with the full result files of a case; until then leave the cell empty or `[ ]` (the
   Estonian rows 53 to 56 wait for them).
6. Open `out/guide.html` in a browser and check the new boxes, then commit and push.
