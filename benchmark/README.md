# Benchmark — i-have-caveman

## Run du 22/12/2026 (reproductible)

Modèle `subq-savant-1.4-free` (OpenCode Zen) · 10 prompts français · température 0 · A = sans system prompt, B = SKILL.md.

| Métrique | Base | Avec skill | Delta |
|---|---:|---:|---:|
| Caractères | 19 770 | 7 649 | −61 % |
| Lignes | 198 | 76 | −62 % |
| Tokens de sortie | 6 891 | 4 058 | −41 % |
| Commence par l'action | 8/10 | 10/10 | +2 |
| Liste numérotée | 2/10 | 8/10 | +6 |
| Titres Markdown | 3/10 | 0/10 | −3 |

Résultats par prompt : `results-2026-12-22.json`.
Limites : un seul modèle, une seule passe, n=10 ; ne mesure ni l'exactitude ni les tokens de raisonnement cachés.

## Premier run (archive)

Modèle: `subq-savant-1.4-free` (free tier, OpenCode Zen) · 10 French prompts · temperature 0 · condition A = no system prompt, B = SKILL.md as system prompt.

| Metric | Base | With skill | Delta |
|---|---:|---:|---:|
| Output characters | 24099 | 7019 | −71% |
| Output tokens | 8987 | 4517 | −50% |
| Lines | 256 | 74 | −71% |
| Mean chars / answer | 2409 | 701 | |
