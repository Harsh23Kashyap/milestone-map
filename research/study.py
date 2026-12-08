"""Execute an original nearest-predecessor replay model on sealed transcripts."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import argparse,bisect,copy,hashlib,json,platform,sys,time
ROOT=Path(__file__).resolve().parents[1];METHODS=['uncached','uniform-position','uniform-work','calibrated','oracle']
def empty():return dict(chat=[],board={},page='start')
def digest(state):return hashlib.sha256(json.dumps(state,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def apply(state,e):
 if e['kind']=='chat':state['chat'].append(e['text'])
 elif e['kind']=='set':state['board'][e['key']]=e['value']
 elif e['kind']=='delete':state['board'].pop(e['key'],None)
 elif e['kind']=='navigate':state['page']=e['page']
 else:raise ValueError('Unknown event type')
def validate(c):
 n=c['n'];k=c['budget']
 if type(n) is not int or n<1 or type(k) is not int or not 0<k<n:raise ValueError('Invalid length/budget')
 if len(c['events'])!=n:raise ValueError('Event count mismatch')
 for i,e in enumerate(c['events'],1):
  if type(e['id']) is not int or e['id']!=i or type(e['cost']) is not int or e['cost']<=0:raise ValueError('Invalid event index/cost')
  fields={'chat':{'text'},'set':{'key','value'},'delete':{'key'},'navigate':{'page'}}
  if e['kind'] not in fields or set(e)!={'id','kind','cost'}|fields[e['kind']]:raise ValueError('Invalid event schema')
  if e['kind']=='set' and (not isinstance(e['key'],str) or type(e['value']) is not int):raise ValueError('Invalid set payload')
  if e['kind'] in ['chat','navigate','delete'] and not isinstance(e[next(iter(fields[e['kind']]))],str):raise ValueError('Invalid event payload')
 for name in ['calibration_requests','evaluation_requests']:
  if not c[name] or any(type(q) is not int or not 0<=q<=n for q in c[name]):raise ValueError('Invalid query')
def cumulative(costs):
 out=[0]
 for v in costs:out.append(out[-1]+v)
 return out
@lru_cache(None)
def optimize(costs,queries,k):
 n=len(costs);w=cumulative(costs);hist=Counter(queries)
 segment={(a,b):sum(hist[q]*(w[q]-w[a]) for q in range(a,b)) for a in range(n+1) for b in range(a+1,n+2)}
 @lru_cache(None)
 def solve(start,left):
  if not left:return segment[start,n+1],()
  options=[]
  for nxt in range(start+1,n-left+2):
   cost,tail=solve(nxt,left-1);options.append((segment[start,nxt]+cost,(nxt,)+tail))
  return min(options)
 cost,positions=solve(0,k);return (0,)+positions,cost

def placements(c):
 n=c['n'];k=c['budget'];costs=tuple(e['cost'] for e in c['events']);w=cumulative(costs);chosen=set()
 for j in range(1,k+1):chosen.add(min((p for p in range(1,n+1) if p not in chosen),key=lambda p:(abs((k+1)*w[p]-j*w[n]),p)))
 return {'uncached':(0,),'uniform-position':(0,)+tuple(j*n//(k+1) for j in range(1,k+1)),'uniform-work':(0,)+tuple(sorted(chosen)),'calibrated':optimize(costs,tuple(c['calibration_requests']),k)[0],'oracle':optimize(costs,tuple(c['evaluation_requests']),k)[0]}
def materialize(events,positions):
 cache={0:empty()};state=empty()
 if len(positions)>1:
  for e in events:
   apply(state,e)
   if e['id'] in positions:cache[e['id']]=copy.deepcopy(state)
 return cache

def replay(c,positions,truth):
 if positions[0]!=0 or tuple(sorted(set(positions)))!=tuple(positions) or any(type(x) is not int or not 0<=x<=c['n'] for x in positions):raise ValueError('Invalid milestone set')
 cache=materialize(c['events'],positions);before={p:digest(v) for p,v in cache.items()};receipts=[]
 for q in c['evaluation_requests']:
  start=positions[bisect.bisect_right(positions,q)-1];state=copy.deepcopy(cache[start]);suffix=c['events'][start:q]
  for e in suffix:apply(state,e)
  actual=digest(state);assert actual==truth[q],(c['id'],start,q)
  receipts.append(dict(target=q,milestone=start,applied_ids=[e['id'] for e in suffix],work=sum(e['cost'] for e in suffix),state_sha256=actual))
 assert before=={p:digest(v) for p,v in cache.items()},'Replay mutated a milestone'
 prep=sum(e['cost'] for e in c['events']) if len(positions)>1 else 0
 return dict(milestones=list(positions),optional_snapshot_count=len(positions)-1,preparation_work=prep,query_work=sum(r['work'] for r in receipts),query_event_applications=sum(len(r['applied_ids']) for r in receipts),worst_query_work=max(r['work'] for r in receipts),including_preparation_work=prep+sum(r['work'] for r in receipts),cache_unchanged=True,queries=receipts)

def evaluate(c):
 validate(c);state=empty();states=[copy.deepcopy(state)]
 for e in c['events']:apply(state,e);states.append(copy.deepcopy(state))
 hashes=[digest(s) for s in states];sets=placements(c);policies={m:replay(c,sets[m],hashes) for m in METHODS};costs=tuple(e['cost'] for e in c['events']);calibcost=optimize(costs,tuple(c['calibration_requests']),c['budget'])[1];oraclecost=optimize(costs,tuple(c['evaluation_requests']),c['budget'])[1]
 assert policies['oracle']['query_work']==oraclecost and all(policies[m]['query_work']>=oraclecost for m in METHODS)
 return dict(id=c['id'],reference_states=states,policies=policies,calibration_objective=calibcost,oracle_objective=oraclecost,oracle_regret=policies['calibrated']['query_work']-oraclecost)
def summarize(cases,rows):
 paired={base:{group:dict(lower=0,tie=0,higher=0) for group in ['all','stable','changed']} for base in ['uniform-position','uniform-work']};totals={m:dict(query_work=0,including_preparation_work=0,event_applications=0) for m in METHODS};wrong=0
 for c,r in zip(cases,rows):
  for base in paired:
   a=r['policies']['calibrated']['query_work'];b=r['policies'][base]['query_work'];v='lower' if a<b else 'higher' if a>b else 'tie';paired[base]['all'][v]+=1;paired[base]['stable' if c['calibration_pattern']==c['evaluation_pattern'] else 'changed'][v]+=1
  for m in METHODS:
   p=r['policies'][m];totals[m]['query_work']+=p['query_work'];totals[m]['including_preparation_work']+=p['including_preparation_work'];totals[m]['event_applications']+=p['query_event_applications'];assert p['cache_unchanged']
 return dict(cases=len(rows),queries_per_policy=sum(len(c['evaluation_requests']) for c in cases),policy_query_receipts=sum(len(p['queries']) for r in rows for p in r['policies'].values()),state_mismatches=wrong,paired_calibrated_vs_baselines=paired,totals=totals,max_calibrated_oracle_regret=max(r['oracle_regret'] for r in rows))
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'results');args=parser.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=True);assert not (out/'study.json').exists(),'Use fresh --output directory';start=time.perf_counter();raw=(ROOT/'inputs/cohort.json').read_bytes();seal=json.loads((ROOT/'inputs/seal.json').read_text());assert hashlib.sha256(raw).hexdigest()==seal['cohort_sha256'] and hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest()==seal['protocol_sha256'];cases=json.loads(raw);rows=[evaluate(c) for c in cases];b=(json.dumps(rows,separators=(',',':'))+'\n').encode();(out/'study.json').write_bytes(b);summary=dict(**summarize(cases,rows),cohort_sha256=seal['cohort_sha256'],study_sha256=hashlib.sha256(b).hexdigest());(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');(out/'execution.json').write_text(json.dumps(dict(python=sys.version,platform=platform.platform(),seconds=time.perf_counter()-start,results_bytes=len(b)),indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
