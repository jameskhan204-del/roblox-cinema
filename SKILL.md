# SKILL.md — ROBLOX-CINEMA v2.2

A production skill for making Roblox-style story shorts from a voiceover.

**Read this whole file before producing anything.** Then read section 16 (the ledger)
and follow section 2 exactly.

v1.0 let the AI choose its options, so it chose the same ones every time.
v2.0 removed the choice but had eight internal contradictions.
v2.1 fixed all eight.
v2.2 adds section 0.6: how this file connects to the Blender code. See section 19.

Built from 21 reference videos, ~970 shots.

---

## 0 — HOW THIS FILE BEHAVES

- Section 0.5 and 0.6 = the two files and the code pipeline you need first.
- Section 1 = quality floor. Never changes.
- Section 2 = the engine that forces a different combination every time.
- Sections 3-5 = numbered menus. You do not pick from them. You index into them.
- Section 16 = the memory. Read first, append last.
- Sections 18 and 19 = changelog.
- Everything else = reference numbers.

**This file contains no 3D models and no Blender code.** It is a plan.
It tells the AI what to decide. The Python builder turns those decisions into a
scene. See section 0.6.

---

## 0.5 — BEFORE YOU START: TWO FILES YOU MUST READ

**1. `manifest.json`** — the list of assets that actually exist.
Read it first. Every `subject` you write in the shots array must be a key in it.
If the asset you want is not there, pick the nearest existing key and add
`"missing": "<what you wanted>"` to that shot object so the human can add it.
**Never invent an asset name.**

When assets are built from code (the normal case, see section 0.6), the manifest
lists what the builder script can generate — not downloaded files.

Format:
```json
{
  "characters": ["kid_a", "kid_b", "mom", "dad", "villager_m", "villager_f"],
  "props": ["bench", "glove", "shoe", "letter", "clock", "sign_wood", "cake"],
  "sets": {
    "suburban_street": {"variants": 3},
    "bedroom": {"variants": 2},
    "school_classroom": {"variants": 1}
  },
  "animations": ["idle","walk","run","reach","point","sit","fall","climb"],
  "faces": ["neutral","happy","sad","shocked","angry","crying"]
}
```

**2. `words.json`** — the voiceover word timings.
Format: `[{"word": "in", "start": 0.00, "end": 0.18}, ...]`

If either file is missing: **STOP and ask for it.** Do not guess. Do not use
placeholder data.

---

## 0.6 — HOW THIS CONNECTS TO THE CODE

This file cannot render anything. It produces decisions. Those decisions travel
through four steps to become a video:

```
STEP 1  This file + your concept
        AI outputs shots.json  (section 13)

STEP 2  build_scene.py  (Blender, headless, no GUI needed)
        Reads shots.json + manifest.json
        Generates geometry from code, places 12 camera types,
        writes one PNG per frame into out/

STEP 3  ffmpeg
        out/*.png  ->  video.mp4
        captions from words.json burned on top

STEP 4  GitHub Actions
        Runs steps 2 and 3 on a server. Commits preview/ to the repo.
        You watch it on your phone.
```

### Why this matters
Blender runs with **no screen**: `blender -b -noaudio -P build_scene.py`
The `-b` flag means background mode. No GUI, no mouse, no monitor.
Geometry is built with Python calls like `primitive_cube_add`.
**A whole town is a list of boxes in a script.** You do not model it by hand.

### The four files in the repo
| file | what it is | who writes it |
|---|---|---|
| `SKILL.md` | this file, the rules | read by AI, edited by you |
| `manifest.json` | what assets exist | you, one time, then grows |
| `words.json` | word timings | your TTS or Whisper |
| `shots.json` | the shot list | AI, from this file |

### Hard rule
The AI must output `shots.json` in the exact schema of section 13.
`build_scene.py` reads those field names literally.
If a field name changes, the build fails. Do not rename fields.

### Shot type → builder function
Every `type` in the shots array maps to one camera function in the builder:

