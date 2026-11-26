#!/usr/bin/env python3
"""Pass 1, no AI cost: find the loud / excited moments from the audio alone.   scan.py <project> [--n 110] [--skip 300] [--gap 180]
Writes scan/candidates.json: windows of 45 s around each loudness peak (28 s before, 17 s after), one per --gap seconds.
Loud is only a lead: laughter, shouting and game noise all look the same here. The transcript decides."""
import sys, os, wave, json, argparse, numpy as np
ap=argparse.ArgumentParser(); ap.add_argument('project'); ap.add_argument('--n',type=int,default=110); ap.add_argument('--skip',type=float,default=300); ap.add_argument('--gap',type=float,default=180); a=ap.parse_args()
P=os.path.abspath(a.project); w=wave.open(os.path.join(P,'audio_16k.wav')); sr=w.getframerate(); H=sr//2; n=w.getnframes()//H; db=np.zeros(n,dtype=np.float32)
for i in range(0,n,7200):
    m=min(7200,n-i); x=np.frombuffer(w.readframes(m*H),dtype=np.int16).astype(np.float32)/32768
    x=x[:m*H].reshape(m,H); db[i:i+m]=20*np.log10(np.sqrt((x**2).mean(axis=1))+1e-6)
sm=np.convolve(db,np.ones(6)/6,'same')                                  # 3 s smoothing
base=np.array([np.median(db[max(0,i-240):i+240]) for i in range(0,n,20)]); base=np.repeat(base,20)[:n]   # what "normal" sounds like around each moment
score=sm-base; skip=int(min(a.skip,n/2/4)*2); score[:skip]=-99; g=int(a.gap*2); picks=[]; s=score.copy()
while len(picks)<a.n:
    i=int(np.argmax(s))
    if s[i]<3: break
    picks.append((i/2,float(s[i]),float(sm[i]))); s[max(0,i-g):i+g]=-99
picks.sort(); C=[dict(id=j,peak=round(t,1),t0=round(max(0,t-28),1),t1=round(min(n/2,t+17),1),lift=round(l,1),db=round(b,1)) for j,(t,l,b) in enumerate(picks)]
json.dump(C,open(os.path.join(P,'scan','candidates.json'),'w'),indent=0); print(f"{len(C)} candidates from {n/7200:.2f} hours -> scan/candidates.json")
