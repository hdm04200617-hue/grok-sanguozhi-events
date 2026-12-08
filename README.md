# grok-sanguozhi-events

Turn a passage from 《三国志》 into map events, using Grok.

This is one step of the pipeline behind my history map videos (Douyin account 「沙盘看古今」): a classical Chinese passage goes in, and a JSON list of map events comes out — year, people, places, action — ready to feed the code-generated map renderer (routes, flags, markers, timeline).

## Try it without a key

```bash
python3 extract_events.py sample_input.txt --dry-run
```

That prints the bundled sample output for this passage from 《周瑜传》:

> 瑜、普为左右督，各领万人，与备俱进，遇於赤壁，大破曹公军。

No API call is made, so anyone can see the shape of the output.

## Run it with Grok

```bash
export XAI_API_KEY="xai-..."
python3 extract_events.py my_passage.txt -o events.json
```

It calls the Grok API (OpenAI-compatible) at `https://api.x.ai/v1/chat/completions`, model `grok-4` by default (override with `GROK_MODEL`). Only the Python standard library is used — no extra dependencies. The key is read from `XAI_API_KEY` only; never put it in the code.

## Output

```json
{
  "events": [
    {
      "id": "e1",
      "year": 208,
      "persons": ["周瑜", "程普", "刘备"],
      "places": ["赤壁"],
      "action": "Zhou Yu and Cheng Pu, as left and right commanders with ten thousand men each, advance with Liu Bei and meet Cao Cao's army at Red Cliffs, routing it.",
      "source_text": "瑜、普为左右督，各领万人，与备俱进，遇於赤壁，大破曹公军。",
      "confidence": "high",
      "note": ""
    }
  ]
}
```

## The rule that matters

The prompt tells Grok to extract **only what the passage states** — no invented dates, places, troop numbers, or causal links. Anything implied but not stated gets `"confidence": "low"` with an explanation. Every event in the video has to be traceable to its source passage, so the extractor is deliberately strict.

## Status

Dry-run mode is tested and working. A live Grok run needs an API key — that is exactly what I would use Grok for Builders Ultra for: running this extraction across a full episode's worth of passages (209–215, the 《借荆州》 episode) instead of one sentence at a time.

## License

MIT
