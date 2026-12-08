#!/usr/bin/env python3
"""Extract map events from a classical Chinese history passage via Grok.

Pipeline step for my history map videos (Douyin account "沙盘看古今"):
a passage from 《三国志》 goes in, and a JSON list of map events comes
out -- year, people, places, action -- ready to feed the code-generated
map renderer (routes, flags, markers, timeline).

    python3 extract_events.py sample_input.txt --dry-run   # no API key needed
    python3 extract_events.py my_passage.txt -o events.json

With a key, it calls the Grok API (OpenAI-compatible) at
https://api.x.ai/v1/chat/completions. Model defaults to `grok-4` and can
be overridden with GROK_MODEL. The key is read from XAI_API_KEY only --
never put it in the code or commit it.

The model is instructed to extract ONLY what the passage states, and to
mark anything uncertain with "confidence": "low" plus a note. It must
not invent dates, places, or troop numbers. That matters here: every
event in the video has to be traceable to its source passage.
"""

import argparse
import json
import os
import sys
import urllib.request

API_URL = "https://api.x.ai/v1/chat/completions"
DEFAULT_MODEL = os.environ.get("GROK_MODEL", "grok-4")

SYSTEM_PROMPT = """You extract structured map events from a passage of \
classical Chinese history (《三国志》 and its commentaries).

Rules:
- Extract ONLY what the passage states. Do not invent dates, places, \
people, troop numbers, or causal links.
- If a date, place, or person is implied but not stated, mark the event \
"confidence": "low" and explain why in "note".
- Keep "action" to one short sentence, in English, naming who did what where.
- "places" must be place names as written in the passage, not modern names.
- Output JSON only, matching this schema exactly:
{"events": [{"id": "e1", "year": 208, "persons": ["周瑜"], \
"places": ["赤壁"], "action": "...", "source_text": "<verbatim quote>", \
"confidence": "high", "note": ""}]}

"year" is the year in the passage's context (use null if the passage \
gives no year). "source_text" is the shortest verbatim quote supporting \
the event.
"""

USER_TEMPLATE = "Passage:\n{passage}\n\nExtract the map events as JSON."


def call_grok(passage, model):
    api_key = os.environ.get("XAI_API_KEY")
    if not api_key:
        print("error: XAI_API_KEY is not set. "
              "Get one at https://console.x.ai/ (or run with --dry-run).",
              file=sys.stderr)
        return None
    body = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_TEMPLATE.format(passage=passage)},
        ],
        "temperature": 0,
        "response_format": {"type": "json_object"},
    }).encode("utf-8")
    request = urllib.request.Request(
        API_URL, data=body,
        headers={"Authorization": f"Bearer {api_key}",
                 "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        payload = json.load(response)
    content = payload["choices"][0]["message"]["content"]
    return json.loads(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", help="text file with the passage")
    parser.add_argument("-o", "--output", default="events.json",
                        help="output JSON file (default: %(default)s)")
    parser.add_argument("--model", default=DEFAULT_MODEL,
                        help="Grok model (default: %(default)s)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the bundled sample output instead of "
                             "calling the API (no key needed)")
    args = parser.parse_args()

    if args.dry_run:
        sample = os.path.join(os.path.dirname(__file__), "sample_output.json")
        with open(sample, encoding="utf-8") as f:
            result = json.load(f)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        print("\n(dry run: sample output, no Grok call made)", file=sys.stderr)
        return 0

    with open(args.input, encoding="utf-8") as f:
        passage = f.read().strip()
    if not passage:
        print("error: input file is empty", file=sys.stderr)
        return 1

    result = call_grok(passage, args.model)
    if result is None:
        return 1
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"wrote {args.output}: {len(result.get('events', []))} event(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
