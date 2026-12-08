"""Build a checksum-bound saved navigation inspector without rescoring."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parent;out=ROOT/'website';(out/'data').mkdir(parents=True,exist_ok=True);cases=json.loads((ROOT/'inputs/cohort.json').read_text());rows=json.loads((ROOT/'results/study.json').read_text());chunks={};index=[]
for start in range(0,len(cases),75):
 name=f'episodes-{start//75+1:02}.json';b=(json.dumps([dict(context=c,result=r) for c,r in zip(cases[start:start+75],rows[start:start+75])],separators=(',',':'))+'\n').encode();(out/'data'/name).write_bytes(b);chunks[name]=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
 for c,r in zip(cases[start:start+75],rows[start:start+75]):index.append(dict(id=c['id'],n=c['n'],budget=c['budget'],profile=c['profile'],calibration=c['calibration_pattern'],evaluation=c['evaluation_pattern'],work={m:p['query_work'] for m,p in r['policies'].items()},chunk=name))
(out/'data/index.json').write_text(json.dumps(dict(cases=index,chunks=chunks,summary=json.loads((ROOT/'results/summary.json').read_text()),seal=json.loads((ROOT/'inputs/seal.json').read_text()),examples=json.loads((ROOT/'navigation-examples.json').read_text())),separators=(',',':'))+'\n')
for f in (ROOT/'src').glob('*'):shutil.copy2(f,out/f.name)
shutil.copy2(ROOT/'PROTOCOL.md',out/'PROTOCOL.md');(out/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Position not found — Milestone Map</title><body><h1>This route is outside the transcript.</h1><a href="/milestone-map/">Return to Milestone Map</a></body></html>\n');print('Built',len(chunks),'shards;',len(index),'episodes')
