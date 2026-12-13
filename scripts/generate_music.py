#!/usr/bin/env python3
"""
Visual Reading Studio v2.4 - Genuine Orchestral Soundtrack Generator via Gemini API (Lyria 3.5).

STRICT RULE: Never fabricate music with Python mathematical sine-wave/oscillator scripts.
Uses Google DeepMind's `lyria-3.5` model (44.1 kHz stereo MP3, up to ~2-3 min, multimodal image+text).
Note: `lyria-realtime-exp` is deprecated and must NOT be used.

Requirements:
  pip install "google-genai>=1.52.0"
  export GEMINI_API_KEY="your_api_key"
"""

import argparse
import base64
import json
import mimetypes
import os
import sys

PROFILE_TEMPLATES = {
    "romantic_epic_march": (
        "Create a 2-minute purely instrumental Romantic-era orchestral score at 114 BPM, "
        "in the dramatic spirit of Berlioz and Beethoven. NO vocals, NO modern electronic drums or synths. "
        "Structure: 0:00-0:20 ominous low cellos and distant muffled military snare pulse; "
        "0:20-0:55 heroic French horn leitmotif rising over urgent string tremolos and rolling timpani; "
        "0:55-1:35 soaring, passionate full-orchestra brass and strings climax with crisp martial percussion accents; "
        "1:35-2:00 noble tragic decrescendo resolving to a lone sustained cello and warm resonant hall tail."
    ),
    "baroque_ceremonial": (
        "Create a 2-minute purely instrumental Dutch Golden Age Baroque ceremonial score at 98 BPM. "
        "NO vocals, NO modern drums. Feature a crisp historic military side drum echoing a civic militia march, "
        "driving harpsichord basso continuo ostinato, and dramatic chiaroscuro dynamic contrasts in baroque strings and solo cello. "
        "Structure: 0:00-0:20 crisp marching drum and dark bass strings; "
        "0:20-0:55 agile harpsichord and baroque violin counterpoint building momentum; "
        "0:55-1:35 grand ceremonial ensemble flourish with bold forte-piano chiaroscuro shifts; "
        "1:35-2:00 stately cadence fading cleanly into warm chamber hall acoustics."
    ),
    "renaissance_polyphony": (
        "Create a 2-minute purely instrumental High Renaissance architectural chamber score at 92 BPM. "
        "NO vocals, NO syrupy slow ambient string pads. Emphasize bright, crystalline, lucid polyphonic geometry: "
        "crisp articulated Renaissance lute and early harp counterpoint engaging in an intellectual two-voice dialogue, "
        "supported by majestic, open-fifth Vatican cathedral pipe organ harmonies and bright viola da gamba lines. "
        "Structure: 0:00-0:20 luminous cathedral organ open fifths establishing vast stone symmetry; "
        "0:20-1:00 lively, articulated lute and harp polyphonic interplay; "
        "1:00-1:35 full resonant architectural swell with regal brass/organ harmonic clarity; "
        "1:35-2:00 serene mathematical resolution on solo lute and fading stone-hall resonance."
    ),
    "sacred_contemplative": (
        "Create a 2-minute purely instrumental early Renaissance contemplative chamber piece at 68 BPM. "
        "NO vocals, NO percussion. Intimate solo viola da gamba and sparse, delicate Renaissance harp harmonics "
        "with deliberate breathing pauses and spacious wooden chapel acoustics. "
        "Structure: 0:00-0:25 hushed solo gamba melody emerging from near silence; "
        "0:25-1:10 tender, restrained interplay with subtle lute arpeggios; "
        "1:10-1:40 warm glowing harmonic peak filled with quiet awe; "
        "1:40-2:00 gradual retreat into single echoing notes and peaceful silence."
    ),
}


def build_prompt(profile: str, custom_prompt: str, story_path: str) -> str:
    parts = []
    if profile and profile in PROFILE_TEMPLATES:
        parts.append(PROFILE_TEMPLATES[profile])
    if story_path and os.path.isfile(story_path):
        with open(story_path, "r", encoding="utf-8") as f:
            story = json.load(f)
        art = story.get("artwork", {})
        chaps = story.get("chapters", [])
        title = art.get("title", "")
        subtitle = art.get("subtitle", "")
        artist = art.get("artist", "")
        year = art.get("year", "")
        chap_titles = " -> ".join(c.get("title", "") for c in chaps if c.get("title"))
        parts.append(
            f"Artwork context: '{title}' ({subtitle}) by {artist} ({year}). "
            f"Narrative arc across exhibition chapters: {chap_titles}."
        )
    if custom_prompt:
        parts.append(custom_prompt)
    parts.append("Strictly instrumental only (no vocals, no singing, no choir lyrics). High-fidelity acoustic concert recording feel.")
    return "\n\n".join(parts)


def main():
    p = argparse.ArgumentParser(description="Generate Visual Reading orchestral BGM via Gemini API Lyria 3.5")
    p.add_argument("--out", required=True, help="Output MP3 path (e.g. stories/school_of_athens_assets/bgm.mp3)")
    p.add_argument("--profile", choices=list(PROFILE_TEMPLATES.keys()), default="renaissance_polyphony")
    p.add_argument("--story", default=None, help="Optional story.json path to align musical arc with chapters")
    p.add_argument("--image", default=None, help="Optional original painting image for Lyria 3.5 multimodal inspiration")
    p.add_argument("--prompt", default="", help="Additional custom musical direction")
    p.add_argument("--model", default="lyria-3.5", choices=["lyria-3.5", "lyria-3-clip-preview"])
    args = p.parse_args()

    try:
        from google import genai
    except ImportError:
        print("❌ Missing SDK. Install with: pip install 'google-genai>=1.52.0'", file=sys.stderr)
        sys.exit(1)

    if not os.environ.get("GEMINI_API_KEY") and not os.environ.get("GOOGLE_API_KEY"):
        print("❌ Missing GEMINI_API_KEY environment variable. Do NOT fall back to math sine-wave synthesis.", file=sys.stderr)
        sys.exit(1)

    prompt_text = build_prompt(args.profile, args.prompt, args.story)
    print(f"[LYRIA] Model={args.model} | Profile={args.profile}")

    client = genai.Client(http_options={"api_version": "v1beta"})

    if args.image and os.path.isfile(args.image):
        with open(args.image, "rb") as f:
            img_b64 = base64.b64encode(f.read()).decode("utf-8")
        mime_type = mimetypes.guess_type(args.image)[0] or "image/jpeg"
        payload = [
            {"type": "text", "text": prompt_text},
            {"type": "image", "data": img_b64, "mime_type": mime_type},
        ]
        print(f"[LYRIA] Attached painting image for multimodal composition: {args.image}")
    else:
        payload = prompt_text

    interaction = client.interactions.create(model=args.model, input=payload)
    audio = getattr(interaction, "output_audio", None)
    if not audio or not getattr(audio, "data", None):
        print("❌ Lyria returned no audio payload. Check API quota/billing for lyria-3.5.", file=sys.stderr)
        sys.exit(2)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    raw_bytes = base64.b64decode(audio.data) if isinstance(audio.data, str) else audio.data
    with open(args.out, "wb") as f:
        f.write(raw_bytes)
    print(f"✅ Saved genuine Lyria 3.5 orchestral track -> {args.out} ({len(raw_bytes) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
