# Part 1 v2 + Part 2 v1 shared style recipe

Studied live files `part1/part1-v2.mp4` (42.50s) and `part2/part2-v1.mp4` (63.00s), a frame every 2s, plus `/tmp/p1v2/build_v2.py` and `/tmp/p2v1/build.py`.

## Format
- 1080×1920, 30fps, 9:16. Mux: libx264 CRF 17 medium, yuv420p, AAC 160k / 48 kHz stereo.
- Colour: background RGB (11, 13, 18), accent gold (245, 193, 92), white (255, 255, 255), muted (200, 204, 212).
- Type: Montserrat Alternates ExtraBold (headlines, captions, badge) and Bold (handle, subtitles).

## Backgrounds and motion
- Full-bleed cinematic stock b-roll is the default language: hands on a keyboard, laptop/research desk, phone, code screens, AI-network close-ups (plus Part 2 extras: writing, clock).
- Each clip is a tight 9:16 crop with a slow Ken Burns push (zoom0 ≈ 1.05–1.38 → zoom1 a little tighter), graded slightly dark (brightness about −0.06 to −0.30), contrast ≈ 1.08–1.18, saturation often pulled back (0.45–0.95).
- Visual cut every ~1.5–2.5s. Longer beds (3–6s) only when a typography card needs to sit still.
- Screen content (a phone chat, a code editor) is a short full-bleed insert with the same crop/grade/zoom — never a device mockup or rounded card floating on a flat dark canvas for the whole video.
- End card bed: the AI-network stock, pushed darker (brightness −0.28, sat 0.35) with a (11,13,18) veil at alpha 150. The “AI” tile stays faintly visible behind the type.

## Captions (lower third)
- Karaoke phrases synced to the voice, held ~0.12s after the last word.
- ExtraBold 62, wrap width 920, line height 86, centred, baseline around y = 1560 (H − 360).
- Current word = gold; other words = white. Black stroke width 7, stroke alpha 230.
- A 420px bottom gradient bar (black, alpha easing up to 200) sits under the words. No opaque rounded pill and no reserved empty band.
- Captions stay up during the start of the end card (“This is part N of 5”) and drop once “Follow for Part N+1” typography takes over.

## Mid typography and cards (second layer)
- A second type layer sits mid-frame (around y = 520–820), at the same time as the lower-third captions.
- Hook (0.00–2.20): huge gold “DAY N” (size ~210) at y ≈ 560, plus a 2-line white ExtraBold 52 hook under it; slight punch-in scale on open. Badge is hidden for the first 0.20s so the day title owns the open.
- Later punches: ExtraBold 58–72, white or gold, stroke 7–8, pop-scale (~0.28–0.34s) and short fade in/out.
- Graphic language: gold-outlined dark rounded cards (fill ≈ 16,18,24 at ~230 alpha, gold stroke 5, radius 36); gold-lit agent/step cards; small gold-outline pills for lists; circled gold step numbers. Cards sit over darkened code or stock, not on a solid empty canvas.

## Badge
- “PART N OF 5”, ExtraBold 28, gold type, dark pill fill (11,13,18, 210), gold outline width 3, radius 20.
- Centred at y = 118 from t = 0.20 until the end-card cut. On the end card the badge is larger (size 30, more padding) and sits at y = 430.

## End card (identical layout, next-part number changes)
- Starts on “This is part N of 5.” (Part 1 at 36.56s, Part 2 at 56.98s) and runs ~6s.
- Sequence: darkened AI-network bed + veil + badge at y = 430 + gold “@thataibloke” (Bold 40 at y = 980). After ~1.7s, “Follow for / Part N+1” (ExtraBold 72, white, two lines, stroke 6) pops at y = 820 and the handle drops to y = 1180, Bold 44, gold.
- Lower-third captions can still show the “This is part N of 5” line; they are gone once the Follow lockup is on.

## Audio
- Voice only, no music. Quiet pink-noise whoosh (0.16s, highpass 180 / lowpass 1400, volume 0.09, mix 0.85) on major cuts, not on every clip change.
- Loudness in the same neighbourhood: Part 1 mean −27.9 dB / max −5.1 dB; Part 2 mean −28.8 dB / max −6.7 dB.

## Intro hook frame
- Same opening shot in both: a tight, darkened crop of the research-laptop stock (focus_x 0.38, y_bias 0.78, zoom0 1.38 → 1.52, dark −0.16), 2.20s, with DAY N + hook line over it, then a cut to typing hands.
