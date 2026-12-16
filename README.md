<img src="assets/heritace-logo.png" alt="HeriTACE" height="60">&emsp;<img src="assets/eu-funded.png" alt="Funded by the European Union" height="52">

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
   q50: the average leakage airflow at 50 Pa per m² of outer walls, roofs, doors and windows [m³/(h·m²)], and
   whether that counts as airtight or leaky. When several heritage values lead to the same envelope, their lines
   cross into one box. Reading this column top to bottom shows what more effort in airtightness means for
   the ventilation.
4. **System and options**: per ventilation system (central with heat recovery, decentralised units, mechanical
   exhaust ...), its options grouped by airflow principle (conventional, central hall, cascade ...). Each option
   is a combination of concept and control strategy, with the junction temperature factor it needs to be
   mould-safe and its energy use. The best principle and the best option come first. Each system also says what it
   does to the façade. A **dashed box** is a system that is possible there but was not simulated with that envelope: it
   has no results of its own, only those of the same building with another envelope as an indication. It can be
   compared too: its markers then have a dashed edge, with a note that the actual values will deviate.

Each box leads with a readable name; the D3.5 code (BE-A1, HV3.3, RB3, V1.1 + C4) follows in grey. The symbol in
front of an option gives its result for CO₂ and comfort, and for mould:

| Symbol | Meaning |
|---|---|
| filled, blue | meets CO₂ and comfort, mould-safe |
| half filled, blue | meets CO₂ and comfort, but mould needs attention: the junctions need improving (the † of D3.5), no junction is enough, or mould is not assessed |
| open, apricot, "fails comfort" | fails thermal comfort with the existing radiators, so it needs extra emitter capacity |
| grey | rejected, or no option left |

The edge of an envelope or system box follows the same colours, with a double line when none of its options is
mould-safe. Each of these boxes counts its options; a system also gives the lowest energy use and, when that is another
option, the lowest of the mould-safe ones. The envelope gives the energy use of the same building without ventilation
system, as a reference. An option with a mark (ᵃ, >, ‡) explains it in its tooltip, and its airflow principle under the
table in its window.

**Click a box** (archetype, heritage value or envelope) to open its information window: what it represents, its results
and where to find more. **Click an airflow principle** in a system box for a window about that principle only: how the air moves, how it is laid out in this building, its strong point and point of attention, and the
results of its options. The control strategies and the system behind it are folded below.

## Using it for your building

At the top of the page:

- **Your building**: choose the archetype, heritage value and airtightness that fit your building. Only the boxes on
  that path stay, closed up below each other; "Show all" brings the rest back.
- **Your constraints**: whether the existing radiators stay or there is spare emitter capacity (options that need more
  are crossed out), and the f-value of your weakest junction. That f replaces the junctions of the simulated envelope in
  the mould verdict of every option, also in the dashed boxes; it does not cross options out, because a junction can be
  improved. It is compared with the f that the worst zone needs, so the verdict is on the safe side. The f needed is rounded
  up to two decimals: up to 0.01 below it, an option is "at the limit".
- **Possible in the building**: untick the systems that cannot be installed, e.g. when there is no room for ducts.

The choices are kept in the address of the page, so you can save or share a case.

**Compare tab.** "+ compare" on a system, or on one airflow principle inside it, adds it to the Compare tab (up to
five). There, one chart per measure (energy, time in CO₂ Category II, thermal comfort, humidity, junction f needed)
shows a row per selection and a marker per option, in the style of the D3.5 figures: the colour gives the control
strategy, the shape the variant of the concept, an open marker fails comfort, and a ring means that mould needs
attention. In the energy chart, a grey pentagon marks the same building without ventilation system. Markers that
are stacked or side by side have the same value. Options that do not fit your constraints fade. On every axis, worse is to the left and better to the right; a dashed line marks the requirement,
half a unit to the left because a value equal to it is enough.
The Estonian energy has its own chart. A summary table and a table of all values follow the charts. Useful comparisons: the same system behind two envelopes (what does more
airtightness change?), or two airflow principles within one system.

## How options are judged

An option meets CO₂ and comfort when:

- at least 95 % of the occupied hours are in CO₂ Category II (1 200 ppm, and 950 ppm in the bedrooms during sleep),
  for the most exposed occupant. Options that miss this are not in the matrix;
- at least 97 % of the hours are comfortable, for the occupant with the lowest value (not checked in the Estonian
  case, see Limitations).

All results are whole numbers, because the models cannot resolve smaller differences. A requirement is met when the
rounded value reaches it: 96.98 % counts as 97 %. Only the f needed has two decimals, and q50 has one.

Mould does not exclude an option, because the junctions can be improved, but its verdict stands next to CO₂ and comfort
everywhere: with the junctions of the simulated envelope, or with the f-value you fill in. Humidity (RH90) is only
reported; above 80 % it gets the note "high humidity". In Compare, a line at 70 % marks a good reference for RH90; it is
not a requirement. Options are ranked by energy among those that meet CO₂ and comfort; at equal energy, the
mould-safe ones come first, then those with the lowest f needed. Marks next to values:

