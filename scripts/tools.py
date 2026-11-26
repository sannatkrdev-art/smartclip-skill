#!/usr/bin/env python3
"""Small tools for choosing exact cuts. All times are seconds in the source; all boxes are SOURCE pixels.
  tools.py sheet  <project> <t0> <dur> [name]    contact sheet, one frame every 2.5 s with the time printed -> work/<name>_sheet.jpg
  tools.py grid   <project> <t> [name]           one frame with a labelled grid (labels are source pixels), to read the speaker box and the content crop
  tools.py words  <project> <t0> <dur> [--lang hi] [--prompt "..."]     word timings (seconds from t0). Right for WHAT is said; times drift up to about 0.5 s
  tools.py levels <project> <t0> <dur>           voice level every 0.05 s as a strip of digits, to place a cut exactly where speech starts and ends"""
import sys, os, subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import run, project, probe
cmd=sys.argv[1]; P,SRC=project(sys.argv[2]); W=os.path.join(P,'work'); os.makedirs(W,exist_ok=True)
if cmd=='sheet':
    t0,d=float(sys.argv[3]),float(sys.argv[4]); nm=sys.argv[5] if len(sys.argv)>5 else f"{int(t0)}"; n=int(d/2.5)+1; rows=(n+4)//5; o=os.path.join(W,nm+'_sheet.jpg')
    run(['-ss',str(t0),'-t',str(d),'-i',SRC,'-vf',f"fps=1/2.5,scale=640:-2,drawtext=text='%{{eif\\:t+{t0}\\:d}}':fontcolor=yellow:fontsize=26:x=6:y=6:box=1:boxcolor=black,tile=5x{rows}",'-frames:v','1','-update','1',o]); print(o)
elif cmd=='grid':
    t=float(sys.argv[3]); nm=sys.argv[4] if len(sys.argv)>4 else f"{int(t)}"; w,h,_,_=probe(SRC); k=1280/w; gh=int(h*k/2)*2; st=max(40,int(round(w/16/40))*40)
    lab=''.join(f",drawtext=text='{x}':x={int(x*k)+2}:y=2:fontsize=13:fontcolor=yellow:box=1:boxcolor=black@0.6" for x in range(0,w,st*2))+''.join(f",drawtext=text='{y}':x=2:y={int(y*k)+2}:fontsize=13:fontcolor=yellow:box=1:boxcolor=black@0.6" for y in range(st,h,st))
    o=os.path.join(W,nm+'_grid.png'); run(['-ss',str(t),'-i',SRC,'-frames:v','1','-update','1','-vf',f'scale=1280:{gh},drawgrid=w={st*k}:h={st*k}:t=1:c=yellow@0.45'+lab,o]); print(o,f'(grid step {st} source px, frame {w}x{h})')
elif cmd=='words':
    import argparse; ap=argparse.ArgumentParser(); ap.add_argument('t0',type=float); ap.add_argument('dur',type=float); ap.add_argument('--lang',default=None); ap.add_argument('--prompt',default=None); ap.add_argument('--model',default='medium'); a=ap.parse_args(sys.argv[3:])
    wav=os.path.join(W,'_words.wav'); run(['-ss',str(a.t0),'-t',str(a.dur),'-i',SRC,'-vn','-ac','1','-ar','16000',wav])
    import wave, numpy as np; from faster_whisper import WhisperModel
    m=WhisperModel(a.model,device='cpu',compute_type='int8',cpu_threads=4); w=wave.open(wav); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(x,language=a.lang,vad_filter=False,word_timestamps=True,condition_on_previous_text=False,temperature=0.0,initial_prompt=a.prompt)
    for s in segs: print(' '.join(f'{wd.word.strip()}[{wd.start:.2f}-{wd.end:.2f}]' for wd in (s.words or [])))
    os.remove(wav)
elif cmd=='levels':
    import numpy as np; t0,d=float(sys.argv[3]),float(sys.argv[4])
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(t0),'-t',str(d),'-i',SRC,'-vn','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    x=np.frombuffer(r,dtype=np.int16).astype(np.float32)/32768; H=800; n=len(x)//H; db=20*np.log10(np.sqrt((x[:n*H].reshape(n,H)**2).mean(axis=1))+1e-6)
    print('one digit = 0.05 s; 0 = silence (below -54 dB), 9 = loud (above -14 dB); 20 digits per second')
    for i in range(0,n,20): print(f"{i*0.05:6.2f}  "+''.join(str(int(min(9,max(0,(v+54)/4.5)))) for v in db[i:i+20]))
else: sys.exit(__doc__)