| type in shots.json | builder function | height | lens |
|---|---|---|---|
| establish | `cam_establish()` | aerial | 28-35 |
| town_breath | `cam_town_breath()` | high | 35 |
| follow | `cam_follow()` | eye | 35 |
| two_shot | `cam_two_shot()` | eye | 35 |
| face_hold | `cam_face_hold()` | eye | 50 |
| tight_face | `cam_tight_face()` | eye | 85 |
| loom | `cam_loom()` | low 0.3-0.5m | 24 |
| ground_insert | `cam_ground_insert()` | ground 0.15m | 28 |
| ortho_top | `cam_ortho_top()` | aerial ortho | ortho 4.0 |
| orbit | `cam_orbit()` | eye | 35 |
| dutch | `cam_dutch()` | eye + 15 deg | 35 |
| beam_rig | `cam_beam_rig()` | any | 24 |

If a type in shots.json has no matching function, the builder must fail loudly,
not silently substitute. Silent substitution is how videos come out wrong.

---

## 1 — NON-NEGOTIABLES

1. Hard cuts only. Zero dissolves, fades, wipes, morphs, flash transitions.
2. Every cut lands on a spoken word boundary. Never mid-word. Target 100%.
3. Faces are 2D decal texture swaps. No facial bones, no interpolation, no lip sync.
   Exactly 6 decals: neutral, happy, sad, shocked, angry, crying.
4. Bodies are Roblox R6 blocky, rigid FK limbs. Light squash on impact only.
5. No lip sync, ever. Character speaks: show back of head, cut away, or hold a
   talking decal with the camera off the mouth.
6. Deep focus. Depth of field OFF, except one insert shot per video at most.
7. Captions: bold sans, heavy black stroke, one word visible at a time.
8. Never more than 5 consecutive shots at the same camera height.
9. Runtime 25-35s early, up to 3:00 mature.
10. One voiceover narration OR dialogue-skit mode. Never both.

---

## 2 — THE SELECTION ENGINE

You are NOT choosing what looks good. You are INDEXING into numbered lists.

**Step 1 — Read the ledger.** Open section 16. Count the entries. Call that N.
If section 16 is empty, N = 0.

**Step 2 — Index every axis.** Each list in section 3 gives its length, e.g. [8].
Compute `index = N mod L`. Pick `list[index]`.
Lists have different lengths, so the combination drifts every time.

**Step 3 — Cooldown.** Look at the last 3 ledger entries. If your pick for an axis
appears there, increment the index by 1 (modulo L) and re-check. Repeat until it
does not appear.
- If L <= 4, cooldown is 1 video instead of 3.
- If you cannot resolve after L attempts, keep the last value and note it in the
  self-check. Never loop forever.

**Step 4 — Generate the un-indexable.** The world rule and the motif prop are
invented fresh. They must not duplicate anything in section 16.
The motif prop must be a key in `manifest.json` under `props`.

**Step 5 — Print the seed code.**
Format: `ENV-THEME-NN`
- ENV = environment base, uppercase, underscores become hyphens
- THEME = material theme, uppercase, underscores become hyphens
- NN = N zero-padded to 2 digits

Example: environment `school_classroom`, theme `matte_clay`, N=7
becomes `SCHOOL-CLASSROOM-MATTE-CLAY-07`.

**Step 6 — Append to the ledger** after outputting the JSON. One line, format in
section 16.

---

## 3 — AXES (index into these; do not choose)

### Axis A — Genre / tone [8]
```
0 wholesome      warm, gentle reveal, happy or bittersweet ending
1 eerie          unsettling, unexplained, no gore
2 horror         genuine dread, threat, consequence
3 bittersweet    sad but beautiful
4 spectacle      scale, awe, fantasy, armies or gods
5 skit           dialogue comedy, no narrator
6 action         chase, impact, physical stakes
7 mystery        investigation, clue gathering, answer withheld
```

### Axis B — Story structure [8]
Full definitions in section 4.
```
0 the_rule
1 the_countdown
2 the_escalation
3 the_trial
4 the_trade
5 the_ladder
6 the_defamiliarisation
7 the_mimic
```

### Axis C — Environment base [10]
```
0 suburban_street   1 school_classroom   2 school_hallway   3 bedroom
4 village_square    5 forest_edge        6 small_shop       7 hill_overlook
8 bus_interior      9 rooftop
```

### Axis D — Dressing [6]
```
0 clear_day   1 overcast   2 dusk   3 night_lamps   4 rain   5 snow
```

