# Live Performance Integration: Samples, DJ Streaming, and AI Apps

Goals
- Use real samples from Ableton Note and other sources mid set.
- Integrate streaming/DJ apps in a legally compliant way with tempo sync.
- Enable AI-generation apps without synthetic/mocked data, respecting app ToS.
- Keep everything deterministic, privacy-preserving, and grounded in local artifacts.

## Architecture Overview
- Tempo sync: `Ableton Link` as the master clock across apps (Ableton Live, DJ app, Strudel/SuperCollider).
- Audio routing: macOS aggregate/loopback devices (e.g., `BlackHole 2ch/16ch`) to move audio between apps.
- Sample ingestion: export samples to a watched folder, indexed by `scripts/watch_samples.py`.
- Generative layer:
  - Local: Strudel/TidalCycles patterns and SuperCollider synths.
  - External apps: Loopback audio from AI apps to Live; resample and capture.

## Ableton Note Samples (Deterministic)
1. Export samples/clips from Ableton Note to a local folder (e.g., `data/samples/note`).
   - On iOS, use Files/iCloud/Dropbox to place audio on your Mac.
   - Avoid cloud APIs for automation; keep manual export for legal clarity.
2. Run the watcher to index new audio deterministically:
   - `python scripts/watch_samples.py --watch-dir data/samples/note --output data/processed/samples/index.json`
3. In Ableton Live:
   - Add `data/samples/note` to Places.
   - Drag indexed samples into your set. The index is a convenience; Live uses the real files.

## Streaming + DJing Services (Compliance-first)
- Choose a DJ app that supports both streaming services and Ableton Link:
  - `Algoriddim djay Pro` (macOS) supports TIDAL/Beatport/SoundCloud and Ableton Link.
  - `Serato DJ Pro` supports Link in some configurations; verify current support.
  - Always follow service ToS; do not record or redistribute streams if prohibited.

Setup (macOS):
1. Install `BlackHole` (loopback driver). Create an aggregate device in Audio MIDI Setup if needed.
2. In the DJ app:
   - Enable `Ableton Link` and join the session.
   - Output audio to `BlackHole` or an aggregate device.
3. In Ableton Live:
   - Enable `Link` in the top bar.
   - Create an `Audio In` track: set input to `BlackHole` channels.
   - Monitor or resample as needed (respect ToS).

Benchmark checklist:
- Link sync stability under tempo changes and nudge operations.
- Audio roundtrip latency (DJ app → loopback → Live monitor). Aim < 15–20 ms.
- No dropouts under load (CPU/memory headroom).

### Optional: Streaming-Responsive Tempo via SuperCollider (Analysis-only)
Purpose: derive a local tempo estimate from looped streaming audio without recording/saving. Use this to guide Strudel/Tidal performance decisions.

Steps:
1. Route DJ app output to a virtual device (e.g., BlackHole). Confirm meter activity in macOS Audio MIDI Setup.
2. Set SuperCollider input device to the same virtual device:
   - `Server.default.options.inDevice = "BlackHole 2ch";` then reboot server.
3. Open and evaluate `docs/compositions/sclang_onset_clock.scd` in SuperCollider.
   - Watch the post window for `BPM estimate` and `onset` logs.
4. Use the BPM to adjust `.fast/.slow` and cue timing in your Strudel session.

Notes:
- This is analysis-only; nothing is recorded or saved.
- Onsets work best with clear transients; if the stream is sparse, reduce `thresh`.
- For Link-first setups, prefer the DJ app’s Ableton Link as master tempo when available.

## AI Music Generation Mid Set (Local-first)
Preferred local options (no synthetic data, real outputs):
- `Strudel/TidalCycles` patterns (browser or local) → audio/MIDI into Live.
- `SuperCollider` (sclang) for on-the-fly synthesis → audio routed into Live.

External AI apps (cloud/desktop):
- Respect app ToS; if live rendering is allowed, route audio via `BlackHole` into Live.
- Avoid downloading/automating without official APIs and permissions.

Operational workflow:
1. Generate a short loop (4–16 bars) in the AI app.
2. Route its audio into Live via loopback; capture to a new clip.
3. Optionally export to `data/samples/ai` and let the watcher index the file.

Latency and reliability considerations:
- Cloud generation may have seconds of latency; queue transitions accordingly.
- Prefer local generative tools for low-latency improvisation.

## Benchmarks and Assessment
Artifacts:
- `data/processed/samples/index.json` — live sample index (count, updated_at).

Operational checks:
- Sample detection latency: time from file creation → index update.
  - Expect ~2–3s at `--interval 2`. Reduce interval if needed.
- Link sync: drift over 10 minutes of performance (record tempo deviations).
- Audio routing: measure roundtrip latency using a transient click track.

Acceptance criteria:
- Watcher indexes only real files; no synthetic entries.
- Detected samples are accessible in Live via Places.
- Link keeps tempo stable between Live and the DJ app.
- Audio routing achieves stable, low-latency monitoring without dropouts.

## Best Practices
- Legal compliance: never record/redistribute streaming content against ToS.
- Privacy: all processing is local; do not upload samples without consent.
- Reliability: keep loopback routing simple; prefer 2ch unless multichannel is required.
- Versioning: keep integration notes in repo docs and update after each major run.