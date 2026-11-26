#!/usr/bin/env python3
"""Machine checks on a finished file, before a person looks at it.     review.py <video.mp4> [--max-gap 1.5]
Checks: size and frame rate, black frames, loudness (target -14 LUFS, peak under -1 dB), stretches with no voice or sound.
Writes a contact sheet next to the file (<name>.review.jpg). The checks find broken files; only looking at the sheet finds a bad edit."""
import sys, os, re, subprocess, argparse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import probe, loudness, run
ap=argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--max-gap',type=float,default=1.5); a=ap.parse_args(); v=a.video; w,h,fps,dur=probe(v); bad=[]
print(f"file      {v}\npicture   {w}x{h}  {fps:.2f} fps  {dur:.1f} s")
if (w,h) not in ((1080,1920),(1920,1080)): bad.append(f"size is {w}x{h}, expected 1080x1920 or 1920x1080")
if h>w and dur>180: bad.append(f"vertical clip is {dur:.0f} s; Shorts and Reels are best under 60-90 s")
r=subprocess.run(['ffmpeg','-v','error','-i',v,'-vf','fps=6,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-','-an','-f','null','-'],capture_output=True,text=True).stdout
ts=re.findall(r'pts_time:([\d.]+)',r); ys=re.findall(r'YAVG=([\d.]+)',r); dark=[float(t) for t,y in zip(ts,ys) if float(y)<=14]
print(f"black     {len(dark)} of {len(ys)} sampled frames"+(f"  at {', '.join(f'{t:.1f}' for t in dark[:8])} s" if dark else ''))
if dark: bad.append("black frames found")
I,pk=loudness(v); print(f"loudness  {I} LUFS, peak {pk} dB")
if I is None: bad.append("no audio")
else:
    if abs(I+14)>1.5: bad.append(f"loudness {I} LUFS is not near -14")
    if pk is not None and pk>-0.5: bad.append(f"peak {pk} dB is too hot")
r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',v,'-vn','-af',f'silencedetect=noise=-38dB:d={a.max_gap}','-f','null','-'],capture_output=True,text=True).stderr
gaps=[(float(s),float(d)) for s,d in zip(re.findall(r'silence_start: ([\d.]+)',r),re.findall(r'silence_duration: ([\d.]+)',r))]
gaps=[(e-d,d) for e,d in zip([float(x) for x in re.findall(r'silence_end: ([\d.]+)',r)],[float(x) for x in re.findall(r'silence_duration: ([\d.]+)',r)])]
gaps=[(s,d) for s,d in gaps if not (s>dur-3.6 and s+d>dur-0.3)]                 # a quiet end card is fine
print(f"quiet     {len(gaps)} stretches over {a.max_gap} s"+(': '+', '.join(f'{s:.1f}s (+{d:.1f})' for s,d in gaps[:10]) if gaps else ''))
if gaps: bad.append("dead air: trim these stretches or check they are a deliberate pause")
n=24; cols=8 if h>w else 6; rows=(n+cols-1)//cols; sheet=os.path.splitext(v)[0]+'.review.jpg'
run(['-i',v,'-vf',f"fps={n/dur:.4f},scale={270 if h>w else 320}:-2,tile={cols}x{rows}",'-frames:v','1','-update','1',sheet]); print(f"sheet     {sheet}")
print('RESULT    '+('PASS (now look at the sheet and the checklist)' if not bad else 'FIX: '+'; '.join(bad))); sys.exit(1 if bad else 0)
