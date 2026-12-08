"""Hand boundaries, malformed contexts, planted output corruption and clean replay."""
from pathlib import Path
import argparse,copy,json,subprocess,sys,tempfile,time
from study import replay,validate,placements,optimize,materialize
from check import state_at,hash_state,check_case
ROOT=Path(__file__).resolve().parents[1]
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--skip-replay',action='store_true');a=parser.parse_args();start=time.perf_counter();cases=json.loads((ROOT/'inputs/cohort.json').read_text());rows=json.loads((ROOT/'results/study.json').read_text())
 events=[dict(id=1,kind='set',cost=1,key='a',value=1),dict(id=2,kind='set',cost=1,key='a',value=2),dict(id=3,kind='delete',cost=1,key='a'),dict(id=4,kind='chat',cost=1,text='note')];c=dict(id=0,n=4,budget=1,events=events,calibration_requests=[0]*16,evaluation_requests=[0,1,2,3,4,2,0,4]*2);validate(c);truth=[hash_state(state_at(events,i)) for i in range(5)];r=replay(c,(0,2),truth)
 assert r['query_work']==12 and r['worst_query_work']==2 and r['query_event_applications']==12
 assert r['queries'][0]['target']==0 and r['queries'][0]['applied_ids']==[]
 assert r['queries'][2]['target']==2 and r['queries'][2]['milestone']==2 and r['queries'][2]['applied_ids']==[]
 assert r['queries'][4]['applied_ids']==[3,4] and r['queries'][5]['applied_ids']==[]
 assert state_at(events,2)['board']=={'a':2} and state_at(events,3)['board']=={} and state_at(events,4)['chat']==['note']
 cache=materialize(events,(0,2,4));assert cache[0]['board']=={} and cache[2]['board']=={'a':2} and cache[4]['board']=={}
 assert optimize((1,1,1,1),tuple([0]*16),1)==((0,1),0)
 assert optimize((1,1,1,1),tuple([4]*16),1)==((0,4),0)
 assert placements(c)['uniform-work']==(0,2)
 bad=[]
 for key,value in [('n',0),('budget',0),('budget',True),('evaluation_requests',[-1]),('calibration_requests',[5])]:
  b=copy.deepcopy(c);b[key]=value;bad.append(b)
 for field,value in [('cost',0),('id',True),('kind','unknown'),('value','two')]:
  b=copy.deepcopy(c);b['events'][0][field]=value;bad.append(b)
 for b in bad:
  try:validate(b)
  except ValueError:pass
  else:raise AssertionError('Malformed input accepted')
 for positions in [(0,2,2),(0,-1),(0,5),(2,)]:
  try:replay(c,positions,truth)
  except ValueError:pass
  else:raise AssertionError('Malformed milestone set accepted')
 # Use a nonzero suffix to ensure interval/cost corruptions alter a checked field.
 case=cases[0];row=rows[0];query_index=next(i for i,q in enumerate(row['policies']['uniform-position']['queries']) if q['applied_ids']);mutants=[]
 for field in ['work','target','milestone']:
  m=copy.deepcopy(row);m['policies']['uniform-position']['queries'][query_index][field]+=1;mutants.append(m)
 m=copy.deepcopy(row);m['policies']['uniform-position']['queries'][query_index]['applied_ids'].pop();mutants.append(m)
 m=copy.deepcopy(row);m['policies']['uniform-position']['queries'][query_index]['state_sha256']='0'*64;mutants.append(m)
 m=copy.deepcopy(row);m['reference_states'][1]['page']='wrong';mutants.append(m)
 m=copy.deepcopy(row);m['policies']['calibrated']['milestones'][-1]=c['n']+1;mutants.append(m)
 m=copy.deepcopy(row);m['calibration_objective']+=1;mutants.append(m)
 for m in mutants:
  try:check_case(case,m)
  except AssertionError:pass
  else:raise AssertionError('Saved corruption undetected')
 if not a.skip_replay:
  with tempfile.TemporaryDirectory() as t:
   out=Path(t);subprocess.run([sys.executable,str(ROOT/'research/study.py'),'--output',str(out)],check=True,capture_output=True)
   for name in ['study.json','summary.json']:assert (out/name).read_bytes()==(ROOT/'results'/name).read_bytes(),name
   subprocess.run([sys.executable,str(ROOT/'research/check.py'),'--results',str(out),'--report',str(out/'independent.json')],check=True,capture_output=True)
 report=dict(passed=True,hand_assertion_groups=9,invalid_contexts_rejected=len(bad),invalid_milestone_sets_rejected=4,planted_corruptions_detected=len(mutants),clean_same_environment_replay_byte_identical=not a.skip_replay,fresh_outputs_independently_checked=not a.skip_replay,original_outputs_preserved=True,seconds=time.perf_counter()-start)
 (ROOT/'analysis').mkdir(exist_ok=True);(ROOT/'analysis/controls.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