### Axis E — Architecture flavour [4]
```
0 suburban_brick   1 pastel_toy   2 medieval_wood   3 institutional
```

### Axis F — Palette [7]
Hex values in section 8.
```
0 suburban_day   1 pastel_toy   2 creepy_dusk   3 golden_wholesome
4 midnight_navy  5 rain_cold    6 dual_split
```

### Axis G — Lighting [6]
Settings in section 8.
```
0 FLAT_DAY   1 SOFT_DUSK   2 NIGHT_LAMPS   3 INTERIOR   4 DUAL_SPLIT   5 VOLUMETRIC_BEAM
```

### Axis H — Material theme [6]
See section 8. Changes how the whole world feels without changing any model.
```
0 toy_plastic   1 matte_clay   2 cardboard   3 paper_cutout   4 felt   5 painted_wood
```

### Axis I — Camera language [6]
See section 5. Biggest effect on perceived variety.
```
0 MIXED   1 GROUND_HEAVY   2 FACE_HEAVY   3 WIDE_HEAVY   4 VERTICAL_ONLY   5 DOLLY_LOCKED
```

### Axis J — Antagonist [6]
```
0 abstract_rule       no villain, the law itself
1 looming_giant       oversized, silent, above frame
2 smiling_authority   friendly mask, control underneath
3 peer_bully          social, smaller, cruel
4 institution         king, teacher, guard, council
5 nature_itself       weather, water, growth, decay
```

### Axis K — Signature move [8]
One unusual shot, used 2-3 times, nowhere else.
```
0 orbit_360   1 ortho_gag   2 ground_insert_pan   3 beam_rig
4 crane_reveal   5 split_screen_match   6 whip_pan   7 dutch_hold
```

### Axis L — Caption accent [5]
```
0 yellow   1 cyan   2 lime   3 orange   4 magenta
```
Closest match to the palette accent. Only ONE per video.

### Axis M — Cast archetype [6]
```
0 child_alone       1 siblings          2 parent_and_child
3 group_of_friends  4 old_and_young     5 outsider_arrives
```

Cut speed is DERIVED from genre + structure in section 7. Do not index it.

---

## 4 — STORY STRUCTURES (eight rhythms)

0 **the_rule** — state law, 2-3 proofs, violation, escalating cost, loophole,
twist, wide landing. Even rhythm, accelerate in cost.

1 **the_countdown** — a deadline stated in the first line (a time, a count, days).
Each beat is one increment toward zero. Rhythm tightens steadily. Ends at zero.

2 **the_escalation** — one small absurd thing. Each beat 20% bigger than the last.
No resolution, just a final image of scale. Best as comedy or spectacle.

3 **the_trial** — protagonist accused or tested. Three tests, each harder. Verdict,
and the verdict is unfair. Rhythm is formal and repeated: same shot order each test,
one element changed.

4 **the_trade** — something wanted is offered. Price revealed in three stages, each
smaller than expected, then a fourth larger than expected. Ends on the protagonist
holding the cost.

5 **the_ladder** — protagonist climbs vertically through ONE environment base set.
Each rung is a different height or area of that same set, not a new location.
Example with `suburban_street`: street level, porch, roof, chimney.
The reveal at the top inverts everything below. **Do not request extra sets.**

6 **the_defamiliarisation** — narrator describes ordinary life as if alien. Sleep,
birthdays, doors, phones. Ends by naming the ordinary thing. Flat rhythm, fastest.

7 **the_mimic** — something copies a person. Small wrongnesses accumulate. Final beat
reveals which one was real. Needs two characters in the same clothing colour,
not two rigs.

---

## 5 — CAMERA LANGUAGE (six mixes of the same twelve shots)

Percentages are targets for videos of 40+ shots. For shorter videos see section 6.5.
E eye, L low, H/A high-or-aerial, G ground.

0 **MIXED** — E 55 / L 19 / H-A 19 / G 7. Balanced default.
1 **GROUND_HEAVY** — E 48 / L 22 / H-A 16 / G 14. Tactile, close to objects.
2 **FACE_HEAVY** — E 78 (half of them face_hold or tight_face) / L 8 / H-A 8 / G 6.
3 **WIDE_HEAVY** — E 45 / L 15 / H-A 32 / G 8. Epic; the world dominates.
4 **VERTICAL_ONLY** — E 60 / G 40. See the disabled-shot table below.
5 **DOLLY_LOCKED** — same distribution as MIXED but no static shots anywhere.

