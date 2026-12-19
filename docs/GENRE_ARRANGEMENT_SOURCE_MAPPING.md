# Genre Form & Arrangement Source → Arrangement Engine Mapping

**Status:** Lossless research staging. Genre cards are not executable arrangement programs yet.

## Audited source coverage

The audit covers 206 genre/style cards and excludes the reusable `genre-card.template.yaml`.

| Property | Observed coverage |
|---|---:|
| Cards | 206 |
| Cards with 2–6 arrangement rules | 206 |
| Cards with 1–8 form sections | 206 |
| Cards with 2–10 instrument-role entries | 206 |
| Cards with non-empty `form.bars` maps | 49 |
| Cards with `arrangement.density_curve` maps | 206 |
| Cards with conditionals | 88 |
| Cards with TODO | 93 |
| Cards with `verify: true` | 111 |
| Cards with progression references | 11 |
| Cards with no progression references | 195 |
| Cards with no chord-vocabulary references | 51 |
| Cards with `mixes` | 5 |

Conditional counts: 118 cards have none, 77 have one, and 11 have two. Every card has rhythm references and at least two maqam references. The form section count distribution is 1:1, 2:5, 3:13, 4:54, 5:83, 6:42, 7:6, 8:2. Arrangement rule counts are 2:14, 3:140, 4:41, 5:10, 6:1. Form bar-map entry counts are 0:157, 1:13, 2:18, 3:7, 4:9, 5:2; all 206 cards have a density curve with 1–6 entries.

## Tempo and meter review

Meter reference frequencies include `4/4` (190), `6/8` (46), `2/4` (28), `7/8` (15), `3/4` (14), `9/8` (13), `12/8` (11), and `free` (17). A separate `12` label appears once without a denominator. `free` and `12` remain source labels and are not converted to a numeric time signature.

Nine cards contain nonpositive tempo values:
- `arabic.classical_forms.mawwal`, `arabic.classical_forms.taqsim`, and `jazz.free` have all three values set to zero.
- Six additional cards have minimum BPM set to zero: Fijiri, Ataba/Mijana, Iraqi Maqam, Kurdish, Azerbaijani Mugham, and Persian Dastgah.

These are source review issues, not tempo values to pass into the engine as constraints.

## What the source contains

- `form.sections` and `form.typical_structure`: candidate section names and ordered structures.
- `form.bars`: explicit bar-count maps where supplied; many cards do not provide usable section lengths.
- `arrangement.rules`: natural-language performance/arrangement directions, often in Arabic.
- `arrangement.density_curve`: section-keyed density values.
- `conditionals`: structured `if` / `then` objects with actions such as register shifts, modulation intensity, call-and-response, or instrumentation changes.
- `instruments`: provisional instrument IDs, roles, importance levels, and technique labels.
- `origin`, `mixes`, tempo/meter, production/blend and references: additional source context.

## Safe mapping implemented

The normalized profile preserves raw `tempo`, `meter`, `form.bars`, `arrangement.density_curve`, `origin`, `mixes`, `verify`, and `notes`, in addition to already normalized form sections, typical structure, arrangement rules, conditionals, instrument roles, production, blend, and references. CI checks the retained values against all 206 original payloads.

The profile also marks arrangement rules, conditionals, and instrument IDs as review-required. No natural-language instruction is executed, no condition is applied automatically, no section length is invented, and no provisional instrument ID is treated as canonical.

## Next requirements before execution

1. Define a typed section vocabulary with stable IDs and explicit repeat/transition semantics.
2. Map `form.bars` only where values are present and validated; otherwise require an explicit duration in the plan.
3. Define how density curves map to the engine's energy/density fields.
4. Define a safe conditional grammar with an allowlisted set of typed actions and explicit precedence.
5. Resolve canonical instrument IDs, aliases, roles, techniques, and library mappings.
6. Review TODO/verify flags and tempo/meter anomalies.
7. Attach source locators, licensing, confidence, and expert approval.
8. Compile only approved templates into the existing arrangement-plan contract.


## Section-key cross-check

Six cards contain keys in `form.bars` or `arrangement.density_curve` that are not listed exactly in `form.sections`:
- `arabic.modern_hybrid.arab_jazz`: `intro_taqsim` in density curve.
- `blues.blues_rock`: `hook` in density curve.
- `jazz.swing`: `head` in both bars and density curve.
- `religious_spiritual.madih`: `refrain` and `verse` in density curve.
- `rnb_soul_funk.funk`: `hook` in density curve.

These may be legitimate aliases or sub-sections. The source does not define the relation, so no automatic renaming, duration inference, or section creation is allowed.
