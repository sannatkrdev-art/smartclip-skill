#!/usr/bin/env python3
"""Transcribe the source in 10-minute pieces. Safe to stop and rerun: finished pieces are skipped.
  transcribe.py <project> --lang hi [--prompt "a few typical words"] [--model medium] [--device auto|cpu|cuda|mps] [--candidates] [--reverse]
--candidates  only the windows in scan/candidates.json (quick mode for very long sources)
--reverse     work from the end backwards, so a second copy of this script can run at the same time and meet the first in the middle
Writes scan/full/NNN.json, then scan/transcript.json and scan/transcript.txt ("[seconds] text" lines).
The transcript is a LEAD, not the truth: names, slang and anything under music come out wrong. Check every line you use with tools.py words."""
import sys, os, json, wave, time, argparse, numpy as np
ap=argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--lang',default=None); ap.add_argument('--prompt',default=None); ap.add_argument('--model',default='medium')
ap.add_argument('--device',default='auto'); ap.add_argument('--candidates',action='store_true'); ap.add_argument('--reverse',action='store_true'); a=ap.parse_args()
from faster_whisper import WhisperModel
P=os.path.abspath(a.project); w=wave.open(os.path.join(P,'audio_16k.wav')); N=w.getnframes()/16000; F=os.path.join(P,'scan','full'); os.makedirs(F,exist_ok=True)
if a.candidates: jobs=[(f"c{c['id']:03d}",c['t0'],c['t1']-c['t0']) for c in json.load(open(os.path.join(P,'scan','candidates.json')))]
else: CH,OV=600,4; jobs=[(f"{i:03d}",i*CH,min(CH+OV,N-i*CH)) for i in range(int(N//CH)+1) if N-i*CH>1]
if a.reverse: jobs.reverse()
m=None
for name,t0,d in jobs:
    out=os.path.join(F,name+'.json')
    if os.path.exists(out): continue
    if m is None:
        import platform; order=[a.device] if a.device!='auto' else (['mps','cpu'] if platform.machine()=='arm64' and sys.platform=='darwin' else ['cuda','cpu'])
        for dv in order:                                               # fastest device that loads; cpu always works
            try: m=WhisperModel(a.model,device=dv,compute_type='int8' if dv=='cpu' else 'float16',cpu_threads=4); print('transcribing on',dv,flush=True); break
            except Exception as e: print('cannot use',dv,'-',str(e)[:80],flush=True)
        if m is None: sys.exit('no usable device')
    w.setpos(int(t0*16000)); x=np.frombuffer(w.readframes(int(d*16000)),dtype=np.int16).astype(np.float32)/32768; st=time.time()
    segs,_=m.transcribe(x,language=a.lang,vad_filter=True,beam_size=1,condition_on_previous_text=False,temperature=0.0,no_repeat_ngram_size=3,repetition_penalty=1.1,initial_prompt=a.prompt)
    S=[dict(s=round(g.start+t0,1),e=round(g.end+t0,1),t=g.text.strip()) for g in segs]
    if os.path.exists(out): continue                                   # another worker finished this piece first
    json.dump(dict(t0=t0,segs=S),open(out,'w'),ensure_ascii=False); print(name,len(S),'lines',round(time.time()-st),'s',flush=True)
A=[]
for f in sorted(os.listdir(F)):
    if f.endswith('.json'): A+=json.load(open(os.path.join(F,f)))['segs']
A.sort(key=lambda g:g['s']); B=[]
for g in A:                                                            # the 4 s overlap between pieces repeats a line or two
    if B and g['s']<B[-1]['e']-0.5 and g['t'][:12]==B[-1]['t'][:12]: continue
    B.append(g)
json.dump(B,open(os.path.join(P,'scan','transcript.json'),'w'),ensure_ascii=False)
open(os.path.join(P,'scan','transcript.txt'),'w').write('\n'.join(f"[{g['s']:.0f}] {g['t']}" for g in B))
print(len(B),'lines -> scan/transcript.txt')
