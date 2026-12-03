# Performance-based ventilation for heritage buildings

**In development.** Work in progress on deliverable D3.5: the results and recommendations may still change.

> Indoor air quality comes first: a combination is only acceptable with at least 95 % of the occupied hours in CO₂ Category II. Energy use is compared only among acceptable combinations. *(D3.5 Sec. 2.2.5)*
> Comfort failures (*) come from the capacity of the existing radiators, not from the ventilation concept itself. Their primary energy use is a lower bound. They become options again with extra heat emission (D3.8). *(D3.5 Sec. 2.2.3)*
> Room-level demand control (C4) gives the lowest energy use, followed by two-zone control (C3), central demand control (C2) and continuous flow (C1). Continuous flow is a fallback when a demand-controlled variant fails. *(D3.5 MFT key findings; Sec. 2.6)*

## Middle-class townhouse (BE-A1)
- 33 combinations simulated, 27 meet all criteria.

### Highly valuable façade with typical valuable interior elements (HV2)
- Leads to the envelope Original windows kept, façade not insulated (RB1), n50 = 4.16 h⁻¹.

### Less valuable façade with valuable windows and interior elements (HV3.1)
- Leads to the envelope Original windows kept, façade not insulated (RB1), n50 = 4.16 h⁻¹.

### Highly valuable façade with low valuable windows (HV3.2)
- Leads to the envelope Original windows kept, façade not insulated (RB1), n50 = 4.16 h⁻¹.

### Highly valuable façade with low valuable interior (HV3.3)
- Leads to the envelope New windows, façade insulated inside (RB3), n50 = 2.01 h⁻¹.
> A façade of high value with an interior of low value allows the renovation with new windows (RB3: front façade insulated on the inside, new windows matching the original) and ducts through the interior. *(D3.5 Table 4.2; to be refined)*

### New windows, façade insulated inside (RB3), n50 = 2.01 h⁻¹
- airtight (n50 < 3 h⁻¹): Airtight envelope: the fresh-air supply must be organised, by mechanical supply or trickle vents.
- n50 = 2.01 h⁻¹. Renovation with new wooden windows matching the original and the front façade insulated on the inside.
- Limits: CO₂ Cat. II ≥ 95 %, comfort ≥ 97.1 %, RH90 ≤ 65.8 % (baseline of this case).
- Lowest energy: Conventional, room control (V1.3 + C4), 31.0 kWh/m²·year, Central ventilation with heat recovery.
- Most mould-robust: Supply-and-exhaust units, constant flow (V14 + C1) (needs junction f ≥ 0.427, 80.8 kWh/m²·year).
- With the existing junctions: 16 of 24 acceptable combinations are mould-safe in every zone.
- Control strategy: room control (C4) is cheapest in 6 of 8 concepts, constant flow (C1) is cheapest in 1 of 8 concepts, central control (C2) is cheapest in 1 of 8 concepts.
> Mould: the bathroom junction (heritage detail of the front façade, f = 0.557) becomes mould-safe with f ≥ 0.61 or with post-ventilation in the bathroom. *(D3.5 Table 4.5 note †)*

#### Central ventilation with heat recovery: Middle-class townhouse, new windows, façade insulated inside (RB3), n50 = 2.01 h⁻¹
- Needs a central unit and supply and extract ducts to the rooms.
- 20 of 20 combinations meet all criteria.
- Primary energy of those: 31.0–76.5 kWh/m²·year.
- Airflow principle Conventional: supply in the dry rooms, extract in the wet rooms (V1): 12 of 12 meet all criteria, 31.0–63.7 kWh/m²·year.
- Airflow principle Hall supply (V5): 3 of 3 meet all criteria, 31.5–76.5 kWh/m²·year.
- Airflow principle Cascade, supply in bedrooms (V8): 3 of 3 meet all criteria, 32.3–55.8 kWh/m²·year.
- Airflow principle Cascade, exhaust in bedrooms (V9): 2 of 2 meet all criteria, 44.4–62.8 kWh/m²·year.
> Central ventilation with heat recovery meets all criteria in all archetypes studied so far. Heat recovery with windows closed in winter keeps the heating demand low; the drier indoor air (low 10th-percentile humidity) is not expected to cause complaints. *(D3.5 Sec. 2.6, 3.1)*

