# i-have-caveman

One output-style skill = **caveman 5** (telegraphic brevity) × **i-have-adhd** (answers shaped so an ADHD brain can act on them).

Made for [Hermes Agent](https://hermes-agent.nousresearch.com/docs). Plain `SKILL.md`, works with any agent that reads skills.

## What it changes

- First line is the next action or the result — never context, never a preamble.
- Multi-step work is numbered, one bounded action per step.
- Every turn restates state: *"Step 3/5 done: X. Left: Y."*
- Exactly one concrete next action at the end (< 2 min).
- One topic at a time; a second point becomes a separate question.
- No filler, no summaries of what was just said, no unprompted alternatives.
- Errors: cause + fix. Never "Oops".
- Estimates only when they are numeric; no "a bit of work".

## Install

Hermes:
```bash
git clone https://github.com/titoune33/i-have-caveman "$HOME/.hermes/skills/i-have-caveman"
```

Any other agent (Claude Code, Codex, Cursor…): drop `SKILL.md` into your skills directory, or paste it as the system prompt of a subagent.

Activate it in the Hermes system prompt (`~/.hermes/SOUL.md`):
```markdown
## Style de réponse — skill `i-have-caveman`
Réponds toujours en `i-have-caveman` : caveman niveau 5 + forme ADHD (1re ligne = action
suivante, étapes numérotées, une seule action finale, état redit, zéro remplissage).
```



## Benchmark réel (22/12/2026)

10 prompts français, 2 conditions (sans / avec le SKILL.md), modèle `subq-savant-1.4-free` (OpenCode Zen), température 0 :

| Métrique | Sans skill | Avec skill | Effet |
|---|---:|---:|---:|
| Caractères | 19 770 | 7 649 | −61 % |
| Lignes | 198 | 76 | −62 % |
| Tokens de sortie | 6 891 | 4 058 | −41 % |
| Réponses qui commencent par l'action | 8/10 | 10/10 | +2 |
| Réponses avec liste numérotée | 2/10 | 8/10 | +6 |
| Réponses avec titres Markdown | 3/10 | 0/10 | −3 |

Détail : `benchmark/results-2026-12-22.json`.

### Linter (caveman-lint)

`benchmark/lint.py` note une réponse sur 100 : 1re ligne action, plafond de lignes (5, ou 15 si étapes numérotées), interdiction des titres/tableaux/remplissage, liste de connecteurs.

Mesure sur les 10 réponses du run v2 : **97/100 avec le skill, 52/100 sans** ; 9/10 réponses sans bloquant avec le skill, 1/10 sans.

### Run v2 (compression dure)

| Métrique | Base | Skill | Effet |
|---|---:|---:|---:|
| Caractères | 20 618 | 7 021 | −66 % |
| Lignes | 212 | 68 | −68 % |
| Tokens de sortie | 8 409 | 4 324 | −49 % |
| Action en 1re ligne | 7/10 | 10/10 | +3 |

### Exactitude et raisonnement (même jour, même modèle)

- 10 questions fermées (capitales, dates, calcul, faits stables), réponse notée automatiquement : **10/10 sans le skill, 10/10 avec le skill**. La brièveté n'a pas coûté une bonne réponse (`benchmark/qa_bench.py`).
- Tokens de raisonnement mesurés séparément (champ `reasoning_tokens`) sur les 10 prompts : 3 726 sans le skill, 2 129 avec (−43 %) ; génération totale 11 145 → 4 324 (−61 %), visible 7 419 → 2 195 (−70 %) (`benchmark/reasoning_bench.py`).
- Ce qui reste non testé : autres modèles, plusieurs passes, notation par un tiers.

### Modifications issues de cette lecture

- Règles 11-13 ajoutées (livrable en fichier, silence sur l'outillage, ne jamais raccourcir une valeur ou un avertissement).
- Mode détail explicite (« détaille », « explique » : niveau 3 pour une réponse).
- Exemples négatifs dans le skill (ce qu'il faut refuser de produire).
- Version anglaise `SKILL.en.md`.

## Ce qui se fait ailleurs (déc. 2026)

- `JuliusBrussee/caveman` (v5.1.0) : ~128 000 étoiles GitHub, plugin multi-agents, mesure −65 % de tokens sur son jeu de tests ; licence mélangée MIT/BSL selon les versions.
- *Brevity Constraints Reverse Performance Hierarchies in Language Models* (arXiv 2604.00025, mars 2026) : forcer la brièveté fait gagner jusqu'à +26 points d'exactitude aux grands modèles.
- *Say Less, Mean Better* (arXiv 2611.04107, nov. 2026) : −47,6 % de tokens en moyenne avec des garde-fous de complétude.
- *Shorter Answers Do Not Imply Less Generation* (arXiv 2612.33786, déc. 2026) : sur les modèles à raisonnement, une réponse plus courte ne réduit pas toujours le total facturé ; 8 contraintes sur 19 réduisent la réponse sans réduire la trace de raisonnement.
- *It Helps Me Start* (CHI EA '26, ACM 2026) : les personnes ADHD utilisent l'IA comme échafaudage cognitif ; elles demandent le contrôle de la longueur et de la structure.

## Garde-fou automatique dans Hermes

Plugin `caveman-linter` (`hermes-plugin/`) : hook `transform_llm_output`, réécrit la réponse finale avant livraison (remplissage, titres, tableaux, connecteurs supprimés ; cible 2 lignes, plafond 3 hors étapes numérotées ; blocs de code intacts). Installé dans `~/.hermes/plugins/caveman-linter/` et activé dans `config.yaml` ; redémarrage de gateway requis pour le charger.

## Tuning

- **Longer procedure on screen**: one line per step, exact value in `code`. Brevity never drops a path, a field, or a command.
- **Destructive action, payment, shared system**: ask first, one sentence.
- **Off**: "stop caveman" / "mode normal".

## Credits

- `i-have-adhd` — [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) (MIT), copied as `reference-i-have-adhd.md`.
- `caveman` — Titouan's own style skill (5 levels).

MIT, see [LICENSE](LICENSE).