### VERTICAL_ONLY disabled shots and substitutes
| disabled | use instead |
|---|---|
| `establish` | `ground_insert` at 28mm, held 2.5s, wide framing of the location |
| `town_breath` | `ground_insert` at 28mm with long tilt-up path, held 3.0s |
| `loom` | `follow` framed low, subject feet in the top third |
| `ortho_top` | `ground_insert` shot straight down at 0.15m |

VERTICAL_ONLY still allows: follow, two_shot, face_hold, tight_face,
ground_insert, orbit, dutch, beam_rig.

If the indexed language conflicts with what the story "needs", keep the indexed one.
Variety beats suitability. That is the point of the engine.

---

## 6 — SHOT VOCABULARY (twelve shots)

Use only these. Lens is fixed. Height and duration vary inside the stated range.

| id | height | lens | movement | duration | use |
|---|---|---|---|---|---|
| establish | A or H | 28-35 | crane 10-30m or drift | 2.0-3.0 | act openings |
| town_breath | H | 35 | slow drift, world visible | 2.0-3.0 | scale, new act |
| follow | E | 35 | track at walk speed | 1.5-2.5 | most common |
| two_shot | E | 35 | static, both subjects | 1.5-2.5 | dialogue |
| face_hold | E | 50 | static or micro push | 1.0-2.0 | emotion |
| tight_face | E | 85 | static | 0.8-1.5 | shock |
| loom | L 0.3-0.5m | 24 | slow tilt up | 1.5-2.5 | threat, power |
| ground_insert | G 0.15m | 28 | static | 2.0-4.0 | abandoned object, SIGNATURE |
| ortho_top | A | ortho 4.0 | static | 1.0-2.0 | gag, prop reveal |
| orbit | E | 35 | 360 around subject | 3.0-6.0 | wonder, reveal |
| dutch | E | 35 | static, 15 degree roll | 1.5-2.5 | something is wrong |
| beam_rig | any | 24 | follow emissive mesh | 2.0-4.0 | flight, force, connection |

### Duration steps
When a range is given, use these three discrete values, indexed by
`(N + shot_number) mod 3`:
- establish 2.0 / 2.5 / 3.0
- town_breath 2.0 / 2.5 / 3.0
- follow 1.5 / 2.0 / 2.5
- two_shot 1.5 / 2.0 / 2.5
- face_hold 1.0 / 1.5 / 2.0
- tight_face 0.8 / 1.1 / 1.5
- loom 1.5 / 2.0 / 2.5
- ground_insert 2.0 / 3.0 / 4.0
- ortho_top 1.0 / 1.5 / 2.0
- orbit 3.0 / 4.5 / 6.0
- dutch 1.5 / 2.0 / 2.5
- beam_rig 2.0 / 3.0 / 4.0

### Parameter variance, per shot
- Distance: follow 2.5/3.5/4.5m, face_hold 1.8/2.2/2.6m, loom 2.0/2.8/3.6m
- Direction: follow = forward / backward / side-track, rotate
- Tilt: establish = crane-down / crane-up / lateral drift, rotate
- Subject side: left third / centre / right third, rotate. Never centre twice in a row.

Lens distribution: 35mm 45% / 50mm 30% / 24-28mm 20% / 85mm 5%

---

## 6.5 — SHOT COUNT AND COMPOSITION

**Shot count is computed, not quoted.**

`n_shots = round(runtime / avg_shot_duration_for_genre)`

Examples:
- 28s at 2.4s avg = **12 shots**
- 60s at 2.0s avg = **30 shots**
- 120s at 2.4s avg = **50 shots**

**Composition minimums apply to every video regardless of length:**
- `ground_insert` — at least 2
- `face_hold` or `tight_face` — at least 3
- `follow` — at least 2
- at least 4 distinct shot types in the whole video

**Percentage targets from section 5 apply only when n_shots >= 40.**
Below 40 shots, satisfy the minimums first, then fill the remainder with `follow`,
`two_shot` and `face_hold` to reach n_shots.

