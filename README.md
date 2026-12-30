# i-have-caveman

One output-style skill = **permanent always-on caveman 5** (telegraphic brevity) × **i-have-adhd** (actionable ADHD structure), with strict **anti-wall-of-text** limits (`<= 5 lines`, `<= 120 visible chars/line`, `<= 480 chars` total).

Made for [Hermes Agent](https://hermes-agent.nousresearch.com/docs) and OpenBot. Plain `SKILL.md`, works with any agent that reads skills or system rules.

## What it changes

- Always-on by default across sessions, after tool runs, and after context compaction (off only on `"stop caveman"` / `"mode normal"`).
- First line is the verdict or next action — never context, never a preamble.
- Hard anti-wall-of-text budget: `<= 5 lines` (`<= 15` for numbered screen procedures), `<= 120 visible chars/line` (excluding URLs/paths/`code`), `<= 480 chars` total. Long deliverables go to a file.
- 0–3 short bullets max, then exactly one concrete next action (< 2 min).
- Every turn restates state when multi-step: *"Step 3/5 done: X. Left: Y."*
- Zero filler, zero Markdown headings/tables in chat, zero tool narration ("I searched/read/checked...").
- Errors: cause + fix. Never "Oops". Numeric estimates only when known.

## Install

Hermes:
```bash
git clone https://github.com/titoune33/i-have-caveman "$HOME/.hermes/skills/i-have-caveman"
```

Any other agent (OpenBot, Claude Code, Codex, OpenCode, Cursor…): drop `SKILL.md` (or `SKILL.en.md`) into your skills directory, or paste it as the system prompt of a subagent.

## Permanent mode (always-on)

Dropping `SKILL.md` in `.agents/skills/` alone does **not** keep it permanent: agents lazy-load skills and drift back to long prose after tool chains or context compaction.
Pin it permanently in the always-loaded instructions of your agent so it stays active from turn 1 until `"stop caveman"` / `"mode normal"`.

### 1. `AGENTS.md` / `CLAUDE.md` (OpenBot, Claude Code, Codex, OpenCode, Cursor)

```markdown
## Output style — `i-have-caveman` (permanent)
- Always-on (including after tool runs and compaction) unless user says `stop caveman` / `mode normal`.
- Line 1 = verdict or next action. Then 0–3 short bullets max, then 1 concrete action/question (< 2 min).
- Hard anti-wall-of-text cap: `<= 5 lines`, `<= 120 visible chars/line` (excl. URLs/paths/`code`), `<= 480 chars` total.
- Zero preamble, headings, tables, connectors, filler, or tool narration ("I checked/read/searched"). Long detail -> file + link.
- Exceptions: on-screen procedure (`<= 15` numbered steps + `code`), one-shot `detail`/`détaille`, destructive action confirm.
```

### 2. OpenBot (agent profile + essential memory)

Add this short line to the agent profile description **and** save it as an `essential` memory so it survives new chats and compactions:

```text
Style permanent — i-have-caveman (caveman 5 + ADHD, github.com/titoune33/i-have-caveman): line 1 verdict/action, 0–3 short bullets (<= 120 chars/line, no hidden wall of text), 1 closing action (< 2 min), <= 5 lines / <= 480 chars. Zero preamble, connectors, headings, tables, filler, or tool narration. Long details -> file + link. Always on except "stop caveman" / "mode normal".
```

### 3. Hermes Agent (`~/.hermes/SOUL.md` + plugin `caveman-linter`)

```markdown
## Style de réponse — skill `i-have-caveman` (permanent)
Actif en permanence sauf `stop caveman` / `mode normal` : caveman 5 + structure ADHD.
Ligne 1 = verdict ou action, 0–3 puces courtes (`<= 120 car/ligne`), 1 action finale (`< 2 min`), `<= 5 lignes`.
Zéro préambule, titre, tableau, connecteur, remplissage ni récit d'outillage. Détails longs -> fichier + lien.
```

Copy `hermes-plugin/` to `~/.hermes/plugins/caveman-linter/`, enable it in `config.yaml`, and restart the gateway (see below).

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

`benchmark/lint.py` note une réponse sur 100 (FR ou EN via `--lang fr|en`, stdin ou fichier) :
- Plafond de lignes : `5` max (`15` si procédure numérotée), configurable via `--max-lines`.
- Anti-pavé caché : `<= 120` caractères visibles par ligne (`--max-line-chars`) et `<= 520` caractères visibles au total hors procédure (`--max-total-chars`), URLs/inline code exclus du compte.
- Bloquants : titres Markdown (`#`), tableaux, remplissage, préambule en 1re ligne.
- Warnings : connecteurs lourds, récit d'outillage (`j'ai cherché/vérifié/lu/analysé/consulté`, `i searched/checked/read/analyzed`).

Mesure historique du 22/12/2026 sur les 10 réponses du run v2 (avec la v1 du linter) : **97/100 avec le skill, 52/100 sans** ; 9/10 réponses sans bloquant avec le skill, 1/10 sans.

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

- Règles 11-13 ajoutées (anti-pavé / livrable en fichier, zéro récit d'outillage, ne jamais raccourcir une valeur ou un avertissement).
- Mode permanent documenté (ancrage `AGENTS.md` / `CLAUDE.md` / OpenBot / `SOUL.md`).
- Plafond unifié `<= 5` lignes + garde-fou anti-pavé `<= 120` car visibles/ligne (`benchmark/lint.py` FR/EN).
- Mode détail ponctuel (« détaille », « explique » : niveau 3 pour une seule réponse, retour auto niveau 5).
- Version anglaise `SKILL.en.md` alignée en parité exacte.

## Ce qui se fait ailleurs (déc. 2026)

- `JuliusBrussee/caveman` (v5.1.0) : ~128 000 étoiles GitHub, plugin multi-agents, mesure −65 % de tokens sur son jeu de tests ; licence mélangée MIT/BSL selon les versions.
- *Brevity Constraints Reverse Performance Hierarchies in Language Models* (arXiv 2604.00025, mars 2026) : forcer la brièveté fait gagner jusqu'à +26 points d'exactitude aux grands modèles.
- *Say Less, Mean Better* (arXiv 2611.04107, nov. 2026) : −47,6 % de tokens en moyenne avec des garde-fous de complétude.
- *Shorter Answers Do Not Imply Less Generation* (arXiv 2612.33786, déc. 2026) : sur les modèles à raisonnement, une réponse plus courte ne réduit pas toujours le total facturé ; 8 contraintes sur 19 réduisent la réponse sans réduire la trace de raisonnement.
- *It Helps Me Start* (CHI EA '26, ACM 2026) : les personnes ADHD utilisent l'IA comme échafaudage cognitif ; elles demandent le contrôle de la longueur et de la structure.

## Garde-fou automatique dans Hermes

Plugin `caveman-linter` (`hermes-plugin/`, v1.2.0) : hook `transform_llm_output`, réécrit la réponse finale avant livraison (remplissage, titres, tableaux, connecteurs et amorces de récit d'outillage supprimés ; plafond `cap_simple=5` hors procédure `15` ; blocs de code intacts). Installé dans `~/.hermes/plugins/caveman-linter/` et activé dans `config.yaml` ; redémarrage de gateway requis pour le charger.

## Tuning

- **Longer procedure on screen**: one line per step (`<= 15`), exact value in `code`. Brevity never drops a path, a field, or a command.
- **Destructive action, payment, shared system**: ask first, one sentence.
- **Off**: `"stop caveman"` / `"mode normal"`.

## Credits

- `i-have-adhd` — [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) (MIT), copied as `reference-i-have-adhd.md`.
- `caveman` — Titouan's own style skill (5 levels).

MIT, see [LICENSE](LICENSE).
