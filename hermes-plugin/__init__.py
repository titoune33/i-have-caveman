"""caveman-linter: garde-fou agressif de style sur la réponse finale.

Registre transform_llm_output : réécrit la réponse finale avant livraison.
Applique : suppression du remplissage, des titres Markdown, des connecteurs,
des amorces de récit d'outillage, des tableaux transformés en lignes, plafond
de lignes (5, ou 15 si étapes numérotées), sans toucher aux blocs de code.
"""
import re

FILLER_PATTERNS = [
    r"\bN['’]hésite\s+pas[^.!?\n]*[.!?]?", r"\bExcellente\s+question[^.!?\n]*[.!?]?",
    r"\bBonne\s+question[^.!?\n]*[.!?]?", r"\bJe\s+m['’]excuse[^.!?\n]*[.!?]?",
    r"\bOups\b[^.!?\n]*[.!?]?", r"\bVoici\s+un\s+résumé[^.!?\n]*[.!?]?",
    r"\bVoici\s+ce\s+que[^.!?\n]*[.!?]?", r"\bPour\s+résumer[^.!?\n]*[:.][^\n]*",
    r"\bEn\s+résumé[^.!?\n]*[:.][^\n]*", r"\bJ['’]espère\s+que[^.!?\n]*[.!?]?",
]
TOOL_NARR_PATTERNS = [
    re.compile(
        r"^\s*J['’]ai\s+(?:cherché|vérifié|lu|analysé|consulté)[^:.,;\n]*[:.,;]\s*",
        re.I,
    ),
    re.compile(
        r"^\s*I\s+(?:searched|checked|read|analyzed)[^:.,;\n]*[:.,;]\s*",
        re.I,
    ),
]
REPLACE = [
    (r"\bil est possible que\b", "peut-être"), (r"\bafin de\b", "pour"),
    (r"\bdans le but de\b", "pour"), (r"\bdans le cadre de\b", "pour"),
    (r"\bau niveau de\b", "dans"), (r"\bactuellement\b", "là"),
    (r"\bprochainement\b", "bientôt"), (r"\bégalement\b", "aussi"),
    (r"\bpar conséquent\b", "donc"), (r"\bde ce fait\b", "donc"),
    (r"\bIl convient de noter que\b", ""), (r"\bIl est important de noter que\b", ""),
    (r"\bÀ noter que\b", ""), (r"\bJe vais\b", ""), (r"\bNous allons\b", ""),
    (r"\bje ne sais pas\b", "inconnu"),
]
LEAD_CONN = re.compile(
    r"^\s*(et\s+)?(donc|alors|ensuite|puis|en effet|par ailleurs|de plus|en outre|"
    r"cependant|toutefois|néanmoins|ainsi|c['’]est pourquoi|du coup|bref|en fait|d['’]ailleurs)\s*[,:]\s*",
    re.I)
INLINE_CONN = re.compile(
    r"\b(donc|alors|ensuite|en effet|par ailleurs|de plus|en outre|cependant|toutefois|"
    r"néanmoins|ainsi|du coup|bref|en fait|d['’]ailleurs)\b\s*,\s*", re.I)


def _strip_tables(text):
    lines = text.splitlines()
    out = []
    for l in lines:
        s = l.strip()
        if re.match(r"^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?$", s):
            continue
        if s.startswith("|") and s.endswith("|") and s.count("|") >= 2:
            cells = [c.strip() for c in s.strip("|").split("|")]
            if cells and any(cells):
                out.append(" — ".join(c for c in cells if c))
            continue
        out.append(l)
    return "\n".join(out)


def compress(text: str, cap_simple: int = 5, cap_proc: int = 15) -> str:
    if not text or not text.strip():
        return text
    # protéger les blocs de code
    blocks = []

    def _prot(m):
        blocks.append(m.group(0))
        return f"\u0000CODE{len(blocks)-1}\u0000"

    t = re.sub(r"```[\s\S]*?```", _prot, text)
    t = re.sub(r"`[^`\n]+`", _prot, t)

    for f in FILLER_PATTERNS:
        t = re.sub(f, "", t, flags=re.I)
    for a, b in REPLACE:
        t = re.sub(a, b, t, flags=re.I)
    t = _strip_tables(t)

    out = []
    for l in t.splitlines():
        s = l.rstrip()
        if re.match(r"^\s*#{1,6}\s+", s):          # titres : retirés
            continue
        if re.match(r"^\s*([-*_]\s*){3,}$", s):    # séparateurs
            continue
        for pat in TOOL_NARR_PATTERNS:
            s = pat.sub("", s)
        s = LEAD_CONN.sub("", s)
        s = INLINE_CONN.sub("", s)
        s = re.sub(r"[ \t]{2,}", " ", s)
        out.append(s.rstrip())
    t = "\n".join(out)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()

    lines = [l for l in t.splitlines() if l.strip()]
    is_proc = len(re.findall(r"(?m)^\s*\d+[.)]\s", t)) >= 2
    cap = cap_proc if is_proc else cap_simple
    if len(lines) > cap:
        lines = lines[:cap]
        if lines:
            lines[-1] = lines[-1].rstrip(" .") + " …"
        t = "\n".join(lines)

    for i, b in enumerate(blocks):
        t = t.replace(f"\u0000CODE{i}\u0000", b)
    return t


def make_hook():
    def transform(response_text, session_id="", model="", platform="", **kwargs):
        try:
            return compress(response_text)
        except Exception:
            return None
    return transform


def register(ctx):
    try:
        ctx.register_hook("transform_llm_output", make_hook())
    except Exception:
        pass