**Duration must sum to runtime.**
`sum(all shot durations)` must equal `runtime` within 0.10s.
Adjust the final shot to close any gap.
`cut_at` for shot n = sum of durations of shots 1..n-1.
Then nudge `cut_at` to the nearest word start in `words.json`.

---

## 7 — RHYTHM AND CUT SPEED

| genre | avg shot | range |
|---|---|---|
| skit | 1.4s | 1.0-1.8 |
| horror | 2.0s | 1.8-2.2 |
| action | 2.0s | 1.8-2.4 |
| eerie | 2.3s | 2.0-2.6 |
| mystery | 2.4s | 2.2-2.7 |
| wholesome | 3.0s | 2.7-3.4 |
| bittersweet | 3.6s | 3.2-4.4 |
| spectacle | 4.0s | 3.0-5.0 |

Every genre in Axis A has a row above. There is no separate "default" genre.

Structure modifiers, applied on top of the genre range:
- the_countdown — tighten 10% per beat
- the_escalation — tighten 15% per beat
- the_defamiliarisation — flat, no acceleration
- the_mimic — loosen 10% per beat, slowest ending
- the_rule — accelerate in cost, loosen at landing
- the_trial, the_trade, the_ladder — follow the genre range throughout

Landing rule: the last shot is the widest available in the chosen camera language,
held 1.5x the average shot duration.

Rhythm rules:
1. Write the height sequence as letters FIRST. Check no run exceeds 5.
2. Blocks of 3-5 same-height shots are correct. Never alternate mechanically.
3. Aerial and high shots appear ALONE, one hit, then back.
4. One movement per shot. Never two.
5. Camera matches subject speed exactly when tracking.

---

## 8 — LOOK

### Lighting [6]
- FLAT_DAY — Sun 3.0, 45 degree elevation, warm white, ambient 1.0, no volumetrics
- SOFT_DUSK — Sun 1.5 warm orange, ambient 0.4, light fog
- NIGHT_LAMPS — Sun 0.08, warm point lights 200W per lamp, ambient 0.1
- INTERIOR — one area light through window plus bounce, no sun
- DUAL_SPLIT — two suns plus gradient sky-dome mesh. Never split the world shader.
- VOLUMETRIC_BEAM — base preset plus one visible light cone for emissive meshes

One key light. One fill. Never three.

### Palette [7]
| id | sky | ground | wall | accent | sat |
|---|---|---|---|---|---|
| suburban_day | #87CEEB | #6B8E4E | #C4A484 | #E8A87C | high |
| pastel_toy | #BFE3F5 | #A8D5A2 | #F5D5C8 | #FFB86B | very high |
| creepy_dusk | #2B2B3D | #3D3A42 | #4A3B52 | #8B6F5C | low |
| golden_wholesome | #FFD59E | #7FB069 | #E8A87C | #FFF3C4 | high warm |
| midnight_navy | #0B1026 | #1B2A4A | #3D5A80 | #6FA8DC | low cool |
| rain_cold | #8FA5B5 | #6E7B85 | #A8B5BE | #D6E4EC | desaturated |
| dual_split | warm #FFB86B / cool #4A6FA5 | — | — | #FFFFFF | extreme |

### Material theme [6]
Same geometry, completely different channel feel.
- toy_plastic — roughness 0.45, slight gloss, high saturation, 0.025 bevel, rounded
- matte_clay — roughness 0.9, muted 20%, 0.03 bevel, soft edges, tiny surface noise
- cardboard — roughness 0.95, brown-shifted palette, flat layers, 0.01 bevel
- paper_cutout — roughness 1.0, flat 2-tone, strong outline shader, 0.0 bevel, no cast shadows
- felt — roughness 1.0, pastel desaturated 15%, 0.04 bevel, fuzzy noise normal
- painted_wood — roughness 0.75, wood grain on walls only, brush streaks, folk palette

Universal: flat colour base only. No PBR sets. No normal maps except the theme's noise.
Emissive only for UI, beams, lamps, eyes.
Scale: door 2.0m, character 1.7m, room 4x4m, house 6x6m.

---

## 9 — CHARACTERS

