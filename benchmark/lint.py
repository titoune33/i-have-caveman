#!/usr/bin/env python3
"""caveman-lint : vérifie une réponse contre les règles i-have-caveman 5+.

Usage : python3 lint.py fichier.txt  (ou stdin)
Sortie : score 0-100 + liste des violations. Code 1 si violation bloquante.
"""
import re, sys

BANNED_FR = ["donc", "alors", "ensuite", "en effet", "par ailleurs", "de plus", "en outre",
             "cependant", "toutefois", "néanmoins", "ainsi", "c'est pourquoi", "il convient de noter",
             "il est important de", "force est de constater", "à noter que", "pour info",
             "justement", "du coup", "voilà", "bref", "en fait", "d'ailleurs"]
FILLER = ["n'hésite pas", "excellente question", "bonne question", "je m'excuse", "oups",
          "voici un résumé", "voici ce que", "pour résumer", "en résumé", "j'espère que"]
SOFT_FR = ["tu peux", "il faut que tu", "il est possible que", "afin de", "dans le but de",
           "dans le cadre de", "en raison de", "par conséquent", "actuellement", "prochainement"]

def lint(text, lang="fr"):
    t = text.strip()
    lines = [l for l in t.splitlines() if l.strip()]
    v = []
    # plafond : 5 lignes, ou 15 si c'est une procédure numérotée
    is_proc = len(re.findall(r'(?m)^\s*\d+[.)]\s', t)) >= 2
    cap = 15 if is_proc else 5
    if len(lines) > cap:
        v.append(f"bloquant: {len(lines)} lignes (plafond {cap})")
    # bloquant : titre Markdown
    if re.search(r'^#{1,3} ', t, re.M):
        v.append("bloquant: titre Markdown en chat")
    # bloquant : tableau
    if "|---" in t or "| ---" in t:
        v.append("bloquant: tableau en chat")
    # bloquant : remplissage
    low = t.lower()
    for f in FILLER:
        if f in low:
            v.append(f"bloquant: remplissage « {f} »")
    # bloquant : préambule en 1re ligne
    first = lines[0] if lines else ""
    if re.match(r'^(bien sûr|voici|excellente|great|sure|absolutely|bien entendu|pour commencer|il s\'agit)', first, re.I):
        v.append("bloquant: préambule en 1re ligne")
    # avertissement : connecteurs
    words = low
    for c in BANNED_FR:
        if re.search(r'\b' + re.escape(c) + r'\b', words):
            v.append(f"warning: connecteur « {c} »")
    for c in SOFT_FR:
        if c in words:
            v.append(f"warning: tournure lourde « {c} »")
    # un long livrable : doit être un fichier
    return v

def score(v):
    b = sum(1 for x in v if x.startswith("bloquant"))
    w = sum(1 for x in v if x.startswith("warning"))
    return max(0, 100 - 25 * b - 5 * w)

if __name__ == "__main__":
    txt = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else sys.stdin.read()
    v = lint(txt)
    print(f"score {score(v)}/100 — {len([x for x in v if x.startswith('bloquant')])} bloquant(s), {len([x for x in v if x.startswith('warning')])} warning(s)")
    for x in v: print(" -", x)
    sys.exit(1 if any(x.startswith("bloquant") for x in v) else 0)