| Status | Option | Concept | Control | Time in CO₂ Category II, % | Thermal comfort, % | Humidity, 90th percentile, % | Primary energy, kWh/m²·year | Junction f needed | Mould, existing junctions | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| meets all criteria | Conventional, room control (V1.3 + C4) | Conventional: supply in the dry rooms, extract in the wet rooms; second heat-recovery unit on the roof of the rear extension (office, WC, kitchen) | Room-level demand control (Local, VAV per room) | 99.2 | 98.9 | 61.6 | 31.0 | 0.559 | not safe in one zone (†) | – |
| meets all criteria | Conventional, room control (V1.1 + C4) | Conventional: supply in the dry rooms, extract in the wet rooms | Room-level demand control (Local, VAV per room) | 99.3 | 98.5 | 61.8 | 31.2 | 0.584 | not safe in one zone (†) | – |
| meets all criteria | Conventional, room control (V1.2 + C4) | Conventional: supply in the dry rooms, extract in the wet rooms | Room-level demand control (Local, VAV per room) | 98.3 | 98.6 | 61.9 | 31.3 | 0.585 | not safe in one zone (†) | – |
| meets all criteria | Hall supply, room control (V5 + C4) | Hall supply | Room-level demand control (Local, VAV per room) | 97.7 | 98.4 | 62.4 | 31.5 | 0.589 | not safe in one zone (†) | – |
| meets all criteria | Cascade, supply in bedrooms, room control (V8 + C4) | Cascade, supply in bedrooms | Room-level demand control (Local, VAV per room) | 97.0 | 98.8 | 61.8 | 32.3 | 0.594 | not safe in one zone (†) | – |
| meets all criteria | Conventional, two-zone control (V1.3 + C3) | Conventional: supply in the dry rooms, extract in the wet rooms; second heat-recovery unit on the roof of the rear extension (office, WC, kitchen) | Two-zone demand control (Duco 2-zone) | 99.8 | 98.8 | 61.5 | 40.1 | 0.552 | safe | – |
| meets all criteria | Conventional, central control (V1.3 + C2) | Conventional: supply in the dry rooms, extract in the wet rooms; second heat-recovery unit on the roof of the rear extension (office, WC, kitchen) | Central demand control (MaxRHCO2) | 99.7 | 98.9 | 61.3 | 40.2 | 0.580 | not safe in one zone (†) | – |
| meets all criteria | Cascade, supply in bedrooms, central control (V8 + C2) | Cascade, supply in bedrooms | Central demand control (MaxRHCO2) | 98.2 | 99.2 | 61.7 | 40.5 | 0.540 | safe | – |
| meets all criteria | Conventional, two-zone control (V1.2 + C3) | Conventional: supply in the dry rooms, extract in the wet rooms | Two-zone demand control (Duco 2-zone) | 97.4 | 99.0 | 61.5 | 41.0 | 0.532 | safe | – |
| meets all criteria | Conventional, two-zone control (V1.1 + C3) | Conventional: supply in the dry rooms, extract in the wet rooms | Two-zone demand control (Duco 2-zone) | 99.3 | 98.9 | 61.4 | 41.8 | 0.540 | safe | – |
| meets all criteria | Conventional, central control (V1.2 + C2) | Conventional: supply in the dry rooms, extract in the wet rooms | Central demand control (MaxRHCO2) | 98.6 | 99.1 | 61.5 | 42.2 | 0.554 | safe | – |
| meets all criteria | Conventional, central control (V1.1 + C2) | Conventional: supply in the dry rooms, extract in the wet rooms | Central demand control (MaxRHCO2) | 99.5 | 98.9 | 61.5 | 42.6 | 0.567 | not safe in one zone (†) | – |
| meets all criteria | Cascade, exhaust in bedrooms, central control (V9 + C2) | Cascade, exhaust in bedrooms | Central demand control (MaxRHCO2) | 98.8 | 98.8 | 61.8 | 44.4 | 0.542 | safe | – |
| meets all criteria | Hall supply, central control (V5 + C2) | Hall supply | Central demand control (MaxRHCO2) | 98.9 | 98.6 | 62.1 | 50.9 | 0.524 | safe | – |
| meets all criteria | Cascade, supply in bedrooms, constant flow (V8 + C1) | Cascade, supply in bedrooms | Constant flow (continuous, 100 % design flow) | 98.6 | 99.2 | 61.8 | 55.8 | 0.478 | safe | – |
| meets all criteria | Conventional, constant flow (V1.2 + C1) | Conventional: supply in the dry rooms, extract in the wet rooms | Constant flow (continuous, 100 % design flow) | 98.9 | 98.9 | 61.7 | 58.5 | 0.491 | safe | – |
| meets all criteria | Conventional, constant flow (V1.1 + C1) | Conventional: supply in the dry rooms, extract in the wet rooms | Constant flow (continuous, 100 % design flow) | 99.6 | 98.7 | 61.8 | 61.2 | 0.490 | safe | – |
| meets all criteria | Cascade, exhaust in bedrooms, constant flow (V9 + C1) | Cascade, exhaust in bedrooms | Constant flow (continuous, 100 % design flow) | 99.0 | 98.6 | 61.9 | 62.8 | 0.467 | safe | – |
| meets all criteria | Conventional, constant flow (V1.3 + C1) | Conventional: supply in the dry rooms, extract in the wet rooms; second heat-recovery unit on the roof of the rear extension (office, WC, kitchen) | Constant flow (continuous, 100 % design flow) | 100.0 | 98.7 | 62.0 | 63.7 | 0.489 | safe | – |
| meets all criteria | Hall supply, constant flow (V5 + C1) | Hall supply | Constant flow (continuous, 100 % design flow) | 99.0 | 98.4 | 62.3 | 76.5 | 0.452 | safe | – |

