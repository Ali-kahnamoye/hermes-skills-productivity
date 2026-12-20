# Video kit for a hiring-assessment submission

Use when the brief asks for a recorded video, usually "6–8 minutes, screen plus
camera." The deliverable is the production kit; the candidate must be on
camera in the final file. Never render a synthetic presenter and call it the
candidate.

## What the kit contains

- `video-script.md` — timed script with the exact spoken lines, slide/time map,
  and `FILL IN` spots for facts only the user knows (bio, one piece of proof,
  why-company, salary expectation). Never include current or most recent pay.
- `slides.html` — one self-contained 16:9 HTML deck showing the actual
  submission work. Keyboard: `←`/`→`/Space`, `Home`/`End`, `F` fullscreen. Add
  a `?capture=1&slide=N` mode that renders exactly one slide with HUD hidden,
  for screenshotting. Let the small navigation HUD auto-hide after about 2 s.
- `walkthrough-reference.mp4` — optional; watermarked `REFERENCE CUT — NOT FOR
  SUBMISSION` across the top of every slide. Useful for timing and rehearsal;
  not submittable. A 90-second silent opener prompt card can lead it.
- `README.md` — in the user's language: files, the `FILL IN` list, record
  steps, upload and private-window test, and what only the user can supply.

## Script budget and beats

- Spoken word count / 140–150 wpm gives the runtime. A 6–8 minute brief fits
  about 900–980 spoken words including a ~150–180 word opener template; reserve
  buffer for pauses and the user's filled-in lines.
- Mark optional sentences the user can drop if running long.
- The brief's required beats go in explicitly: opener (who you are, why this
  role/company, salary expectation), the hardest decision and why, one choice
  in the deliverable, and how a conflicting note was handled.
- Put "do not state current or most recent compensation" on the script header
  and on the opener prompt card.
- Map every section to slide numbers and time ranges; include a run-through
  checklist with a runtime window, camera placement, and a private-window
  upload test.

## Deck build and layout QA

- Use the actual submission text; do not paraphrase the counts or salary
  numbers on slides. Use system serif/sans fonts so the file works offline.
- Size type with `vw`/`vh`; first drafts around 1.0–1.2vw body fill only about
  40–45% of a 1080p canvas and look top-heavy. Target text-node coverage of
  roughly 65–90% of the slide height: increase dense-slide type, and vertically
  center short lists/cards with `justify-content:center` or
  `align-items:center`.
- Verify layout in a real browser, not by eye alone. Use browser CDP
  `Emulation.setDeviceMetricsOverride(width, height, deviceScaleFactor=1)` and
  measure every text node with a `TreeWalker(SHOW_TEXT)` + `Range`
  `getClientRects()`; flag any rect outside the frame. Check at 1920×1080,
  1366×768, and 2560×1600. Do not trust a flex/grid container's bottom: a
  growing container stretches to the slide bottom and hides underfill.
- For a visual spot check, downscale frames to about 480×270 JPEG first.

Rendering clean slide frames on Windows with Chrome:

```bash
CHROME="/c/Program Files/Google/Chrome/Application/chrome.exe"
"$CHROME" --headless=new --disable-gpu --hide-scrollbars \
  --force-device-scale-factor=1 --window-size=1920,1080 \
  --user-data-dir="C:/ProgramData/hermes/tmp/chrome-shots" \
  --screenshot="C:/Users/<user>/Desktop/project/assets/shots/s03.png" \
  "file:///C:/Users/<user>%60/Desktop/project/slides.html?capture=1&slide=3"
```

- A backtick in the Windows username must be `%60` in the file URL and escaped
  or single-quoted in bash paths.
- Each headless Chrome launch can take several seconds; render a few slides per
  command call rather than a long loop that hits the command timeout.

## Reference-cut audio and assembly

- On Windows, if no configured TTS provider is available, `System.Speech` works
  offline. Use PowerShell: `Add-Type -AssemblyName System.Speech`,
  `SpeechSynthesizer`, voice `Microsoft David Desktop`, `Rate = 0` (about 145
  wpm; 2 is around 190–200 wpm), output to 48 kHz/16-bit/mono WAV. Write one WAV
  per text section, then measure with `ffprobe` or `wave`.
- Build one continuous narration WAV: 90 s silence for the opener card, then
  section WAVs separated by about 0.35 s gaps, plus a short tail. Derive slide
  durations from actual WAV durations; for sections covering two slides, split
  by character offset at a sentence cue. Keep video segment durations equal to
  audio segment durations so nothing drifts.
- Burn the reference watermark into the PNGs with PIL (top-centre, 17 px bold,
  alpha ≈165, white on dark slides, navy on light) before assembling. Put the
  opener card first for 90 s, then slide 1..N.
- Assemble with an ffmpeg concat list of `file`/`duration` pairs and the
  narration WAV:

```bash
ffmpeg -y -f concat -safe 0 -i slides_concat.txt -i narration.wav \
  -vf fps=30,format=yuv420p -c:v libx264 -preset medium -crf 20 \
  -c:a aac -b:a 160k -shortest -movflags +faststart walkthrough-reference.mp4
```

- Verify with `ffprobe` (streams, 1920×1080, 30 fps, runtime inside 6–8 min) and
  extract frames at section boundaries to confirm the right slide lines up.

## Recording handoff

- In the README: open `slides.html` in Chrome, `F11`; keep the camera bubble
  bottom-right; speak the 90-second opener on camera, then share the deck on
  slide 2 and advance with arrow keys; aim for 6:00–8:00 total.
- Check the recorder's time cap before relying on free tiers; a 6–8 minute brief
  outgrows some. Upload to YouTube (Unlisted/Public) or Drive, open the link in
  a private/incognito window, then paste it into both `submission.md` and the
  form field. Offer to edit the user's raw clip.
