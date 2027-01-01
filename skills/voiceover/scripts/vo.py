#!/usr/bin/env python3
"""Voiceover + transcription for {BRAND} edits.

Merged and rewritten from sanjay3290/ai-skills `elevenlabs` + `google-tts`:
one CLI, three TTS backends, editing-ready output (48 kHz WAV, loudness-matched),
plus the two jobs the owner actually needs around a VO — word-level timings for caption
sync, and music-under-voice ducking.

Backends
  groq        canopylabs/orpheus-v1-english   GROQ_API_KEY   (already on this PC)
  elevenlabs  eleven_multilingual_v2          ELEVENLABS_API_KEY
  google      Neural2 / WaveNet / Studio      GOOGLE_TTS_API_KEY
Transcription is always Groq whisper-large-v3 (verified working on this key).

Stdlib + ffmpeg only. No pip install.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import uuid

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    except (AttributeError, OSError, ValueError):
        pass

UA = "polyframe-voiceover/1.0"  # Groq's edge rejects urllib's default UA with 1010
GROQ = "https://api.groq.com/openai/v1"
GROQ_TTS_MODEL = "canopylabs/orpheus-v1-english"
GROQ_VOICES = ("tara", "leah", "jess", "leo", "dan", "mia", "zac", "zoe")
EL_API = "https://api.elevenlabs.io/v1"
GTTS_API = "https://texttospeech.googleapis.com/v1/text:synthesize"
CHUNK = {"groq": 1200, "elevenlabs": 4000, "google": 4500}


def die(msg: str, code: int = 1):
    print(f"vo: {msg}", file=sys.stderr)
    raise SystemExit(code)


def ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        die("ffmpeg not on PATH")
    return exe


def run_ff(args: list[str]) -> None:
    proc = subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", *args])
    if proc.returncode != 0:
        die(f"ffmpeg failed: {' '.join(args[:6])}…")


# --------------------------------------------------------------------------- http
def post_json(url: str, payload: dict, headers: dict, timeout: int = 300) -> bytes:
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "User-Agent": UA, **headers},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        if "model_terms_required" in body:
            die(
                "Groq needs a one-time terms acceptance for the Orpheus voice model.\n"
                "     Open https://console.groq.com/playground?model=canopylabs%2Forpheus-v1-english\n"
                "     accept, then re-run. (Nothing else to set up — the key already works.)"
            )
        die(f"HTTP {exc.code} from {url.split('/')[2]}: {body[:400]}")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        die(f"network error: {exc}")


def post_multipart(url: str, fields: dict, file_path: pathlib.Path, headers: dict) -> bytes:
    boundary = f"----vo{uuid.uuid4().hex}"
    parts = [
        f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        for k, v in fields.items() if v is not None
    ]
    parts.append(
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; '
        f'filename="{file_path.name}"\r\nContent-Type: audio/wav\r\n\r\n'.encode()
    )
    body = b"".join(parts) + file_path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        url, data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}",
                 "User-Agent": UA, **headers},
    )
    try:
        with urllib.request.urlopen(req, timeout=900) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        die(f"HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:400]}")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        die(f"network error: {exc}")


# --------------------------------------------------------------------------- text
def read_text(args) -> str:
    if args.text == "-":
        return sys.stdin.read()
    if args.text:
        return args.text
    path = pathlib.Path(args.file).expanduser()
    if not path.is_file():
        die(f"no such file: {path}")
    if path.suffix.lower() in (".txt", ".md"):
        return path.read_text(encoding="utf-8", errors="replace")
    helper = pathlib.Path(__file__).with_name("extract.py")
    out = subprocess.run([sys.executable, str(helper), str(path)], capture_output=True, text=True)
    if out.returncode != 0:
        die(f"could not extract text from {path.name}: {out.stderr.strip()[:200]}")
    return out.stdout


def split_text(text: str, limit: int) -> list[str]:
    """Chunk on sentence boundaries so a seam never lands mid-word."""
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        die("nothing to speak")
    if len(text) <= limit:
        return [text]
    sentences = re.split(r"(?<=[.!?…])\s+", text)
    chunks, cur = [], ""
    for sentence in sentences:
        while len(sentence) > limit:  # a single monster sentence
            cut = sentence.rfind(" ", 0, limit) or limit
            chunks.append(sentence[:cut].strip())
            sentence = sentence[cut:].strip()
        if len(cur) + len(sentence) + 1 > limit:
            if cur:
                chunks.append(cur.strip())
            cur = sentence
        else:
            cur = f"{cur} {sentence}".strip()
    if cur:
        chunks.append(cur.strip())
    return chunks


# --------------------------------------------------------------------------- backends
def pick_backend(name: str) -> str:
    if name != "auto":
        return name
    if os.environ.get("ELEVENLABS_API_KEY"):
        return "elevenlabs"
    if os.environ.get("GROQ_API_KEY"):
        return "groq"
    if os.environ.get("GOOGLE_TTS_API_KEY"):
        return "google"
    die("no TTS key found — set GROQ_API_KEY, ELEVENLABS_API_KEY or GOOGLE_TTS_API_KEY")


def synth_chunk(backend: str, chunk: str, args, out: pathlib.Path) -> None:
    if backend == "groq":
        key = os.environ.get("GROQ_API_KEY") or die("GROQ_API_KEY not set")
        data = post_json(
            f"{GROQ}/audio/speech",
            {"model": args.model or GROQ_TTS_MODEL, "voice": args.voice or "tara",
             "input": chunk, "response_format": "wav"},
            {"Authorization": f"Bearer {key}"},
        )
        out.write_bytes(data)
    elif backend == "elevenlabs":
        key = os.environ.get("ELEVENLABS_API_KEY") or die("ELEVENLABS_API_KEY not set")
        voice = args.voice or "JBFqnCBsd6RMkjVDRZzb"
        data = post_json(
            f"{EL_API}/text-to-speech/{voice}",
            {"text": chunk, "model_id": args.model or "eleven_multilingual_v2",
             "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}},
            {"xi-api-key": key, "Accept": "audio/mpeg"},
        )
        out.write_bytes(data)
    elif backend == "google":
        key = os.environ.get("GOOGLE_TTS_API_KEY") or die("GOOGLE_TTS_API_KEY not set")
        voice = args.voice or "en-US-Neural2-D"
        data = post_json(
            f"{GTTS_API}?key={key}",
            {"input": {"text": chunk},
             "voice": {"languageCode": "-".join(voice.split("-")[:2]), "name": voice},
             "audioConfig": {"audioEncoding": "LINEAR16", "speakingRate": args.rate,
                             "sampleRateHertz": 48000}},
            {},
        )
        audio = json.loads(data).get("audioContent")
        if not audio:
            die("google tts returned no audio")
        import base64
        out.write_bytes(base64.b64decode(audio))
    else:
        die(f"unknown backend {backend!r}")


# --------------------------------------------------------------------------- commands
def cmd_speak(args) -> int:
    backend = pick_backend(args.backend)
    text = read_text(args)
    chunks = split_text(text, CHUNK[backend])
    out = pathlib.Path(args.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"{backend}: {len(text)} chars → {len(chunks)} chunk(s)", file=sys.stderr)

    with tempfile.TemporaryDirectory(prefix="vo-") as tmp:
        tmpdir = pathlib.Path(tmp)
        raws: list[pathlib.Path] = []
        for i, chunk in enumerate(chunks, 1):
            raw = tmpdir / f"part{i:03d}.bin"
            synth_chunk(backend, chunk, args, raw)
            print(f"  chunk {i}/{len(chunks)} ok ({raw.stat().st_size // 1024} KB)", file=sys.stderr)
            # Normalise every part to one editing format before concat.
            wav = tmpdir / f"part{i:03d}.wav"
            run_ff(["-i", str(raw), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(wav), "-y"])
            raws.append(wav)
            if args.gap and i < len(chunks):
                sil = tmpdir / f"gap{i:03d}.wav"
                run_ff(["-f", "lavfi", "-i", f"anullsrc=r=48000:cl=mono", "-t", str(args.gap),
                        "-c:a", "pcm_s16le", str(sil), "-y"])
                raws.append(sil)

        joined = tmpdir / "joined.wav"
        if len(raws) == 1:
            shutil.copy(raws[0], joined)
        else:
            listing = tmpdir / "list.txt"
            listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in raws), encoding="utf-8")
            run_ff(["-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(joined), "-y"])

        chain = []
        if args.trim:
            chain.append("silenceremove=start_periods=1:start_silence=0.1:start_threshold=-50dB")
        if args.lufs is not None:
            chain.append(f"loudnorm=I={args.lufs}:TP=-1.5:LRA=11")
        filters = ["-af", ",".join(chain)] if chain else []
        run_ff(["-i", str(joined), *filters, "-ar", "48000", "-ac", "1", str(out), "-y"])

    dur = probe_duration(out)
    print(f"{out}  ({dur:.2f}s, {out.stat().st_size // 1024} KB)")
    return 0


def probe_duration(path: pathlib.Path) -> float:
    exe = shutil.which("ffprobe") or die("ffprobe not on PATH")
    out = subprocess.run(
        [exe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True,
    )
    try:
        return float(out.stdout.strip())
    except ValueError:
        return 0.0


def cmd_transcribe(args) -> int:
    key = os.environ.get("GROQ_API_KEY") or die("GROQ_API_KEY not set")
    src = pathlib.Path(args.path).expanduser()
    if not src.is_file():
        die(f"no such file: {src}")
    with tempfile.TemporaryDirectory(prefix="vo-tr-") as tmp:
        wav = pathlib.Path(tmp) / "audio.wav"
        run_ff(["-i", str(src), "-vn", "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", str(wav), "-y"])
        size = wav.stat().st_size
        if size > 24 * 1024 * 1024:
            die(f"{size / 1048576:.0f} MB of audio exceeds the 25 MB upload limit — split it first")
        fields = {
            "model": args.model,
            "response_format": "verbose_json",
            "timestamp_granularities[]": "word" if args.words else "segment",
        }
        if args.language:
            fields["language"] = args.language
        if args.prompt:
            fields["prompt"] = args.prompt
        raw = post_multipart(f"{GROQ}/audio/transcriptions", fields, wav,
                             {"Authorization": f"Bearer {key}"})
    data = json.loads(raw)
    text = (data.get("text") or "").strip()

    if args.srt:
        srt = pathlib.Path(args.srt).expanduser()
        srt.parent.mkdir(parents=True, exist_ok=True)
        srt.write_text(to_srt(data.get("segments") or []), encoding="utf-8")
        print(f"srt: {srt}", file=sys.stderr)
    if args.json:
        js = pathlib.Path(args.json).expanduser()
        js.parent.mkdir(parents=True, exist_ok=True)
        js.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"json: {js}", file=sys.stderr)
    if args.check_speech:
        spoken = re.sub(r"[^0-9A-Za-z\u0900-\u097F]+", "", text)
        if len(spoken) >= 2:
            print("SPEECH FOUND — this is not pure music. Cut it before it reaches a timeline:")
            for seg in (data.get("segments") or [])[:20]:
                if re.search(r"[0-9A-Za-z\u0900-\u097F]", seg.get("text", "")):
                    print(f"  {seg.get('start', 0):7.2f}s–{seg.get('end', 0):7.2f}s  {seg.get('text','').strip()}")
            return 3
        print("clean: no speech detected")
        return 0
    print(text)
    return 0


def to_srt(segments: list[dict]) -> str:
    def stamp(t: float) -> str:
        ms = int(round(t * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    return "".join(
        f"{i}\n{stamp(seg.get('start', 0))} --> {stamp(seg.get('end', 0))}\n"
        f"{(seg.get('text') or '').strip()}\n\n"
        for i, seg in enumerate(segments, 1)
    )


def cmd_duck(args) -> int:
    """Music under voice: sidechain-compress the music with the VO as the key."""
    music, vo = pathlib.Path(args.music).expanduser(), pathlib.Path(args.vo).expanduser()
    for p in (music, vo):
        if not p.is_file():
            die(f"no such file: {p}")
    out = pathlib.Path(args.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    chain = (
        f"[0:a]aresample=48000[m];[1:a]aresample=48000,asplit=2[v][key0];"
        # apad: sidechaincompress ends with its key input, which would clip the music tail
        f"[key0]apad[key];"
        f"[m][key]sidechaincompress=threshold=0.05:ratio={args.ratio}:attack=20:release={args.release}[duck];"
        f"[duck][v]amix=inputs=2:duration=longest:dropout_transition=0,"
        f"loudnorm=I={args.lufs}:TP=-1.0:LRA=11[out]"
    )
    run_ff(["-i", str(music), "-i", str(vo), "-filter_complex", chain,
            "-map", "[out]", "-ar", "48000", "-c:a", "pcm_s16le", str(out), "-y"])
    print(f"{out}  ({probe_duration(out):.2f}s)")
    return 0


def cmd_voices(args) -> int:
    backend = pick_backend(args.backend)
    if backend == "groq":
        print("groq / orpheus-v1-english:")
        for v in GROQ_VOICES:
            print(f"  {v}")
        print("\n(one-time terms click: https://console.groq.com/playground?model=canopylabs%2Forpheus-v1-english)")
        return 0
    if backend == "elevenlabs":
        key = os.environ.get("ELEVENLABS_API_KEY") or die("ELEVENLABS_API_KEY not set")
        req = urllib.request.Request(f"{EL_API}/voices", headers={"xi-api-key": key, "User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as resp:
            for v in json.loads(resp.read()).get("voices", []):
                labels = ", ".join(f"{k}={v}" for k, v in (v.get("labels") or {}).items())
                print(f"  {v['voice_id']}  {v['name']:<20} {labels}")
        return 0
    key = os.environ.get("GOOGLE_TTS_API_KEY") or die("GOOGLE_TTS_API_KEY not set")
    url = f"https://texttospeech.googleapis.com/v1/voices?key={key}"
    if args.language:
        url += f"&languageCode={args.language}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        for v in json.loads(resp.read()).get("voices", []):
            print(f"  {v['name']:<28} {v.get('ssmlGender','')}  {','.join(v.get('languageCodes',[]))}")
    return 0


# --------------------------------------------------------------------------- cli
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="vo.py", description="Voiceover, transcription and VO/music mixing.")
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("speak", help="text or document → voiceover WAV")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--text", help="literal text ('-' reads stdin)")
    g.add_argument("--file", help="txt / md / pdf / docx")
    s.add_argument("--out", required=True, help="output .wav (48 kHz mono) or .mp3")
    s.add_argument("--backend", default="auto", choices=("auto", "groq", "elevenlabs", "google"))
    s.add_argument("--voice", help="backend voice id (groq: tara/leo/dan/…)")
    s.add_argument("--model", help="override the backend's model id")
    s.add_argument("--rate", type=float, default=1.0, help="google only: 0.25–4.0")
    s.add_argument("--gap", type=float, default=0.25, help="silence between chunks, seconds")
    s.add_argument("--lufs", type=float, default=-16.0, help="loudness target; --lufs-off to skip")
    s.add_argument("--lufs-off", dest="lufs", action="store_const", const=None)
    s.add_argument("--trim", action="store_true", help="strip leading silence")
    s.set_defaults(fn=cmd_speak)

    s = sub.add_parser("transcribe", help="audio/video → text, SRT, word timings (Groq whisper)")
    s.add_argument("path")
    s.add_argument("--model", default="whisper-large-v3", choices=("whisper-large-v3", "whisper-large-v3-turbo"))
    s.add_argument("--language", help="ISO code, e.g. en, hi — skip to auto-detect")
    s.add_argument("--prompt", help="hint: names, spellings")
    s.add_argument("--words", action="store_true", help="word-level timestamps (caption sync)")
    s.add_argument("--srt", help="also write an .srt here")
    s.add_argument("--json", help="also write the full verbose_json here")
    s.add_argument("--check-speech", action="store_true",
                   help="music check: exit 3 and list any speech found")
    s.set_defaults(fn=cmd_transcribe)

    s = sub.add_parser("duck", help="mix music under a voiceover (sidechain)")
    s.add_argument("--music", required=True)
    s.add_argument("--vo", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--ratio", type=float, default=8.0)
    s.add_argument("--release", type=int, default=400, help="ms")
    s.add_argument("--lufs", type=float, default=-14.0)
    s.set_defaults(fn=cmd_duck)

    s = sub.add_parser("voices", help="list voices for a backend")
    s.add_argument("--backend", default="auto", choices=("auto", "groq", "elevenlabs", "google"))
    s.add_argument("--language", help="google: filter by language code")
    s.set_defaults(fn=cmd_voices)
    return p


if __name__ == "__main__":
    try:
        args = build_parser().parse_args()
        raise SystemExit(args.fn(args))
    except KeyboardInterrupt:
        raise SystemExit(130)
