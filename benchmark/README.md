# Benchmark — i-have-caveman
## Run v2 — skill durci (compression dure), 22/12/2026

Même modèle, mêmes 10 prompts, temperature 0.

| Métrique | Base | Skill v2 | Delta |
|---|---:|---:|---:|
| Caractères | 20 618 | 7 021 | −66 % |
| Lignes | 212 | 68 | −68 % |
| Tokens de sortie | 8 409 | 4 324 | −49 % |
| Commence par l'action | 7/10 | 10/10 | +3 |
| Titres Markdown | 6/10 | 0/10 | −6 |

Résultats par prompt : `results-2026-12-22-v2.json`. Le run v1 (anterior) donnait −61 % de caractères ; le skill durci fait un peu mieux malgré une base plus longue.


## Exactitude (22/12/2026)

`qa_bench.py` : 10 questions fermées, 2 conditions, réponse correcte comptée par correspondance de mots-clés.
Résultat : **10/10 sans le skill, 10/10 avec**. Caractères 882 → 863, tokens de sortie 588 → 648 (les réponses du modèle sont déjà courtes sur ces questions).

## Raisonnement invisible (22/12/2026)

`reasoning_bench.py` relit les 10 prompts avec `usage.completion_tokens_details.reasoning_tokens`.

| | Base | Skill | Effet |
|---|---:|---:|---:|
| Génération totale (tokens) | 11 145 | 4 324 | −61 % |
| Dont raisonnement caché | 3 726 | 2 129 | −43 % |
| Réponse visible | 7 419 | 2 195 | −70 % |

Dans ce test, la brièveté coupe aussi la trace interne. Les travaux arXiv 2612.33786 montrent que le contraire arrive sur d'autres modèles : mesurer, ne pas généraliser.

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