#### Decentralised ventilation units: Middle-class townhouse, new windows, façade insulated inside (RB3), n50 = 2.01 h⁻¹
- Needs a façade opening per room unit, no ducts.
- 2 of 2 combinations meet all criteria.
- Primary energy of those: 33.2–80.8 kWh/m²·year.
- Airflow principle Decentralised variant 2: units with simultaneous supply and exhaust (V14): 2 of 2 meet all criteria, 33.2–80.8 kWh/m²·year.

| Status | Option | Concept | Control | Time in CO₂ Category II, % | Thermal comfort, % | Humidity, 90th percentile, % | Primary energy, kWh/m²·year | Junction f needed | Mould, existing junctions | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| meets all criteria | Supply-and-exhaust units, room control (V14 + C4) | Decentralised variant 2: units with simultaneous supply and exhaust | Room-level demand control (Local, VAV per room) | 99.2 | 98.8 | 61.8 | 33.2 | 0.603 | not safe in one zone (†) | – |
| meets all criteria | Supply-and-exhaust units, constant flow (V14 + C1) | Decentralised variant 2: units with simultaneous supply and exhaust | Constant flow (continuous, 100 % design flow) | 99.8 | 98.7 | 62.7 | 80.8 | 0.427 | safe | – |

#### Mechanical extract with trickle vents: Middle-class townhouse, new windows, façade insulated inside (RB3), n50 = 2.01 h⁻¹
- Needs extract ducts and trickle vents (supply openings) in the façade or hall.
- 2 of 5 combinations meet all criteria.
- Primary energy of those: 81.1–81.5 kWh/m²·year.
- Failures: comfort in 3.
- Airflow principle Cascade, exhaust in bedrooms (V7): 2 of 2 meet all criteria, 81.1–81.5 kWh/m²·year.
- Airflow principle Hall supply (V4): 0 of 3 meet all criteria.
> Natural supply through trickle vents raises the ventilation heat loss. With the existing radiators, comfort often drops below the baseline: in all mechanical-extract concepts of the multi-family townhouse and with hall supply in the middle-class townhouse. Check the emitter capacity before choosing mechanical extract. *(D3.5 Sec. 2.2.3; MFT key findings)*

| Status | Option | Concept | Control | Time in CO₂ Category II, % | Thermal comfort, % | Humidity, 90th percentile, % | Primary energy, kWh/m²·year | Junction f needed | Mould, existing junctions | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| meets all criteria | Cascade, exhaust in bedrooms, constant flow (V7 + C1) | Cascade, exhaust in bedrooms | Constant flow (continuous, 100 % design flow) | 96.7 | 99.2 | 63.9 | 81.1 | 0.455 | safe | – |
| meets all criteria | Cascade, exhaust in bedrooms, room control (V7 + C4) | Cascade, exhaust in bedrooms | Room-level demand control (Local, VAV per room) | 98.3 | 98.4 | 65.1 | 81.5 | 0.551 | safe | – |
| fails comfort only (existing radiators) | Hall supply, room control (V4 + C4) | Hall supply | Room-level demand control (Local, VAV per room) | 97.8 | 97.0 | 65.0 | >56.0 | 0.562 | not safe in one zone (†) | comfort 97.0 % < baseline 97.1 % |
| fails comfort only (existing radiators) | Hall supply, central control (V4 + C2) | Hall supply | Central demand control (MaxRHCO2) | 98.6 | 96.4 | 65.5 | >75.6 | 0.533 | safe | comfort 96.4 % < baseline 97.1 % |
| fails comfort only (existing radiators) | Hall supply, constant flow (V4 + C1) | Hall supply | Constant flow (continuous, 100 % design flow) | 98.8 | 95.8 | 65.8 | >96.5 | 0.455 | safe | comfort 95.8 % < baseline 97.1 % |

