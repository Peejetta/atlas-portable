# MoneyPrinterTurbo vs agent v2 (13 Nov 2026)

Fair head-to-head. Same approved script, same PJ cloned voice, same 9:16 format, same captions. Nothing posted.

## Voice
- ElevenLabs cloned voice "PJ" (`nKogEadKkOpHuYJSx0e4`), model `eleven_v4` only, one take.
- 394 characters, 26.75s, saved as `voice.mp3`.
- Word timings from faster-whisper (hook retimed with a first-4s pass because the full-file pass dropped the opening line). Text normalized back to the approved script.

## Version A (MoneyPrinterTurbo)
- Used `--custom-audio-file` so MPT did not generate its own TTS.
- MPT skipped its own subtitles (custom audio + `subtitle_provider=edge`). Shared Montserrat captions were burned on afterwards, same style as B.
- No background music (`--bgm-type none`).
- LLM search terms (from the script, OpenRouter): "AI voice cloning", "voice synthesis tutorial", "ElevenLabs voice AI", "generate voice model", "record voice for AI".
- Downloader filled the duration from the first term only. All four clips are Pixabay results for "AI voice cloning":
  1. 186714, creator u_a5gxzma1ko: dramatic sunset / god rays over an autumn landscape (0-7s)
  2. 167569, creator u_u386ttri6j: rainy bamboo porch with a lantern, tea set and book (7-14s)
  3. 198802, creator Hid111: alpine boardwalk through a meadow to a cabin (14-21s)
  4. 182634, creator SabbirShowBiz: golden ginkgo tree in a temple courtyard (21-27s)
- None of the footage is about voice cloning or ElevenLabs. That is what MPT actually picked.

## Version B (agent)
- Dark typography cards in the That AI Bloke style (Montserrat Alternates, gold accent).
- Illustrated step cards (mic / upload icons drawn in code, older-model vs v4 comparison). No fake ElevenLabs screenshots; none were on the box.
- "AI-cloned voice" label under the brand mark.

## Comparison video
- Title: "Same script. Same voice. Who made it better?" (notes the voice is an AI clone)
- A label (MoneyPrinterTurbo) + version A
- B label (My AI agent) + version B
- End: "Which one won? Comment A or B"
- 61.93s, 1080x1920, 30fps. Title / labels / end are silent. A and B use the same voice track; volumes match.

## Affiliate
Not signed up. A draft application exists at `/workspace/thataibloke/content/drafts/affiliate-applications-elevenlabs-gamma-descript.md`, but it was never submitted. No affiliate link should be used until PJ applies, is approved, and has a link. ElevenLabs also requires disclosure in the video itself, not only in the caption.
