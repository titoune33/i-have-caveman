#!/usr/bin/env python3
"""caveman-lint : vérifie une réponse contre les règles i-have-caveman 5+.

Usage : python3 lint.py [fichier] [--lang fr|en] [--max-lines 5]
                        [--max-line-chars 120] [--max-total-chars 520]
Lit stdin si aucun fichier n'est fourni.
Sortie : score 0-100 + liste des violations. Code 1 si violation bloquante.
"""
import argparse
import re
import sys

BANNED_FR = [
    "donc", "alors", "ensuite", "en effet", "par ailleurs", "de plus", "en outre",
    "cependant", "toutefois", "néanmoins", "ainsi", "c'est pourquoi", "il convient de noter",
    "il est important de", "force est de constater", "à noter que", "pour info",
    "justement", "du coup", "voilà", "bref", "en fait", "d'ailleurs",
]
FILLER_FR = [
    "n'hésite pas", "excellente question", "bonne question", "je m'excuse", "oups",
    "voici un résumé", "voici ce que", "pour résumer", "en résumé", "j'espère que",
]
SOFT_FR = [
    "tu peux", "il faut que tu", "il est possible que", "afin de", "dans le but de",
    "dans le cadre de", "en raison de", "par conséquent", "actuellement", "prochainement",
]
TOOL_NARR_FR = [
    "j'ai cherché", "j'ai vérifié", "j'ai lu", "j'ai analysé", "j'ai consulté",
]
PREAMBLE_RE_FR = (
    r"^(bien sûr|voici|excellente|great|sure|absolutely|bien entendu|"
    r"pour commencer|il s'agit)"
)

BANNED_EN = [
    "however", "moreover", "furthermore", "therefore", "thus", "additionally",
    "in addition", "consequently", "nevertheless", "nonetheless", "indeed",
    "notably", "specifically", "overall", "ultimately", "that said",
    "it is worth noting", "it should be noted", "please note", "basically",
    "actually", "aforementioned",
]
FILLER_EN = [
    "let me know", "great question", "good question", "sorry for the confusion",
    "i apologize", "oops", "here is a summary", "here's a summary",
    "here is what", "in summary", "to summarize", "i hope this helps",
]
SOFT_EN = [
    "in order to", "so as to", "due to the fact that", "at this point in time",
    "in the event that", "it is possible that", "you need to", "you should",
    "i am going to", "we are going to",
]
TOOL_NARR_EN = [
    "i searched", "i checked", "i read", "i analyzed",
]
PREAMBLE_RE_EN = (
    r"^(sure|certainly|absolutely|of course|great|here is|here's|to begin|first of all)"
)


def _strip_code_fences(text):
    return re.sub(r"```[\s\S]*?```", "", text)


def _visible_prose(line):
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
    s = re.sub(r"`[^`\n]+`", "", s)
    s = re.sub(r"https?://\S+", "", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s.strip()


def _normalize_quotes(text):
    return text.replace("\u2019", "'")


def lint(text, lang="fr", max_lines=5, max_line_chars=120, max_total_chars=520):
    t_raw = text.strip()
    t = _strip_code_fences(t_raw).strip()
    lines = [l for l in t.splitlines() if l.strip()]
    v = []

    is_proc = len(re.findall(r"(?m)^\s*\d+[.)]\s", t)) >= 2
    cap = 15 if is_proc else max_lines
    if len(lines) > cap:
        v.append(f"bloquant: {len(lines)} lignes (plafond {cap})")

    # anti-pavé caché : longueur visible par ligne et totale
    total_vis = 0
    for idx, line in enumerate(lines, start=1):
        vis = _visible_prose(line)
        total_vis += len(vis)
        if len(vis) > max_line_chars:
            v.append(f"bloquant: pavé caché ligne {idx} ({len(vis)} car > {max_line_chars})")
    if not is_proc and total_vis > max_total_chars:
        v.append(f"bloquant: pavé caché total ({total_vis} car > {max_total_chars})")

    # bloquant : titre Markdown
    if re.search(r"^#{1,3} ", t, re.M):
        v.append("bloquant: titre Markdown en chat")
    # bloquant : tableau
    if "|---" in t or "| ---" in t:
        v.append("bloquant: tableau en chat")

    low = _normalize_quotes(t.lower())
    first = _normalize_quotes(lines[0]) if lines else ""

    if lang == "en":
        filler, banned, soft, tool_narr, preamble_re = (
            FILLER_EN, BANNED_EN, SOFT_EN, TOOL_NARR_EN, PREAMBLE_RE_EN,
        )
    else:
        filler, banned, soft, tool_narr, preamble_re = (
            FILLER_FR, BANNED_FR, SOFT_FR, TOOL_NARR_FR, PREAMBLE_RE_FR,
        )

    for f in filler:
        if f in low:
            v.append(f"bloquant: remplissage « {f} »")
    if re.match(preamble_re, first, re.I):
        v.append("bloquant: préambule en 1re ligne")

    for c in banned:
        if re.search(r"\b" + re.escape(c) + r"\b", low):
            v.append(f"warning: connecteur « {c} »")
    for c in soft:
        if c in low:
            v.append(f"warning: tournure lourde « {c} »")
    for tn in tool_narr:
        if re.search(r"\b" + re.escape(tn) + r"\b", low):
            v.append(f"warning: récit d'outillage « {tn} »")

    return v


def score(v):
    b = sum(1 for x in v if x.startswith("bloquant"))
    w = sum(1 for x in v if x.startswith("warning"))
    return max(0, 100 - 25 * b - 5 * w)


def main():
    parser = argparse.ArgumentParser(description="caveman-lint (FR/EN, anti-pavé)")
    parser.add_argument("fichier", nargs="?", help="Fichier texte à contrôler (défaut : stdin)")
    parser.add_argument("--lang", choices=["fr", "en"], default="fr")
    parser.add_argument("--max-lines", type=int, default=5)
    parser.add_argument("--max-line-chars", type=int, default=120)
    parser.add_argument("--max-total-chars", type=int, default=520)
    args = parser.parse_args()

    if args.fichier:
        with open(args.fichier, encoding="utf-8") as fh:
            txt = fh.read()
    else:
        txt = sys.stdin.read()

    v = lint(
        txt,
        lang=args.lang,
        max_lines=args.max_lines,
        max_line_chars=args.max_line_chars,
        max_total_chars=args.max_total_chars,
    )
    nb_b = len([x for x in v if x.startswith("bloquant")])
    nb_w = len([x for x in v if x.startswith("warning")])
    print(f"score {score(v)}/100 — {nb_b} bloquant(s), {nb_w} warning(s)")
    for x in v:
        print(" -", x)
    sys.exit(1 if nb_b else 0)


if __name__ == "__main__":
    main()
