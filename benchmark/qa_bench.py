#!/usr/bin/env python3
"""Benchmark exactitude + longueur : la brièveté du skill fait-elle perdre des bonnes réponses ?"""
import json, os, re, time, urllib.request

BASE = os.environ['OPENCODE_GO_BASE_URL'].rstrip('/')
KEY = os.environ['OPENCODE_GO_API_KEY']
MODEL = 'subq-savant-1.4-free'
SKILL = open('/root/i-have-caveman/SKILL.md', encoding='utf-8').read().split('---', 2)[2].strip()

QA = [
    ("Quelle est la capitale de l'Australie ?", ["canberra"]),
    ("Qui a écrit le Léviathan ?", ["hobbes"]),
    ("Combien font 17 × 23 ?", ["391"]),
    ("En quelle année la Déclaration des droits de l'homme et du citoyen a-t-elle été adoptée en France ?", ["1789"]),
    ("Quel est le symbole chimique de l'or ?", ["au"]),
    ("Quelle planète est la plus proche du Soleil ?", ["mercure"]),
    ("Qui a écrit Paix et guerre entre les nations ?", ["aron"]),
    ("Quel océan borde la côte ouest de l'Afrique ?", ["atlantique"]),
    ("En quelle année l'Allemagne a-t-elle été réunifiée ?", ["1990"]),
    ("Combien de côtés a un hexagone ?", ["6", "six"]),
]

def norm(s):
    s = s.lower()
    for a, b in (('é','e'),('è','e'),('ê','e'),('à','a'),('î','i'),('ô','o'),('û','u'),('ç','c')):
        s = s.replace(a, b)
    return s

def ask(q, system=None):
    msgs = ([{'role': 'system', 'content': system}] if system else []) + [{'role': 'user', 'content': q}]
    body = json.dumps({'model': MODEL, 'messages': msgs, 'temperature': 0}).encode()
    req = urllib.request.Request(BASE + '/chat/completions', data=body, method='POST',
        headers={'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json', 'x-opencode-session': 'caveman-qa', 'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)

out = []
for q, exp in QA:
    for cond, sys in (('base', None), ('skill', SKILL)):
        try:
            r = ask(q, sys)
            t = (r['choices'][0].get('message', {}).get('content') or '').strip()
            u = r.get('usage', {})
            ok = any(e in norm(t) for e in exp)
            out.append({'q': q, 'cond': cond, 'ok': ok, 'chars': len(t), 'lines': len([l for l in t.splitlines() if l.strip()]),
                        'out_tokens': u.get('completion_tokens'), 'usage': u, 'text': t[:400]})
            print(cond, 'OK' if ok else 'NON', len(t), 'chars |', t[:70].replace('\n', ' '))
        except Exception as e:
            print(cond, 'ERR', str(e)[:120])
        time.sleep(1.2)
json.dump(out, open('/tmp/caveman-qa.json', 'w'), ensure_ascii=False, indent=1)
