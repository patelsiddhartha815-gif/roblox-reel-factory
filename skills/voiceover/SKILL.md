---
name: voiceover
description: "Make a voiceover for an edit, and get the word-level timings that captions and kinetic text need. Text or a document (txt/md/pdf/docx) → a 48 kHz WAV at a set loudness, through Groq Orpheus, ElevenLabs or Google Neural2. Also transcribes any audio or video with Groq whisper (SRT + word timings), runs the music-check that proves a downloaded song section has no spoken promo in it, and mixes music under a voice with real sidechain ducking. Use when the owner wants a VO, narration, commentary track, captions/SRT, a transcript, word timings for text pops, or music ducked under a voice. Triggers: 'voiceover', 'VO', 'narration', 'awaaz', 'captions', 'subtitle', 'SRT', 'transcribe', 'song me koi bol to nahi', 'music voice ke neeche'."
license: Apache-2.0
metadata:
  author: "adapted for {BRAND} from sanjay3290/ai-skills (elevenlabs + google-tts)"
  version: "1.0-polyframe"
---

# voiceover

One CLI — `scripts/vo.py` — for the audio jobs that sit around an edit. Upstream
was two skills (`elevenlabs`, `google-tts`) that each wrote an MP3 to
`~/Downloads` and stopped there. This one writes **48 kHz mono WAV at a chosen
LUFS**, straight into a project's `assets/`, and adds the two things the owner's
pipeline actually needs next: word timings and ducking.

Stdlib + ffmpeg. No pip install. Works with `polyframe-edit` — that skill owns
the cut and the beat grid; this one owns voice and transcript.

## Backends

| Backend | Model | Key | State on this PC |
|---|---|---|---|
| `groq` | `canopylabs/orpheus-v1-english` | `GROQ_API_KEY` | **key already set**; needs one terms click (below) |
| `elevenlabs` | `eleven_multilingual_v2` | `ELEVENLABS_API_KEY` | set 15 Dec 2026 (free plan; story voice = Callum, eleven_v3) |
| `google` | Neural2 / WaveNet / Studio | `GOOGLE_TTS_API_KEY` | not set |
| transcription | `whisper-large-v3` (Groq) | `GROQ_API_KEY` | **verified working** |

`--backend auto` prefers ElevenLabs (best voice), else Groq, else Google.

**One-time, before the first VO:** open
<https://console.groq.com/playground?model=canopylabs%2Forpheus-v1-english> and
accept the model terms. Groq's own API says `model_terms_required` until that
click; `vo.py` prints that exact link when it hits it. Nothing else to set up —
the key on this machine already works.

## Commands

```powershell
# voiceover
vo.py speak --file script.md --out assets\vo.wav --backend groq --voice dan
vo.py speak --text - --out vo.wav --lufs -14 --trim       # stdin, louder, no head silence
vo.py voices --backend groq

# transcript / captions
vo.py transcribe clip.mp4 --srt captions.srt --words --json words.json
vo.py transcribe hindi.mp3 --language hi
vo.py transcribe song_section.wav --check-speech           # exit 3 = speech found

# mix
vo.py duck --music mix.wav --vo vo.wav --out bed.wav       # music sidechained to the voice
```

Groq voices (changed by Groq, checked 15 Dec 2026): female `autumn diana hannah`, male `austin daniel troy` (daniel = low calm narrator, ~100 Hz). Orpheus can mis-say short words ("hit" came out "hid"): whisper the VO and re-generate a line if a word is wrong.
ElevenLabs/Google voices: run `vo.py voices --backend <name>`.

## Where this plugs into the owner's rules

  audio can open with an ad read — the Dhurandhar title starts with 5.5 s of
  "AI-Powered Personal Music Teacher from Saregama". Run
  `vo.py transcribe <section> --check-speech` over **every** downloaded song
  section and over the music-only parts of the final mix. Exit `3` means speech
  was found and it prints the timestamps to cut. Punctuation-only output is not
  speech — that false positive is filtered.
- **Captions and text pops.** `--words` gives word-level timestamps; feed them to
  the word, not on a guess.
  shrink pauses. A generated VO has no mistakes to cut, so build the script
  first and speak it whole; use `--gap` to set the pause between paragraphs
  rather than cutting the WAV afterwards.
  at −10/−11. `duck` finishes at −14 LUFS by default. Both are just a `loudnorm`
  pass — the render's own loudness rules still apply, including the
  `kinetic-glass-mograph` remux trap (`render_reel.py` forces
  `loudnorm=I=-14` on the muxed audio; remux the IG file with the real mix
  afterwards).
  verified from a web source, and never invent a name or a date in a script.

## Notes

- Transcription re-encodes to 16 kHz mono first and refuses anything over the
  25 MB upload ceiling — split long files.
- `speak` chunks on sentence boundaries (Groq ~1200, ElevenLabs ~4000, Google
  ~4500 chars), synthesises each, then concatenates with a `--gap` of silence.
  Seams never land mid-word.
- Document input (pdf/docx) goes through `scripts/extract.py`, which wants
  `pip install PyPDF2 python-docx`. txt and md need nothing.
- `duck` pads the key input, so a music tail longer than the voice is kept
  (upstream's naive sidechain would have clipped it).
