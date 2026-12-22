#!/usr/bin/env python3
"""Mesure ce que la réponse ne montre pas : tokens de raisonnement, base vs skill."""
import importlib.util, json, os, sys, time

spec = importlib.util.spec_from_file_location('cb', os.path.join(os.path.dirname(__file__), 'caveman_bench.py'))
cb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cb)

out = []
for i, p in enumerate(cb.PROMPTS):
    for cond, sysmsg in (('base', None), ('skill', cb.SKILL)):
        try:
            r = cb.ask(p, sysmsg)
            u = r.get('usage', {})
            det = u.get('completion_tokens_details', {})
            out.append({'i': i, 'cond': cond, 'completion_tokens': u.get('completion_tokens'),
                        'reasoning_tokens': det.get('reasoning_tokens')})
            print(i, cond, 'out', u.get('completion_tokens'), 'reasoning', det.get('reasoning_tokens'))
        except Exception as e:
            print(i, cond, 'ERR', str(e)[:100])
        time.sleep(1.5)
json.dump(out, open('/tmp/caveman-reasoning.json', 'w'), indent=1)
