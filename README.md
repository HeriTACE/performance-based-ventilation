# Performance-based ventilation for heritage buildings: selection and comparison tool

**Open the tool: https://heritace.github.io/performance-based-ventilation/**

An interactive version of the selection matrix of heriTACE deliverable D3.5. It shows how ventilation concepts
performed in simulations of heritage buildings (indoor air quality, thermal comfort, humidity, mould risk and
energy), and helps a designer find the concepts that suit their building and compare them. The tool is in
development: the results and recommendations may still change.

## What the page shows

The page reads from left to right, in four columns:

1. **Archetype**: the type of building that was simulated, e.g. a middle-class townhouse.
2. **Heritage value**: what has to be preserved (façade, windows, interior). It decides how far the envelope
   can be renovated, so it leads to an envelope.
3. **Envelope and airtightness**: the renovated (or original) envelope that was simulated, with its airtightness
   (n50, and whether that counts as airtight or leaky; the Estonian results give qE50 instead). When several heritage values lead to the same envelope, their
   lines cross into one box. Reading this column top to bottom shows what more effort in airtightness means for
   the ventilation.
4. **System and options**: per ventilation system (central with heat recovery, decentralised units, mechanical
   extract ...), its options grouped by airflow principle (conventional, hall supply, cascade ...). Each option
   is a combination of concept and control strategy, with the junction temperature factor it needs to be
   mould-safe and its energy use. The best principle and the best option come first.

Each box leads with a readable name; the D3.5 code (BE-A1, HV3.3, RB3, V1.1 + C4) follows in grey. The colour of
a box or dot gives its status:

| Colour | Meaning |
|---|---|
| green | meets all criteria |
| amber | fails thermal comfort with the existing radiators, so it needs extra emitter capacity |
| red | no acceptable option (or the option is rejected) |

**Click a box** to open its explanation: the limits that apply, the lowest-energy and most mould-robust options,
how the control strategy affects energy, the design principles that apply, and the full table of options with
all values and the reason why an option fails.

## Using it for your building

At the top of the page:

- **Your building**: choose the archetype, heritage value and airtightness that fit your building. Everything
  off that path fades.
- **Your constraints**: whether the existing radiators stay or there is spare emitter capacity, and the
  f-value of your worst junction. Options that do not fit fade and are crossed out; each system box counts what
  still fits.
- **Possible in the building**: untick the systems that cannot be installed, e.g. when there is no room for ducts.

**Compare tab.** "+ compare" on a system, or on one airflow principle inside it, adds it to the Compare tab (up to
five). There, one chart per measure (energy, time in CO₂ Category II, thermal comfort, humidity, junction f needed)
shows a row per selection and a dot per option. On every axis, worse is to the left and better to the right. A
dashed line marks the limit of each case; filled dots fit your constraints, open dots do not. A summary table and
a table of all values follow the charts. Useful comparisons: the same system behind two envelopes (what does more
airtightness change?), or two airflow principles within one system.

## How options are judged

An option meets all criteria when, compared with the baseline of its own case:

- at least 95 % of the occupied hours are in CO₂ Category II (indoor air quality comes first);
- thermal comfort for the worst occupant is not lower than in the baseline;
- the 90th percentile of the relative humidity is not higher than in the baseline.

Energy is compared only among options that meet these criteria. Marks next to values:

| Mark | Meaning |
|---|---|
| > | lower bound: the existing radiators are too small, so the real energy use is higher |
| † | with the existing junctions, a zone (not necessarily the worst one) is not mould-safe |
| ‡ | primary energy of the ventilation energy relative to the original state, not the total primary energy of the building (Estonian case) |
| ≈ | approximate value |
| ᵃ | a note on how the critical f of that case was derived (Estonia: the bathroom is excluded, see below) |
| > 1.00 (f needed) | more than any junction reaches: that zone cannot be made mould-safe by improving junctions |
| – | not yet available |

The junction f needed is the critical temperature factor (class 1, very sensitive surfaces, worst zone): the
lowest f of a thermal bridge that keeps it free of mould growth with that option.

## Cases included

| Country | Archetype | Envelope | Heritage values | Options | Notes |
|---|---|---|---|---|---|
| Belgium | Middle-class townhouse (BE-A1) | New windows, façade insulated inside (RB3), n50 2.01 h⁻¹ | HV3.3 | 27 | 24 meet all criteria |
| Belgium | Middle-class townhouse (BE-A1) | Original windows kept, façade not insulated (RB1), n50 4.16 h⁻¹ | HV2, HV3.1, HV3.2 | 6 | infiltration-based extract only; 3 meet all criteria |
| Belgium | Multi-family townhouse (BE-A4) | Front façade not insulated (RB2), n50 1.41 h⁻¹ | HV2 | 19 | 11 meet all criteria; mechanical extract needs extra emitter capacity |
| Estonia | Wooden apartment building (EE-A1) | Unrenovated, qE50 6 m³/(h·m²) | HV1, HV2, HV3 (per concept) | 4 | critical f without the bathroom (kitchen); **the bathroom is not mould-safe in any option**; humidity not yet available; comfort not assessed (ideal heaters) |

Heritage values are defined per country: HV2 in Estonia is another scenario than HV2 in Belgium, and the filter
lists them per country. Italian cases are not yet included.

## Limitations

- The results hold for the simulated archetypes, envelopes and climates. Transferring them to another building is
  a matter of judgement; the design principles in the explanations help with that.
- The airtightness bands (airtight below 3 h⁻¹, leaky above) are a reading aid: the limit lies between the
  simulated values. They apply to n50 only. The Estonian results give qE50, the air leakage rate per square metre
  of envelope area, which cannot be converted to n50 without the envelope area and volume of the building.
- The Estonian case differs in method: CO₂ limits per room type (950 ppm in bedrooms, 1 200 ppm elsewhere), ideal
  heaters (so comfort is not assessed), and energy as the primary energy of the ventilation energy relative to the
  original state, with Estonian weighting factors. Do not compare its energy with the Belgian cases.
- **Mould in the Estonian case: the bathroom is excluded from the critical f.** It is an interior room and is not
  mould-safe in any option: because of humidity peaks it needs f > 1.00, which no junction reaches, so better
  junctions cannot solve it. The critical f shown is that of the kitchen, on the exterior wall. Every Estonian
  option carries the mark ᵃ, and its system boxes and explanation repeat the warning.
- Options marked > or amber were simulated with the existing radiators; their comfort and energy with adapted
  heat emission are treated in D3.8.

## Offline use and other formats

`out/guide.html` is the same page as a single file: open it in a web browser, without internet or installation.
Previews inside other programs (file previews, some chat or document viewers) show the graph but do not run its
script, so the inputs, the explanation drawer and the Compare tab only work in a browser. `out/guide.md` has the
same content as text, `out/scored_matrix.csv` every option with its status and reasons.

## Cite and licence

Cite the tool with its Zenodo DOI [10.5281/zenodo.24784903](https://doi.org/10.5281/zenodo.24784903), which
represents all versions and always resolves to the latest one. Each release also has its own DOI (v0.0.1:
[10.5281/zenodo.24784904](https://doi.org/10.5281/zenodo.24784904)). `CITATION.cff` holds the citation metadata.

Licensed under Creative Commons Attribution 4.0 International (CC BY 4.0), see `LICENSE`: you may share and adapt
it for any purpose, with credit to the authors and a link to the licence.

## Source and updates

The page is generated from the selection matrix by a Python script. How it is built, updated when results change
and published: see [MAINTAINING.md](MAINTAINING.md).
