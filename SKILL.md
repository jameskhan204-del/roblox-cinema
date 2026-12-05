# SKILL — Roblox-style Blender shorts

Read this before writing or changing any scene script.

## 1. Pipeline rules

- Never render in the assistant workspace. It is 128 MB; a frame sequence is 150 MB+.
- Frames go to /tmp/frames/. Never the repo, never inside the workspace.
- Only code and small preview PNGs enter the repo.
- Video output is a GitHub Release asset, never a git commit.
- Engine: BLENDER_WORKBENCH for animation. About 0.3 s per frame, flat shading suits
  blocky geometry better than noisy Cycles at low samples.
- Use CYCLES only for a single hero still, never a sequence.
- View transform: Standard. Never Filmic, it desaturates the palette.

## 2. World scale

1 Blender unit = 1 metre. Obey real height.

- Adult character 1.75
- Child character 1.35
- Door opening 2.00
- Single-storey wall 3.40
- Roof ridge above wall +2.00
- Pavement 0.15
- Bench seat 0.45

A door under 1.8 m is the most common tell that a scene is wrong.

## 3. Layout

- Road runs along Y, centre line x = 0, width 8.
- Pavement centres x = +/-5.5, width 3.2.
- Houses face the road, door offset toward it.
- Never place two objects at identical coordinates. Overlapping faces cause
  z-fighting stripes.

## 4. Palette - linear RGB, not sRGB

- road .13 .13 .15
- walk .55 .53 .50
- grass .28 .46 .20
- wallA .82 .68 .52 warm stucco
- wallB .68 .76 .84 pale blue siding
- roof .38 .24 .22
- wood .45 .31 .20
- skin .86 .69 .55
- shirt .16 .40 .72
- red .78 .14 .14 hero prop

The hero prop is the only saturated red in frame.

## 5. Lighting

- One sun, energy 4.0, angle 4 degrees, rotation (52, 0, 38).
- World background strength 0.30 to 0.35. Higher washes out shadows.
- Sky .42 .66 .86.
- No point lights for daylight. One sun per scene.

## 6. Shot grammar

- EST establishing, cam height 8.5, distance 22, lens 35
- MED medium, 1.5, 3.5, 35
- CU close-up, 1.6, 1.2, 50
- INS insert prop on ground, 0.18, 1.4, 28
- OTS over the shoulder, 1.55, 2.2, 40
- LOW low angle, 0.35, 2.8, 24
- POV point of view, 1.6, 0.6, 24
- TRK tracking side on, 1.2, 4.0, 50

Aim with a TRACK_TO constraint at an empty. Never set camera rotation by hand.

## 7. Timing

- 24 fps. One beat is 0.4 s, about 10 frames.
- Insert 1.2 s, close-up 1.5 s, medium 2.0 s, establishing 2.5 s.
- A 25 s short is 8 to 10 shots. Past 12 it feels frantic.
- Cut on the beat. Cut mid-motion only if the motion is a fall.

## 8. Movement

Blocky characters animate by transform, not by rig.

- Walk: 8 frames, legs alternate +/-12 degrees, torso bobs 0.04.
- Reach: arm rotates 70 degrees over 6 frames.
- Fall: body rotates 85 degrees about X over 10 frames, no bounce.
- Keep interpolation linear. Bezier easing looks wrong on low-poly forms.

## 9. Output

- Frames 720x1280 PNG, RGB not RGBA.
- ffmpeg -framerate 24 -i /tmp/frames/%04d.png -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart out.mp4
- pix_fmt yuv420p is required or phones refuse to play it.
- Contact sheet per shot, 6 frames wide, into preview/.

## 10. Naming

- shot_CODE_NN.py for shot scripts
- preview/SEQ_contact.png for contact sheets
- SEQ_vN.mp4 for release assets

## 11. Check these first when something looks wrong

1. Door under 1.8 m - looks like a dollhouse
2. World strength above 0.5 - washed out
3. Filmic transform - palette turns grey
4. Two objects at one coordinate - z-fighting
5. Camera rotation set directly - subject drifts
6. RGBA PNGs - encoder fails

## 12. When asked for a new scene

1. Read this file.
2. Write the scene as pure Python. No .blend file.
3. Render one low-resolution contact sheet first.
4. Report its path before attempting full animation.
