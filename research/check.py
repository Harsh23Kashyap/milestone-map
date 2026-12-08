"""Independent last-event state oracle and exhaustive snapshot-placement audit."""
from pathlib import Path
from collections import Counter
from fractions import Fraction
from functools import lru_cache
import argparse,hashlib,itertools,json,time
ROOT=Path(__file__).resolve().parents[1];METHODS=['uncached','uniform-position','uniform-work','calibrated','oracle'];PATTERNS=['uniform','early','late','middle','edges','chat']
def hash_state(state):return hashlib.sha256(json.dumps(state,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def state_at(events,target):
 prefix=events[:target];board={}
 for key in sorted({e['key'] for e in prefix if 'key' in e}):
  last=[e for e in prefix if e.get('key')==key][-1]
  if last['kind']=='set':board[key]=last['value']
 nav=[e['page'] for e in prefix if e['kind']=='navigate']
 return dict(chat=[e['text'] for e in prefix if e['kind']=='chat'],board=board,page=nav[-1] if nav else 'start')
@lru_cache(None)
def exhaustive(costs,queries,k):
 best=None
 for positions in itertools.combinations(range(1,len(costs)+1),k):
  total=0
  for target in queries:
   earlier=[p for p in positions if p<=target];start=earlier[-1] if earlier else 0;total+=sum(costs[start:target])
  candidate=(total,positions)
  if best is None or candidate<best:best=candidate
 return best

def independent_placements(c):
 n=c['n'];k=c['budget'];costs=tuple(e['cost'] for e in c['events']);work=[sum(costs[:p]) for p in range(n+1)];cuts=[]
 for j in range(1,k+1):
  target=Fraction(j*work[-1],k+1);distances=[(abs(Fraction(work[p])-target),p) for p in range(1,n+1) if p not in cuts];cuts.append(sorted(distances)[0][1])
 train,cp=exhaustive(costs,tuple(c['calibration_requests']),k);test,op=exhaustive(costs,tuple(c['evaluation_requests']),k)
 return dict(uncached=[0],**{'uniform-position':[0]+[int(Fraction(j*n,k+1)) for j in range(1,k+1)],'uniform-work':[0]+sorted(cuts),'calibrated':[0]+list(cp),'oracle':[0]+list(op)}),train,test

def check_case(c,r):
 assert c['id']==r['id'];states=[state_at(c['events'],p) for p in range(c['n']+1)];assert r['reference_states']==states;hashes=[hash_state(x) for x in states];placements,train,test=independent_placements(c);assert r['calibration_objective']==train and r['oracle_objective']==test;assert r['oracle_regret']==r['policies']['calibrated']['query_work']-test
 fields=0;queries=0
 for m in METHODS:
  p=r['policies'][m];assert p['milestones']==placements[m];assert p['optional_snapshot_count']==(0 if m=='uncached' else c['budget']);assert p['cache_unchanged'] is True;assert len(p['queries'])==16
  observed=[];applied=0
  for target,q in zip(c['evaluation_requests'],p['queries']):
   start=max(x for x in placements[m] if x<=target);ids=list(range(start+1,target+1));cost=sum(c['events'][i-1]['cost'] for i in ids)
   assert q['target']==target and q['milestone']==start and q['applied_ids']==ids and q['work']==cost and q['state_sha256']==hashes[target];observed.append(cost);applied+=len(ids);queries+=1;fields+=5
  prep=0 if m=='uncached' else sum(e['cost'] for e in c['events']);assert p['preparation_work']==prep and p['query_work']==sum(observed) and p['worst_query_work']==max(observed) and p['including_preparation_work']==prep+sum(observed) and p['query_event_applications']==applied;fields+=5
 return queries,fields

def validate_input(c):
 n=c['n'];phase=c['phase'];profile=c['profile'];assert n in [8,12,16] and phase in [0,1,2] and profile in ['flat','chat-heavy','board-heavy'] and c['budget'] in [1,2,3] and len(c['events'])==n
 for i,e in enumerate(c['events'],1):
  kind=['chat','set','delete','navigate'][(i-1+phase)%4];assert e['id']==i and e['kind']==kind
  payload={'chat':dict(text=f'note-{i}'),'set':dict(key=f'item-{i%3}',value=2*i+phase),'delete':dict(key=f'item-{i%3}'),'navigate':dict(page=f'document-{i}')}
  heavy=(profile=='chat-heavy' and kind=='chat') or (profile=='board-heavy' and kind in ['set','delete']);assert e==dict(id=i,kind=kind,cost=9 if heavy else 1,**payload[kind])
 for key,label in [('calibration_requests','calibration_pattern'),('evaluation_requests','evaluation_pattern')]:
  name=c[label];assert name in PATTERNS
  if name=='uniform':expected=[(j*n)//15 for j in range(16)]
  else:
   pattern={'early':[0,1,2,3],'late':[n-3,n-2,n-1,n],'middle':[n//2-1,n//2,n//2+1,n//2],'edges':[1,n-1],'chat':[e['id'] for e in c['events'] if e['kind']=='chat']}[name];expected=(pattern*16)[:16]
  assert c[key]==expected and all(0<=x<=n for x in expected)

def main():
 p=argparse.ArgumentParser();p.add_argument('--results',type=Path,default=ROOT/'results');p.add_argument('--report',type=Path,default=ROOT/'analysis/independent-validation.json');a=p.parse_args();start=time.perf_counter();raw=(ROOT/'inputs/cohort.json').read_bytes();cases=json.loads(raw);rows=json.loads((a.results/'study.json').read_text());summary=json.loads((a.results/'summary.json').read_text());seal=json.loads((ROOT/'inputs/seal.json').read_text());assert hashlib.sha256(raw).hexdigest()==seal['cohort_sha256'] and hashlib.sha256((a.results/'study.json').read_bytes()).hexdigest()==summary['study_sha256'];assert len(cases)==len(rows)==2916
 keys={(c['n'],c['phase'],c['profile'],c['budget'],c['calibration_pattern'],c['evaluation_pattern']) for c in cases};expected=set(itertools.product([8,12,16],range(3),['flat','chat-heavy','board-heavy'],[1,2,3],PATTERNS,PATTERNS));assert keys==expected and len(keys)==len(cases)
 count=fields=states=0;paired={b:{g:dict(lower=0,tie=0,higher=0) for g in ['all','stable','changed']} for b in ['uniform-position','uniform-work']};totals={m:dict(query_work=0,including_preparation_work=0,event_applications=0) for m in METHODS}
 for i,(c,r) in enumerate(zip(cases,rows),1):
  assert c['id']==i;validate_input(c);q,f=check_case(c,r);count+=q;fields+=f;states+=len(r['reference_states'])
  for b in paired:
   x=r['policies']['calibrated']['query_work'];y=r['policies'][b]['query_work'];key='lower' if x<y else 'higher' if x>y else 'tie'
   for group in ['all','stable' if c['calibration_pattern']==c['evaluation_pattern'] else 'changed']:paired[b][group][key]+=1
  for m in METHODS:
   x=r['policies'][m]
   for field,other in [('query_work','query_work'),('including_preparation_work','including_preparation_work'),('event_applications','query_event_applications')]:totals[m][field]+=x[other]
 assert summary['paired_calibrated_vs_baselines']==paired and summary['totals']==totals and summary['state_mismatches']==0 and summary['policy_query_receipts']==count and summary['queries_per_policy']==count//5 and summary['max_calibrated_oracle_regret']==max(r['oracle_regret'] for r in rows)
 report=dict(passed=True,cases=len(cases),reference_states_independently_checked=states,policy_query_receipts=count,scalar_and_interval_fields=fields,all_calibration_and_oracle_placements_exhaustively_optimal=True,lexicographic_tie_breaks_match=True,cohort_factorial_and_all_inputs_verified=True,all_paired_and_aggregate_fields_match=True,seconds=time.perf_counter()-start,scope='Closed-form last-event component oracle plus exhaustive milestone combinations; no scorer imports or DP reuse')
 a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