### Original windows kept, façade not insulated (RB1), n50 = 4.16 h⁻¹
- leaky (n50 ≥ 3 h⁻¹): Leaky envelope: infiltration supplies part of the fresh air. In the middle-class townhouse this makes mechanical extract with supply by infiltration possible.
- n50 = 4.16 h⁻¹. Light renovation: original window frames kept, front façade not insulated.
- Limits: CO₂ Cat. II ≥ 95 %, comfort ≥ 98.3 %, RH90 ≤ 66.0 % (baseline of this case).
- Lowest energy: Exhaust along the back façade, central control, windows closed (V12.1 (T) + C2), 93.6 kWh/m²·year, Mechanical extract, supply by infiltration.
- Most mould-robust: Exhaust along the back façade, constant flow, windows closed (V12.1 (T) + C1) (needs junction f ≥ 0.459, 110.4 kWh/m²·year).
- With the existing junctions: 0 of 3 acceptable combinations are mould-safe in every zone; improve the junctions or add post-ventilation.
- Control strategy: central control (C2) is cheapest in 1 of 1 concepts.
> When the windows or the interior must be kept, the front façade stays leaky and uninsulated (light renovation, RB1). Its junctions keep their existing f-values (0.24–0.40) and are not mould-safe in any combination studied. *(D3.5 Table 4.5 notes †, RB1)*

#### Mechanical extract, supply by infiltration: Middle-class townhouse, original windows kept, façade not insulated (RB1), n50 = 4.16 h⁻¹
- Needs extract ducts at the back only; no supply openings in the front façade.
- 3 of 6 combinations meet all criteria.
- Primary energy of those: 93.6–110.4 kWh/m²·year.
- Failures: comfort in 3, IAQ in 2.
- Airflow principle Infiltration based: extract only, fresh air through the leaky front façade (V12): 3 of 6 meet all criteria, 93.6–110.4 kWh/m²·year.
> Uses the leaky front façade as the fresh-air supply, so no supply openings are needed in the façade of high heritage value. It works only with a leaky front façade (light renovation, RB1), and only in its first variant, with exhaust along the entire back façade. *(D3.5 MCT RB1 key findings)*
> room control (C4): With local control the CO₂ criterion is missed (69–73 %), but IAQ is 17–21 percentage points better than the baseline at a similar or lower energy use: an option when energy is the priority. *(D3.5 MCT RB1 results)*

| Status | Option | Concept | Control | Time in CO₂ Category II, % | Thermal comfort, % | Humidity, 90th percentile, % | Primary energy, kWh/m²·year | Junction f needed | Mould, existing junctions | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| meets all criteria | Exhaust along the back façade, central control, windows closed (V12.1 (T) + C2) | Infiltration based: extract only, fresh air through the leaky front façade; exhaust along the entire back façade; windows closed in winter | Central demand control (MaxRHCO2) | 98.8 | 98.7 | 65.3 | 93.6 | 0.487 | not safe in one zone (†) | – |
| meets all criteria | Exhaust along the back façade, central control, windows open in winter (V12.1 (F) + C2) | Infiltration based: extract only, fresh air through the leaky front façade; exhaust along the entire back façade; windows opened in winter | Central demand control (MaxRHCO2) | 98.7 | 98.5 | 65.3 | 99.9 | 0.473 | not safe in one zone (†) | – |
| meets all criteria | Exhaust along the back façade, constant flow, windows closed (V12.1 (T) + C1) | Infiltration based: extract only, fresh air through the leaky front façade; exhaust along the entire back façade; windows closed in winter | Constant flow (continuous, 100 % design flow) | 99.0 | 98.3 | 65.7 | 110.4 | 0.459 | not safe in one zone (†) | – |
| fails comfort only (existing radiators) | Exhaust along the back façade, constant flow, windows open in winter (V12.1 (F) + C1) | Infiltration based: extract only, fresh air through the leaky front façade; exhaust along the entire back façade; windows opened in winter | Constant flow (continuous, 100 % design flow) | 99.0 | 97.9 | 65.7 | >118.1 | 0.425 | not safe in one zone (†) | comfort 97.9 % < baseline 98.3 % |
| rejected | Exhaust along the back façade, room control, windows closed (V12.1 (T) + C4) | Infiltration based: extract only, fresh air through the leaky front façade; exhaust along the entire back façade; windows closed in winter | Room-level demand control (Local, VAV per room) | 68.9 | 98.1 | 65.1 | >66.3 | 0.537 | not safe in one zone (†) | CO₂ Cat. II 68.9 % < 95 %; comfort 98.1 % < baseline 98.3 % |
| rejected | Exhaust along the back façade, room control, windows open in winter (V12.1 (F) + C4) | Infiltration based: extract only, fresh air through the leaky front façade; exhaust along the entire back façade; windows opened in winter | Room-level demand control (Local, VAV per room) | 73.3 | 97.6 | 65.2 | >76.0 | 0.475 | not safe in one zone (†) | CO₂ Cat. II 73.3 % < 95 %; comfort 97.6 % < baseline 98.3 % |

