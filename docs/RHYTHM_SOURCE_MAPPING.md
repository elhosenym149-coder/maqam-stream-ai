# MAQAM DAW Rhythm Source → Rhythm Engine Mapping

**Status:** Lossless research staging only. No source rhythm has been translated into executable MIDI strokes.

## Audited source shape

CI inspects all 157 records across the 14 rhythm source files.

| Property | Count |
|---|---:|
| Records | 157 |
| `meter`, `steps_per_bar`, `skeleton`, `fill_variants`, `tempo_range` | 157 each |
| `grid` | 116 |
| `lanes` map | 123 |
| `notes` | 67 |
| `verify: true` | 130 |
| `todo` field | 37 |
| Explicit `strokes` / `events` arrays | 0 |
| Empty skeleton and zero steps | 10 |

Skeleton/fill variant counts: 137 records have no fill variants, 18 have one, and 2 have two. All non-whitespace skeleton lengths equal `steps_per_bar`; the 10 empty patterns have zero steps.

## Separate source grammars

### Skeleton and fill variants

Observed character alphabet:

`.`, `B`, `C`, `D`, `K`, `S`, `T`, `X`, `k`, `x`.

These symbols remain opaque. A plausible association with dum/tak/rest is not sufficient evidence to assign sound or articulation.

### Grid metadata

The 116 supplied grid values are:

| Value | Records |
|---|---:|
| `sixteenth` | 72 |
| `eighth` | 40 |
| `triplet12` | 4 |

The source meaning of `triplet12` must be confirmed before timing conversion.

### Lane maps

123 records contain a `lanes` object mapping lane/part names to strings. The lane names span percussion, regional instruments, bass, guitar, keyboard, and other pitched roles. This is not a uniform drum grid. The lane alphabet observed in the source contains 20 distinct characters:

`.`, `B`, `C`, `D`, `G`, `H`, `K`, `M`, `O`, `P`, `R`, `S`, `T`, `W`, `X`, `b`, `h`, `r`, `t`, `x`.

Some strings contain note-like text such as repeated `Bb` in a bass lane. The lane alphabet therefore cannot be treated as a set of one-character drum events. Percussion, pitched bass, and instrument ostinatos need separate reviewed parsers.

## Meter and review state

Source meter values include `4/4` (108), `2/4` (13), `6/8` (11), `12` (2), and `free` (2), plus other less frequent fractions. `12` and `free` remain unresolved rather than being coerced into a numerator/denominator pair.

130 records have `verify: true`; 37 contain `todo`. All 157 have tempo-range fields. These flags and metadata remain intact. The source adapter now retains grid, lanes, tempo range, notes, TODO/verify, feel, and swing ratio in the normalized profile, and CI checks every retained value against the original payload.

## Promotion requirements

1. Obtain the source notation key and define the exact meaning of every skeleton/fill symbol.
2. Define the lane grammar separately for percussion, pitched bass, and instrumental ostinatos.
3. Confirm meter/grid units, including `triplet12`, `12`, and `free`.
4. Resolve all relevant TODO/verify notes and validate regional/style variants.
5. Define explicit sound/note mappings, accents, velocities, durations, articulations, and tempo behavior.
6. Attach provenance, licensing, confidence, and qualified review.
7. Convert reviewed records into the explicit rhythm schema and pass regression fixtures before MIDI rendering.

Until then, the engine keeps its generic groove fallback and the source archive remains unchanged.