| Mark | Meaning |
|---|---|
| > | lower bound: the existing radiators are too small, so the real energy use is higher |
| ‡ | primary energy of the ventilation energy relative to the original state, not the total primary energy of the building (Estonian case) |
| ≈ | approximate value |
| ᵃ | a note on how the critical f of that case was derived (Estonia: the bathroom is excluded, see below) |
| > 1.00 (f needed) | more than any junction reaches: that zone cannot be made mould-safe by improving junctions |
| – | not yet available |

The junction f needed is the critical temperature factor (class 1, very sensitive surfaces, worst zone): the
lowest f of a thermal bridge that keeps it free of mould growth with that option. D3.5 Annex E gives design charts and
look-up tables of the airflow a room needs per f-value.

## Cases included

| Country | Archetype | Envelope | Heritage values | Options | Notes |
|---|---|---|---|---|---|
| Belgium | Middle-class townhouse (BE-A1) | New windows, façade insulated inside (RB3), q50 6.2 (n50 2.01 h⁻¹) | HV3.3 | 27 | 25 meet CO₂ and comfort, of which 16 mould-safe; the 2 with decentralised units are not offered on the page (highly valuable façade) |
| Belgium | Middle-class townhouse (BE-A1) | Original windows kept, façade not insulated (RB1), q50 12.8 (n50 4.16 h⁻¹) | HV2, HV3.1 | 4 | only the infiltration-based exhaust was simulated, all 4 meet CO₂ and comfort, none is mould-safe; the other systems are possible too (dashed boxes) |
| Belgium | Middle-class townhouse (BE-A1) | New windows, façade not insulated (RB2), q50 assumed as RB3 | HV3.2 | 0 | not simulated; the central systems with the RB3 results as an indication (dashed boxes) |
| Belgium | Multi-family townhouse (BE-A4) | Front façade not insulated (RB2), q50 5.2 (n50 1.41 h⁻¹) | HV2 | 20 | 12 meet CO₂ and comfort, of which 10 mould-safe; **comfort in the ground-floor apartment and mould in its basement rooms are not counted**; mechanical exhaust needs extra emitter capacity; high humidity in 7 options; the 2 with decentralised units are not offered on the page (highly valuable façade) |
| Estonia | Wooden apartment building (EE-A1) | Unrenovated, q50 6 (to be confirmed) | HV1, HV2, HV3 (per concept) | 4 | critical f without the bathroom (kitchen); **the bathroom is not mould-safe in any option**; comfort assumed acceptable (ideal heaters) |

q50 in m³/(h·m²). Heritage values are defined per country: HV2 in Estonia is another scenario than HV2 in Belgium, and the filter
lists them per country. Italian cases are not yet included; they will be added
when their results are ready.

## Limitations

- The results hold for the simulated archetypes, envelopes and climates. Transferring them to another building is
  a matter of judgement; the design principles in the explanations help with that.
- **No results does not mean not possible.** D3.5 did not simulate every system with every envelope. For the
  middle-class townhouse with a protected façade (RB1) it only simulated the infiltration-based exhaust, although for
  example central ventilation with heat recovery leaves the front façade untouched.
- **The ground-floor apartment of the multi-family townhouse is partly left out.** The model gives its bedrooms, in the
  basement, too little heat. D3.5 therefore does not count this apartment for comfort, nor its basement rooms for mould;
  the results say nothing about those. The system boxes and explanations repeat this.
- The dashed boxes show results of another envelope. Their energy use and mould verdict do not hold for the envelope they
  stand next to; each box says what to expect there.
- The airtightness bands (airtight below q50 = 9 m³/(h·m²), leaky from 9) are a reading aid: the limit lies between
  the simulated values. The Estonian case has no band until its partners confirm that q50 uses the same area.
- The Estonian case differs in method. Its thermal comfort is assumed to be acceptable by definition,
  because the model uses ideal heaters. The values (94–96 %) are only reported: they use another comfort indicator
  (class II of EN 16798-1). Its energy is the primary energy
  of the ventilation energy relative to the original state, with Estonian weighting factors. Do not compare its
  comfort or energy with the Belgian cases.
- **Mould in the Estonian case: the bathroom is excluded from the critical f.** It is an interior room and is not
  mould-safe in any option: because of humidity peaks it needs f > 1.00, which no junction reaches, so better
  junctions cannot solve it. The critical f shown is that of the kitchen, on the exterior wall. Every Estonian
  option carries the mark ᵃ, and its system boxes and explanation repeat the warning.
- Options marked > or "fails comfort" were simulated with the existing radiators; their comfort and energy with adapted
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

## Funding

Funded by the European Union. Views and opinions expressed are however those of the author(s) only and do not necessarily reflect those of the European Union or the European Research Executive Agency. Neither the European Union nor the granting authority can be held responsible for them. Grant Agreement n°101138672.

## Source and updates

The page is generated from the selection matrix by a Python script. How it is built, updated when results change
and published: see [MAINTAINING.md](MAINTAINING.md).