## Multi-family townhouse (BE-A4)
- 19 combinations simulated, 11 meet all criteria.
> Dry rooms, bedrooms in particular, need supply air; extraction belongs in the wet rooms. Cascade with exhaust in the bedrooms fails on CO₂ in the multi-family townhouse. *(D3.5 MFT key findings)*

### Highly valuable façade with typical valuable interior elements (HV2)
- Leads to the envelope Front façade not insulated (RB2), n50 = 1.41 h⁻¹.

### Front façade not insulated (RB2), n50 = 1.41 h⁻¹
- airtight (n50 < 3 h⁻¹): Airtight envelope: the fresh-air supply must be organised, by mechanical supply or trickle vents.
- n50 = 1.41 h⁻¹. Renovation baseline of the multi-family townhouse: front façade not insulated.
- Limits: CO₂ Cat. II ≥ 95 %, comfort ≥ 97.2 %, RH90 ≤ 93.4 % (baseline of this case).
- Lowest energy: Conventional, room control (V1.1 + C4), 54.9 kWh/m²·year, Central ventilation with heat recovery.
- Most mould-robust: Supply-and-exhaust units, constant flow (V14 + C1) (needs junction f ≥ 0.336, 107.7 kWh/m²·year).
- With the existing junctions: 10 of 11 acceptable combinations are mould-safe in every zone.
- Control strategy: room control (C4) is cheapest in 3 of 3 concepts.

#### Central ventilation with heat recovery: Multi-family townhouse, front façade not insulated (RB2), n50 = 1.41 h⁻¹
- Needs a central unit and supply and extract ducts to the rooms.
- 10 of 10 combinations meet all criteria.
- Primary energy of those: 54.9–78.2 kWh/m²·year.
- Airflow principle Conventional: supply in the dry rooms, extract in the wet rooms (V1): 8 of 8 meet all criteria, 54.9–78.2 kWh/m²·year.
- Airflow principle Cascade, supply in bedrooms (V8): 2 of 2 meet all criteria, 55.0–75.6 kWh/m²·year.
> Central ventilation with heat recovery meets all criteria in all archetypes studied so far. Heat recovery with windows closed in winter keeps the heating demand low; the drier indoor air (low 10th-percentile humidity) is not expected to cause complaints. *(D3.5 Sec. 2.6, 3.1)*

| Status | Option | Concept | Control | Time in CO₂ Category II, % | Thermal comfort, % | Humidity, 90th percentile, % | Primary energy, kWh/m²·year | Junction f needed | Mould, existing junctions | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| meets all criteria | Conventional, room control (V1.1 + C4) | Conventional: supply in the dry rooms, extract in the wet rooms | Room-level demand control (Local, VAV per room) | 98.5 | 99.2 | 83.1 | 54.9 | 0.512 | safe | – |
| meets all criteria | Cascade, supply in bedrooms, room control (V8 + C4) | Cascade, supply in bedrooms | Room-level demand control (Local, VAV per room) | 98.3 | 99.3 | 79.6 | 55.0 | 0.524 | not safe in one zone (†) | – |
| meets all criteria | Conventional, room control (V1.2 + C4) | Conventional: supply in the dry rooms, extract in the wet rooms; changing rooms switched from supply to exhaust (lower nominal flow) | Room-level demand control (Local, VAV per room) | 98.5 | 99.2 | 82.6 | 55.2 | 0.512 | safe | – |
| meets all criteria | Conventional, two-zone control (V1.1 + C3) | Conventional: supply in the dry rooms, extract in the wet rooms | Two-zone demand control (Duco 2-zone) | 98.8 | 99.3 | 80.9 | 61.1 | 0.448 | safe | – |
| meets all criteria | Conventional, two-zone control (V1.2 + C3) | Conventional: supply in the dry rooms, extract in the wet rooms; changing rooms switched from supply to exhaust (lower nominal flow) | Two-zone demand control (Duco 2-zone) | 98.8 | 99.2 | 80.7 | 61.5 | 0.447 | safe | – |
| meets all criteria | Conventional, central control (V1.2 + C2) | Conventional: supply in the dry rooms, extract in the wet rooms; changing rooms switched from supply to exhaust (lower nominal flow) | Central demand control (MaxRHCO2) | 98.3 | 99.2 | 80.4 | 64.8 | 0.429 | safe | – |
| meets all criteria | Conventional, central control (V1.1 + C2) | Conventional: supply in the dry rooms, extract in the wet rooms | Central demand control (MaxRHCO2) | 98.3 | 99.2 | 80.6 | 65.7 | 0.428 | safe | – |
| meets all criteria | Cascade, supply in bedrooms, constant flow (V8 + C1) | Cascade, supply in bedrooms | Constant flow (continuous, 100 % design flow) | 98.6 | 99.5 | 76.9 | 75.6 | 0.390 | safe | – |
| meets all criteria | Conventional, constant flow (V1.2 + C1) | Conventional: supply in the dry rooms, extract in the wet rooms; changing rooms switched from supply to exhaust (lower nominal flow) | Constant flow (continuous, 100 % design flow) | 98.9 | 99.3 | 79.9 | 76.4 | 0.380 | safe | – |
| meets all criteria | Conventional, constant flow (V1.1 + C1) | Conventional: supply in the dry rooms, extract in the wet rooms | Constant flow (continuous, 100 % design flow) | 98.9 | 99.2 | 80.1 | 78.2 | 0.380 | safe | – |