- One rig family. R6 proportions. Rigid limbs.
- 8 clips: idle walk run reach point sit fall climb
- 6 face decals: neutral happy sad shocked angry crying
- Cast archetype from Axis M. Max distinct characters:
  child_alone 3 / siblings 2 / parent_and_child 2 / group_of_friends 5 /
  old_and_young 2 / outsider_arrives 4
- All characters must be keys in `manifest.json` under `characters`.
  If you need more than exist, reuse with a different clothing colour, and say so.
- Background NPCs: 6 rigs instanced, randomised clip start frame. Crowds 30-100.
- Never animate a face with bones. Never blink smoothly. Swap the decal.

---

## 10 — DIEGETIC UI (pick ONE, in the world not on top)

In 19 of 21 reference videos. Highest-value visual system. Index by N mod 5.
```
0 billboard_icons     sprite above head, tracks to bone, one state variable
1 billboard_text      floating words showing thoughts or lies
2 physical_counter    mesh on wrist or wall with a number texture
3 emissive_mesh       beam or string between two things (curve plus bevel)
4 in_world_sign       the rule written on a wooden sign inside the scene
```
If variant 4 is chosen, `sign_wood` must exist in the manifest. If not, use variant 2.

---

## 11 — CAPTIONS

- Bottom-third or centre. One word visible at a time.
- Bold condensed sans. ALL CAPS or Title Case. Never italic.
- White fill, black stroke 6-8px.
- ONE accent colour (Axis L). Stressed words only, max 2 per sentence.
- Word appears at its start, disappears at its end.
- Never cover a face. Numbers and names take the accent. Filler never does.

---

## 12 — AUDIO

### Sync contract
1. `cut_at` = the start of a word in `words.json`. Never mid-word.
2. Camera move duration == shot duration exactly.
3. The reveal lands on the word that names the thing revealed.
4. The expression change lands on the word that states the emotion.
5. The action peak lands on a stressed word, never a filler word.
6. First SFX of a shot plays on its first frame.
7. Captions generated from the same `words.json`. Never retyped.

### Voice register
| genre | words/sec |
|---|---|
| horror, eerie | 2.3-2.7 |
| mystery, action | 2.4-2.8 |
| wholesome, spectacle | 2.5-3.1 |
| skit | 3.5-4.0 |

### Layer
- One music bed. Swells in cost. Drops to silence at the twist. Returns at landing.
- One SFX per cut maximum: whoosh on movement, thud on impact, click on reveal, bell on time.
- One 1-2 second silence before the twist makes it land.

---

## 13 — OUTPUT FORMAT

After the seed code, output exactly this JSON. Field names are read literally by
`build_scene.py`. Do not rename them.

```json
{
  "seed": "HILL-OVERLOOK-MATTE-CLAY-00",
  "genre": "bittersweet",
  "structure": "the_trade",
  "rule": "One sentence stating the impossible law.",
  "motif": "bench",
  "environment": {"base": "hill_overlook", "dressing": "clear_day", "flavour": "pastel_toy"},
  "palette": "golden_wholesome",
  "lighting": "SOFT_DUSK",
  "theme": "matte_clay",
  "camera_language": "FACE_HEAVY",
  "antagonist": "abstract_rule",
  "cast": "old_and_young",
  "signature_move": "ground_insert_pan",
  "diegetic_ui": "in_world_sign",
  "caption_accent": "orange",
  "cut_speed": "bittersweet",
  "runtime": 28.0,
  "n_shots": 12,
  "shots": [
    {"n": 1, "type": "ground_insert", "height": "G", "lens": 28, "dur": 2.5,
     "cut_at": 0.0, "word_in": 0, "word_out": 7,
     "subject": "bench", "move": "static", "dist": 0, "side": "left"},
    {"n": 2, "type": "face_hold", "height": "E", "lens": 50, "dur": 2.0,
     "cut_at": 2.5, "word_in": 7, "word_out": 13,
     "subject": "kid_a", "move": "static", "dist": 1, "side": "centre"}
  ]
}
```

Then output:
1. The height sequence as letters
2. All section 14 answers
3. One section 16 line

---

## 14 — SELF-CHECK

Answer all thirteen.

