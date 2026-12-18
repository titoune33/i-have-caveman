#!/usr/bin/env python3
"""Benchmark i-have-caveman sur subq-savant-1.4-free (OpenCode Zen), 10 prompts x 2 conditions."""
import json, os, re, time, urllib.request

BASE = os.environ['OPENCODE_GO_BASE_URL'].rstrip('/')
KEY = os.environ['OPENCODE_GO_API_KEY']
MODEL = 'subq-savant-1.4-free'
SKILL = open('/root/.hermes/skills/i-have-caveman/SKILL.md', encoding='utf-8').read()
SKILL = SKILL.split('---', 2)[2].strip()

PROMPTS = [
    "Explique en quelques lignes la règle des 50 % OFAC.",
    "Comment vérifier si une entreprise est sur une liste de sanctions ?",
    "Quelle est la différence entre double usage et embargo ?",
    "Donne-moi 3 idées de posts X sur la conformité export.",
    "Comment configurer un cron sous Linux ?",
    "Que faire si un client refuse de signer une attestation de destination finale ?",
    "Résume ce qui suit : la clause de non-réexportation impose à l'acheteur de ne pas réexporter le bien vers la Russie.",
    "Écris un email court pour relancer un prospect qui n'a pas répondu.",
    "Explique ce qu'est un bénéficiaire effectif.",
    "Pourquoi documenter l'usage final d'un bien à double usage ?",
]

def ask(prompt, system=None):
    msgs = []
    if system:
        msgs.append({'role': 'system', 'content': system})
    msgs.append({'role': 'user', 'content': prompt})
    body = json.dumps({'model': MODEL, 'messages': msgs, 'temperature': 0}).encode()
    req = urllib.request.Request(BASE + '/chat/completions', data=body, method='POST',
        headers={'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json', 'x-opencode-session': 'caveman-bench', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)

def stats(text):
    lines = [l for l in text.strip().splitlines() if l.strip()]
    return len(text), len(lines)

def run():
    out = []
    for i, p in enumerate(PROMPTS):
        for cond, sys in (('base', None), ('skill', SKILL)):
            try:
                r = ask(p, sys)
                t = r['choices'][0]['message']['content'].strip()
                u = r.get('usage', {})
                chars, lines = stats(t)
                out.append({'i': i, 'cond': cond, 'chars': chars, 'lines': lines,
                            'out_tokens': u.get('completion_tokens'), 'in_tokens': u.get('prompt_tokens'),
                            'text': t})
                print(i, cond, 'chars', chars, 'lines', lines, 'tok', u.get('completion_tokens'))
            except Exception as e:
                print(i, cond, 'ERR', str(e)[:120])
            time.sleep(1.5)
    json.dump(out, open('/tmp/caveman-bench.json', 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    run()