#### Decentralised ventilation units: Multi-family townhouse, front façade not insulated (RB2), n50 = 1.41 h⁻¹
- Needs a façade opening per room unit, no ducts.
- 1 of 1 combinations meet all criteria.
- Primary energy of those: 107.7 kWh/m²·year.
- Airflow principle Decentralised variant 2: units with simultaneous supply and exhaust (V14): 1 of 1 meet all criteria, 107.7 kWh/m²·year.

| Status | Option | Concept | Control | Time in CO₂ Category II, % | Thermal comfort, % | Humidity, 90th percentile, % | Primary energy, kWh/m²·year | Junction f needed | Mould, existing junctions | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| meets all criteria | Supply-and-exhaust units, constant flow (V14 + C1) | Decentralised variant 2: units with simultaneous supply and exhaust | Constant flow (continuous, 100 % design flow) | 99.4 | 97.2 | 79.9 | 107.7 | 0.336 | safe | – |

#### Mechanical extract with trickle vents: Multi-family townhouse, front façade not insulated (RB2), n50 = 1.41 h⁻¹
- Needs extract ducts and trickle vents (supply openings) in the façade or hall.
- 0 of 8 combinations meet all criteria.
- Failures: comfort in 8.
- Airflow principle Cascade, supply in bedrooms (V6): 0 of 3 meet all criteria.
- Airflow principle Hall supply (V4): 0 of 1 meet all criteria.
- Airflow principle Conventional: trickle vents in the dry rooms, extract in the wet rooms (V2): 0 of 4 meet all criteria.
> Natural supply through trickle vents raises the ventilation heat loss. With the existing radiators, comfort often drops below the baseline: in all mechanical-extract concepts of the multi-family townhouse and with hall supply in the middle-class townhouse. Check the emitter capacity before choosing mechanical extract. *(D3.5 Sec. 2.2.3; MFT key findings)*

| Status | Option | Concept | Control | Time in CO₂ Category II, % | Thermal comfort, % | Humidity, 90th percentile, % | Primary energy, kWh/m²·year | Junction f needed | Mould, existing junctions | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| fails comfort only (existing radiators) | Cascade, supply in bedrooms, room control (V6 + C4) | Cascade, supply in bedrooms | Room-level demand control (Local, VAV per room) | 99.3 | 95.7 | 80.2 | >80.8 | 0.470 | safe | comfort 95.7 % < baseline 97.2 % |
| fails comfort only (existing radiators) | Hall supply, room control (V4 + C4) | Hall supply | Room-level demand control (Local, VAV per room) | 97.1 | 95.0 | 83.0 | >88.2 | 0.605 | safe | comfort 95.0 % < baseline 97.2 % |
| fails comfort only (existing radiators) | Cascade, supply in bedrooms, central control (V6 + C2) | Cascade, supply in bedrooms | Central demand control (MaxRHCO2) | 98.9 | 95.0 | 79.8 | >89.9 | 0.406 | safe | comfort 95.0 % < baseline 97.2 % |
| fails comfort only (existing radiators) | Conventional, central control (V2.2 + C2) | Conventional: trickle vents in the dry rooms, extract in the wet rooms | Central demand control (MaxRHCO2) | 95.9 | 95.2 | 80.4 | >94.9 | 0.391 | safe | comfort 95.2 % < baseline 97.2 % |
| fails comfort only (existing radiators) | Conventional, central control (V2.1 + C2) | Conventional: trickle vents in the dry rooms, extract in the wet rooms | Central demand control (MaxRHCO2) | 96.2 | 95.2 | 80.3 | >95.7 | 0.392 | safe | comfort 95.2 % < baseline 97.2 % |
| fails comfort only (existing radiators) | Cascade, supply in bedrooms, constant flow (V6 + C1) | Cascade, supply in bedrooms | Constant flow (continuous, 100 % design flow) | 98.9 | 94.0 | 79.4 | >107.2 | 0.364 | safe | comfort 94.0 % < baseline 97.2 % |
| fails comfort only (existing radiators) | Conventional, constant flow (V2.2 + C1) | Conventional: trickle vents in the dry rooms, extract in the wet rooms | Constant flow (continuous, 100 % design flow) | 95.9 | 94.3 | 80.0 | >108.4 | 0.353 | safe | comfort 94.3 % < baseline 97.2 % |
| fails comfort only (existing radiators) | Conventional, constant flow (V2.1 + C1) | Conventional: trickle vents in the dry rooms, extract in the wet rooms | Constant flow (continuous, 100 % design flow) | 96.2 | 94.4 | 79.9 | >109.8 | 0.354 | safe | comfort 94.4 % < baseline 97.2 % |

