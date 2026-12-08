"""Freeze authored transcripts and separate navigation lists before evaluation."""
from pathlib import Path
import datetime,hashlib,itertools,json
ROOT=Path(__file__).resolve().parents[1];KINDS=['chat','set','delete','navigate'];PATTERNS=['uniform','early','late','middle','edges','chat']
def requests(name,n,events):
 if name=='uniform':return [i*n//15 for i in range(16)]
 values={'early':[0,1,2,3],'late':[n-3,n-2,n-1,n],'middle':[n//2-1,n//2,n//2+1,n//2],'edges':[1,n-1],'chat':[e['id'] for e in events if e['kind']=='chat']}[name]
 return [values[i%len(values)] for i in range(16)]
def main():
 out=ROOT/'inputs/cohort.json';assert not out.exists(),'Preserve frozen cohort';cases=[]
 for n,phase,profile,k,train,test in itertools.product([8,12,16],range(3),['flat','chat-heavy','board-heavy'],[1,2,3],PATTERNS,PATTERNS):
  events=[]
  for i in range(1,n+1):
   kind=KINDS[(i-1+phase)%4];cost=9 if (profile=='chat-heavy' and kind=='chat') or (profile=='board-heavy' and kind in ['set','delete']) else 1
   payload={'chat':{'text':f'note-{i}'},'set':{'key':f'item-{i%3}','value':2*i+phase},'delete':{'key':f'item-{i%3}'},'navigate':{'page':f'document-{i}'}}[kind]
   events.append(dict(id=i,kind=kind,cost=cost,**payload))
  cases.append(dict(id=len(cases)+1,n=n,phase=phase,profile=profile,budget=k,calibration_pattern=train,evaluation_pattern=test,events=events,calibration_requests=requests(train,n,events),evaluation_requests=requests(test,n,events)))
 assert len(cases)==2916;b=(json.dumps(cases,separators=(',',':'))+'\n').encode();out.write_bytes(b);seal=dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),cases=len(cases),cohort_sha256=hashlib.sha256(b).hexdigest(),protocol_sha256=hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest(),paper_sha256='576144c3309ce06254400b1ecdb292004b37a90664c7dcb52fef2fd80b3fd828',outcomes_examined=False);(ROOT/'inputs/seal.json').write_text(json.dumps(seal,indent=2)+'\n');print(json.dumps(seal,indent=2))
if __name__=='__main__':main()
