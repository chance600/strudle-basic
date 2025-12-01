Samples for the D minor cinematic set

Folder structure
- Place authentic audio files inside bank folders under this directory.
- Example banks: `strings/`, `choir/`, `808/`, `nature/`, `perc/`.
- Files should be audio types like `.wav`, `.aiff`, `.flac`, `.mp3`, `.m4a`, `.ogg`, `.aac`.

SuperCollider loading
- In SuperCollider: `~dirt.loadSamples("/absolute/path/to/docs/compositions/samples");`
- The immediate subfolder name becomes the bank name used in Tidal (`s "<bank>"`).
- Sample index (`n`) follows alphabetical file ordering within the bank.

Manifest
- Generate a deterministic manifest: 
  `python scripts/generate_samples_manifest.py --samples-dir docs/compositions/samples --output docs/compositions/samples_manifest.json`
- The manifest only records files that exist locally and includes suggested `s` and `n` ranges.

Tidal usage example (once samples are loaded)
- `d10 $ s "strings" # n "0 1 2" # slow 2`
- `d11 $ s "choir"   # n "0*4"   # room 0.7 # lpq 0.2`

Notes
- Keep names descriptive to help automated selection (e.g., `strings/violin_legato.wav`, `nature/birds_morning.wav`).
- No synthetic entries are added; scripts only use real files present on disk.