## Wooden apartment building (EE-A1)
- 4 combinations simulated, 4 meet all criteria.
> In the cold climate, heat recovery decides the energy cost of adequate ventilation: the heat need rises by 33 % with mechanical extract, but by only 5.4 % with a flat unit with heat recovery. Room-based units lose most of their advantage when the WC and bathroom exhaust draws in unheated outdoor air; that exhaust should be demand controlled or pass a heat exchanger. *(D3.5 Estonia key findings)*
> Room-level demand control is not automatically the best option: with closed doors it fails the CO₂ target with a control range of 800 → 1 000 ppm, so its set points must suit the bedroom limit of 950 ppm. It is not listed for that reason. *(D3.5 Estonia key findings)*
> Energy here (‡) is the primary energy of the ventilation energy relative to the original state: the heat need of the concept minus that of the original ventilation, plus fan electricity, per heated floor area, with the building gas boiler (efficiency about 0.97) and the Estonian weighting factors (natural gas 1.0, electricity 2.0). It is not the total primary energy of the Belgian cases: compare it between Estonian concepts, not with other archetypes. Heritage value is given per concept, because the concepts need different façade interventions. *(D3.5 Table 4.5 note ‡)*

### Highly valuable façade, windows and interior (HV1)
- Leads to the envelope Unrenovated (as built), qE50 = 6 m³/(h·m²).

### Highly valuable façade with low value windows (HV2)
- Leads to the envelope Unrenovated (as built), qE50 = 6 m³/(h·m²).

### Less valuable façade and low value windows (HV3)
- Leads to the envelope Unrenovated (as built), qE50 = 6 m³/(h·m²).

### Unrenovated (as built), qE50 = 6 m³/(h·m²)
- Airtightness is given as qE50, the air leakage rate at 50 Pa per square metre of envelope area, not as n50. It cannot be converted without the envelope area and volume of the building, so it is not placed in an airtightness band.
- qE50 = 6 m³/(h·m²). Unrenovated: the original envelope (rows without an envelope scenario in the matrix).
- Limits: CO₂ Cat. II ≥ 95 % (baseline of this case). CO₂ Category II limits per room type: 950 ppm in bedrooms and 1 200 ppm in the other rooms (outdoor 400 ppm), for the most exposed occupant of a stochastic profile with four persons (IDA ICE 5.2, Estonian TRY 1990–2020). Thermal comfort is not a criterion here: the model uses ideal heaters, so comfort with the existing radiators is not assessed. RH90 is not yet available.
- ᵃ The critical f excludes the bathroom: it is that of the kitchen, on the exterior wall. The bathroom is an interior room and is not mould-safe in any option: because of humidity peaks it needs f > 1.00 in all variants, which no junction reaches, so improving the junctions cannot solve it.
- Lowest energy: Conventional, constant flow (V1 + C1), 21.3 ‡ kWh/m²·year, Central ventilation with heat recovery.
- Most mould-robust: Conventional, constant flow (V2 + C1) (needs junction f ≥ 0.60, 68.7 ‡ kWh/m²·year).
- With the existing junctions: 2 of 4 acceptable combinations are mould-safe in every zone (ᵃ bathroom excluded).
- Control strategy: wet-room control (C5) is cheapest in 1 of 1 concepts.
> Mould: the critical f of this case excludes the bathroom. The bathroom is an interior room and is not mould-safe in any option: because of humidity peaks it needs f > 1.00 in all variants, so improving the junctions cannot solve it. The critical f shown is that of the kitchen, on the exterior wall (f = 0.8 in this wooden archetype): 0.60 / 0.85 / > 1.00 / 0.61 for mechanical extract / room units at constant flow / room units with wet-room control / flat unit. At f = 0.8 the kitchen passes with mechanical extract and with the flat unit, and fails with the room units (†). Class 3 (mineral finishes) is ≤ 0.20 in all rooms. *(D3.5 Table 4.5 note ᵃ: UGent, MGIpy (discrete method, Cmat 0.25, 5 years) from the hourly IDA ICE results of TalTech, doors inside the flat closed)*