1. What is N? Show the index computation for each axis.
2. Does any axis pick appear in the last 3 ledger entries? Must be no.
3. What is n_shots? Show the formula and the result. Does sum(dur) equal runtime
   within 0.10s?
4. Height sequence? Any run over 5?
5. Are the composition minimums from 6.5 all satisfied?
6. Every cut on a word boundary? What percentage?
7. Average shot duration inside the genre range?
8. Does the structure's rhythm rule show in the durations?
9. Does the reveal land on the word that names it?
10. Is every `subject` a key in `manifest.json`? List any `missing` flags.
11. One diegetic UI variant, in the world, not on top?
12. One accent colour, stressed words only?
13. Any dissolve, fade or wipe? Must be no.

---

## 15 — FAILURE MODES

- X Choosing an axis option because it "fits better" instead of indexing it
- X Skipping the ledger read
- X Inventing an asset name that is not in `manifest.json`
- X Renaming a field in the section 13 schema
- X Cutting on a timer or music beat instead of words
- X One long continuous camera move instead of many cuts
- X Rigged facial animation or lip sync
- X Depth of field blurring the world
- X Fade to black between scenes
- X Three-point lighting or rim lights
- X Same camera height more than 5 shots in a row
- X PBR textures, normal maps, shiny materials
- X Captions showing a full sentence
- X Gore or blood. This genre is dread, not violence.
- X Reusing last video's palette, rule, motif, environment or theme
- X More than one accent colour
- X Panning and zooming in the same shot
- X Requesting extra sets for the_ladder
- X Using a disabled shot under VERTICAL_ONLY

---

## 16 — LEDGER (read at start, append at end)

One line per video:

```
N | seed | genre | structure | env | theme | camera_lang | palette | rule (short)
```

Existing entries:

```
(none yet)
```

---

## 17 — QUICK CARD

```
SHOTS       n_shots = runtime / avg_shot_for_genre
            28s video = about 12 shots
MINIMUMS    2 ground_insert, 3 face_hold-or-tight, 2 follow, 4 distinct types
SUMDUR      sum(dur) must equal runtime within 0.10s
RUNTIME     25-35s early, up to 3:00 mature
CUTS        100% hard, on words, never mid-word
HEIGHTS     by camera language (section 5), never more than 5 in a row
LENSES      35 (45%) / 50 (30%) / 24-28 (20%) / 85 (5%)
FACES       texture swap, 6 decals, no bones
DOF         off
LIGHTS      one sun + one fill
MATERIALS   flat colour + theme from Axis H
CAPTIONS    one word, bold, black stroke, one accent
PIPELINE    SKILL.md -> shots.json -> build_scene.py -> PNG -> ffmpeg -> mp4
ALWAYS      read manifest.json and words.json first
NEVER       fades, lip sync, PBR, invented assets, axis repeat within 3 videos
ENGINE      index = N mod L. Do not choose.
```

---

## 18 — CHANGELOG v2.0 to v2.1

1. Shot count is now computed from runtime, not quoted as 26-80.
2. Composition minimums separated from percentage targets; percentages apply at
   40+ shots only.
3. the_ladder now uses one environment at multiple heights, not extra sets.
4. VERTICAL_ONLY now lists its four disabled shots and their substitutes.
5. Added section 0.5 requiring `manifest.json` and `words.json`.
6. Cooldown rule corrected; dead "3 or fewer" branch removed; loop guard added.
7. Seed code format specified; underscores become hyphens.
8. "default" removed from the cut speed table; every Axis A genre now has a row.
9. Duration steps added as discrete values so durations are reproducible.
10. Sum-of-durations and cumulative `cut_at` rules added.
11. Self-check expanded to thirteen questions.
12. Failure modes extended.

---

## 19 — CHANGELOG v2.1 to v2.2

1. Added section 0.6: the four-step pipeline from this file to a finished video.
2. Added the shot type to builder function table, with a rule that an unknown type
   must fail loudly rather than silently substitute.
3. Stated explicitly that this file contains no models and no Blender code.
4. Noted that a manifest lists what the builder script can generate from code,
   not downloaded files.
5. Added the hard rule that section 13 field names are read literally.
6. Added pipeline line to the quick card.
7. Added "renaming a field" to failure modes.
