#!/usr/bin/env python3
"""Start a project from one long video.   prepare.py <video file> <project folder>
Makes <project>/src.mp4 (a link to the video, nothing is copied), audio_16k.wav for the scan and transcript, and the folders the other scripts use."""
import sys, os, subprocess, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import probe
v,P=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2])
for d in ('scan/full','specs','work','out','audio/music','audio/sfx'): os.makedirs(os.path.join(P,d),exist_ok=True)
src=os.path.join(P,'src.mp4')
if os.path.lexists(src): os.remove(src)
try: os.symlink(v,src)
except OSError: import shutil; shutil.copy(v,src)                      # Windows without link rights
w,h,fps,dur=probe(src)
a=os.path.join(P,'audio_16k.wav')
if not os.path.exists(a): subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-vn','-ac','1','-ar','16000',a],check=True)
json.dump(dict(video=v,width=w,height=h,fps=round(fps,3),duration=round(dur,1)),open(os.path.join(P,'project.json'),'w'),indent=1)
print(f"project {P}\nsource  {w}x{h}  {fps:.2f} fps  {dur/60:.1f} min\nnext    scan.py {P}   then   transcribe.py {P} --lang <code>")