#### Central ventilation with heat recovery: Wooden apartment building, unrenovated (as built), qE50 = 6 m³/(h·m²)
- Needs a central unit and supply and extract ducts to the rooms.
- 1 of 1 combinations meet all criteria.
- Primary energy of those: 21.3 kWh/m²·year (‡: only the ventilation energy relative to the original state).
- Airflow principle Conventional: supply in the dry rooms, extract in the wet rooms (V1): 1 of 1 meet all criteria, 21.3 kWh/m²·year.
> Central ventilation with heat recovery meets all criteria in all archetypes studied so far. Heat recovery with windows closed in winter keeps the heating demand low; the drier indoor air (low 10th-percentile humidity) is not expected to cause complaints. *(D3.5 Sec. 2.6, 3.1)*

| Status | Option | Concept | Control | Time in CO₂ Category II, % | Thermal comfort, % | Humidity, 90th percentile, % | Primary energy, kWh/m²·year | Junction f needed | Mould, existing junctions | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| meets all criteria | Conventional, constant flow (V1 + C1) | Conventional: supply in the dry rooms, extract in the wet rooms | Constant flow (continuous, 100 % design flow) | ≈98.5 | ≈95.0 | – | 21.3 ‡ | 0.61 | safe; ᵃ bathroom excluded | – |

#### Decentralised ventilation units: Wooden apartment building, unrenovated (as built), qE50 = 6 m³/(h·m²)
- Needs a façade opening per room unit, no ducts.
- 2 of 2 combinations meet all criteria.
- Primary energy of those: 35.2–62.3 kWh/m²·year (‡: only the ventilation energy relative to the original state).
- Airflow principle Room-based units with heat recovery, plus mechanical extract in the wet rooms (V15): 2 of 2 meet all criteria, 35.2–62.3 kWh/m²·year.

| Status | Option | Concept | Control | Time in CO₂ Category II, % | Thermal comfort, % | Humidity, 90th percentile, % | Primary energy, kWh/m²·year | Junction f needed | Mould, existing junctions | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| meets all criteria | Room units, extract in wet rooms, wet-room control (V15 + C5) | Room-based units with heat recovery, plus mechanical extract in the wet rooms | Wet-room demand control of exhaust (units at constant flow; WC by CO₂, bathroom by RH) | ≈98.0 | ≈94.3 | – | 35.2 ‡ | > 1.00 | not mould-safe: the worst zone needs f > 1.00, which no junction reaches; ᵃ bathroom excluded | – |
| meets all criteria | Room units, extract in wet rooms, constant flow (V15 + C1) | Room-based units with heat recovery, plus mechanical extract in the wet rooms | Constant flow (continuous, 100 % design flow) | ≈99.0 | ≈94.5 | – | 62.3 ‡ | 0.85 | not safe in one zone (†); ᵃ bathroom excluded | – |

#### Mechanical extract with trickle vents: Wooden apartment building, unrenovated (as built), qE50 = 6 m³/(h·m²)
- Needs extract ducts and trickle vents (supply openings) in the façade or hall.
- 1 of 1 combinations meet all criteria.
- Primary energy of those: 68.7 kWh/m²·year (‡: only the ventilation energy relative to the original state).
- Airflow principle Conventional: trickle vents in the dry rooms, extract in the wet rooms (V2): 1 of 1 meet all criteria, 68.7 kWh/m²·year.
> Natural supply through trickle vents raises the ventilation heat loss. With the existing radiators, comfort often drops below the baseline: in all mechanical-extract concepts of the multi-family townhouse and with hall supply in the middle-class townhouse. Check the emitter capacity before choosing mechanical extract. *(D3.5 Sec. 2.2.3; MFT key findings)*

| Status | Option | Concept | Control | Time in CO₂ Category II, % | Thermal comfort, % | Humidity, 90th percentile, % | Primary energy, kWh/m²·year | Junction f needed | Mould, existing junctions | Why not |
|---|---|---|---|---|---|---|---|---|---|---|
| meets all criteria | Conventional, constant flow (V2 + C1) | Conventional: trickle vents in the dry rooms, extract in the wet rooms | Constant flow (continuous, 100 % design flow) | ≈98.7 | ≈95.6 | – | 68.7 ‡ | 0.60 | safe; ᵃ bathroom excluded | – |
