# Benchmark — i-have-caveman

Model: `subq-savant-1.4-free` (free tier, OpenCode Zen) · 10 French prompts · temperature 0 · condition A = no system prompt, B = SKILL.md as system prompt.

| Metric | Base | With skill | Delta |
|---|---:|---:|---:|
| Output characters | 24099 | 7019 | −71% |
| Output tokens | 8987 | 4517 | −50% |
| Lines | 256 | 74 | −71% |
| Mean chars / answer | 2409 | 701 | |

Run: `OPENCODE_GO_API_KEY=... OPENCODE_GO_BASE_URL=... python3 benchmark/caveman_bench.py` (writes `/tmp/caveman-bench.json`).

Caveat: single model, single run, n=10. The skill trades length for structure; it does not test answer accuracy.
