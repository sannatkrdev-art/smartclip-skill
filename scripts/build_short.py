#!/usr/bin/env python3
"""Build one vertical Short / Reel (1080x1920, 30 fps) from a spec.     build_short.py <project> <spec.json>
Output: <project>/out/<name>.mp4 and a QA strip <project>/work/<name>/qa.jpg. Prints length and loudness.

A Short is 1 or more SEGMENTS cut back to back. One segment = a single moment. Several segments on one topic = a theme Short.
spec = {
 "name": "t01_money",
 "layout": "stack",                 # "stack": content window on top + the speaker's camera box bottom-left + captions beside it (streams, gameplay, screen share)
                                    # "crop":  one tall window cut from the frame + captions under the middle (podcasts, interviews, anything without a camera box)
 "hook": ["LINE ONE", "LINE TWO"],  # stays on screen the whole clip. Max 5 words. Optional.
 "accent": "#FF5CCB",               # border + accent word colour. Optional.
 "music": "track.wav", "music_start": 8.0, "music_vol": 0.16,       # file in <project>/audio/music (the user's licensed track). Optional: no music = voice + sounds only.
 "segs": [ {"t0": 10452.0, "dur": 7.4,                              # source seconds. Cut to the words: 3-9 s each
            "cam":  [x, y, w, h],                                   # stack only: the speaker's camera box in SOURCE pixels (read it with tools.py grid; it can move during a stream)
            "main": [x, y, w, h],                                   # optional: which part of the frame fills the content window. Default = full height, centred. Trimmed to the window shape.
            "caps": [[0.2, 2.1, "Bhai main *gareeb*\\Nhoon yaar"]],  # times from the segment start; *accent word*; \\N = line break; max 2 lines of ~16 characters
            "bumps": [0.2],                                         # stack only: small zoom on the camera box at each punch word
            "soft": false } ],                                      # true = a jump cut inside one line: no flash, no swipe sound
 "impact": true,                    # hit sound on the first caption of the LAST segment (the strongest line goes last). A number = seconds into the last segment. false = none
 "outro": {"line1": "FOLLOW FOR MORE", "line2": "@yourhandle"}      # optional 2.6 s end card
}"""
import sys, os, json, subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
P,SRC=project(sys.argv[1]); S=json.load(open(sys.argv[2])); name=S['name']; W=os.path.join(P,'work',name); os.makedirs(W,exist_ok=True); os.makedirs(os.path.join(P,'out'),exist_ok=True)
sw,sh,_,sdur=probe(SRC); LAY=S.get('layout','stack'); assert LAY in ('stack','crop'),'layout must be stack or crop'
MW,MH,MY=(1080,960,326) if LAY=='stack' else (1080,1350,326); CAPX,CAPY,CAPS=(800,1488,60) if LAY=='stack' else (540,1500,66)
ACC=S.get('accent','#FF5CCB'); accA=ass_colour(ACC); accF='0x'+ACC.lstrip('#'); hook=S.get('hook') or []
def even(v): return int(v)//2*2
def fit(box,asp):                                                     # largest box of shape asp inside the given box, same centre, inside the frame
    x,y,w,h=box; w=min(w,sw-x); h=min(h,sh-y)
    if w/h>asp: nw=h*asp; x+=(w-nw)/2; w=nw
    else: nh=w/asp; y+=(h-nh)/2; h=nh
    return even(x),even(y),even(w),even(h)
HEAD=("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
 "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
 "Style: H1,Anton,112,&H00FFFFFF,&H00FFFFFF,&H00140B0B,&H96000000,0,0,0,0,100,100,2,0,1,9,4,5,40,40,40,1\n"
 "Style: H2,Anton,150,&H000AD6FF,&H000AD6FF,&H00140B0B,&H96000000,0,0,0,0,100,100,2,0,1,10,5,5,40,40,40,1\n"
 f"Style: Cap,Montserrat Black,{CAPS},&H00FFFFFF,&H00FFFFFF,&H00140B0B,&H96000000,0,0,0,0,100,100,0,0,1,7,3,5,40,40,40,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
h1=hook[0] if hook else ''; h2=hook[1] if len(hook)>1 else ''; s1=min(100,int(100*17/max(17,len(h1)))); s2=min(100,int(100*15/max(15,len(h2))))
segs=S['segs']; T=0.0; starts=[]; vlist=[]; alist=[]
for i,g in enumerate(segs):
    D=round(float(g['dur'])*30)/30; g['dur']=D; starts.append(T)
    if g['t0']<0 or g['t0']+D>sdur: sys.exit(f"segment {i} ({g['t0']} + {D}) is outside the source ({sdur:.1f} s)")
    raw=os.path.join(W,f'raw{i}.mov'); run(['-ss',str(g['t0']),'-t',str(D+0.1),'-i',SRC,'-c:v','libx264','-crf','14','-preset','fast','-c:a','pcm_s16le','-ar','48000',raw])
    a=HEAD
    if h1:
        if i==0: a+=f"Dialogue: 1,{tc(0.03)},{tc(D)},H1,,0,0,0,,{{\\pos(540,150)\\fscx{s1+35}\\fscy{s1+35}\\t(0,160,\\fscx{s1}\\fscy{s1})\\fad(50,0)}}{h1}\n"
        else:    a+=f"Dialogue: 1,{tc(0)},{tc(D)},H1,,0,0,0,,{{\\pos(540,150)\\fscx{s1}\\fscy{s1}}}{h1}\n"
    if h2:
        if i==0: a+=f"Dialogue: 1,{tc(0.20)},{tc(D)},H2,,0,0,0,,{{\\pos(540,262)\\frz-2\\fscx{s2+40}\\fscy{s2+40}\\t(0,180,\\fscx{s2}\\fscy{s2})\\fad(50,0)}}{h2}\n"
        else:    a+=f"Dialogue: 1,{tc(0)},{tc(D)},H2,,0,0,0,,{{\\pos(540,262)\\frz-2\\fscx{s2}\\fscy{s2}}}{h2}\n"
    for c0,c1,t in g.get('caps',[]):
        a+=f"Dialogue: 2,{tc(c0)},{tc(min(c1,D))},Cap,,0,0,0,,{{\\an5\\pos({CAPX},{CAPY})\\fscx114\\fscy114\\t(0,90,\\fscx100\\fscy100)}}{accent_text(t,accA)}\n"
    ap=os.path.join(W,f'cap{i}.ass'); open(ap,'w').write(a)
    mx,my,mw,mh=fit(g.get('main',[0,0,sw,sh]),MW/MH)
    flash=",fade=t=in:st=0:d=0.14:color=white" if i>0 and not g.get('soft') else ""
    fc=(f"[0:v]fps=30,split={3 if LAY=='stack' else 2}[a][b]{'[c]' if LAY=='stack' else ''};[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=28,eq=brightness=-0.28:saturation=1.1[bg];"
        f"[b]crop={mw}:{mh}:{mx}:{my},scale=w='2*floor({MW//2}*(1+0.035*t/{D}))':h='2*floor({MH//2}*(1+0.035*t/{D}))':eval=frame:flags=bicubic,crop={MW}:{MH},unsharp=5:5:0.4,pad={MW}:{MH+12}:0:6:color={accF}[gp];[bg][gp]overlay=0:{MY}[v1];")
    tail=f"ass='{esc(ap)}':fontsdir='{esc(FONTS)}',eq=contrast=1.04:saturation=1.06{flash},format=yuv420p[v]"
    if LAY=='stack':
        cx,cy,cw,ch=[even(v) for v in g['cam']]; cw=min(cw,sw-cx); ch=min(ch,sh-cy,even(cw*560/488)); fh=even(488*ch/cw)
        Z='(1'+''.join(f"+0.08*exp(-(t-{b})*1.2)*gte(t\\,{b})" for b in g.get('bumps',[]))+')'
        fc+=(f"[c]crop={cw}:{ch}:{cx}:{cy},scale=488:{fh}:flags=lanczos,unsharp=5:5:0.6,pad=500:{fh+12}:6:6:color={accF},scale=w='2*floor(250*{Z})':h='2*floor({(fh+12)//2}*{Z})':eval=frame[fc];"
             f"[v1][fc]overlay=x='40+(500-overlay_w)/2':y='1310+({fh+12}-overlay_h)/2',"+tail)
    else: fc+="[v1]"+tail
    run(['-t',str(D),'-i',raw,'-filter_complex',fc,'-map','[v]','-an','-r','30','-frames:v',str(round(D*30)),'-c:v','libx264','-crf','15','-preset','fast',os.path.join(W,f'v{i}.mp4')])
    run(['-t',str(D),'-i',raw,'-vn','-af',f"{A48},afade=t=in:st=0:d=0.02,afade=t=out:st={D-0.03:.3f}:d=0.03,apad=whole_dur={D}",'-t',str(D),os.path.join(W,f'a{i}.wav')])
    vlist.append(f"file '{os.path.join(W,f'v{i}.mp4')}'"); alist.append(f"file '{os.path.join(W,f'a{i}.wav')}'"); T+=D; os.remove(raw)
open(os.path.join(W,'v.txt'),'w').write('\n'.join(vlist)); open(os.path.join(W,'a.txt'),'w').write('\n'.join(alist))
OUT=outro_card(W,S,1080,1920); OD=2.6 if OUT else 0.0; pic=os.path.join(W,'pic.mp4'); bar=f"drawbox=x=0:y={MY-8}:w='iw*t/{T}':h=8:color=0xFFD60A@0.95:t=fill"
if OUT: run(['-f','concat','-safe','0','-i',os.path.join(W,'v.txt'),'-i',OUT,'-filter_complex',f"[0:v]{bar},setsar=1,format=yuv420p[a];[1:v]fps=30,setsar=1,format=yuv420p[b];[a][b]concat=n=2:v=1[v]",'-map','[v]','-r','30','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p',pic])
else:   run(['-f','concat','-safe','0','-i',os.path.join(W,'v.txt'),'-vf',bar,'-r','30','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p',pic])
voice=os.path.join(W,'voice.wav'); run(['-f','concat','-safe','0','-i',os.path.join(W,'a.txt'),'-af','loudnorm=I=-15:TP=-2.5:LRA=9','-ar','48000',voice])
ins=['-i',voice]; n=1; af="[0:a]asplit=2[vo][key];"; labs='[vo]'; M=music(P,S.get('music'))
def add(path,vol,at):
    global ins,n,af,labs
    ins+=['-i',path]; d=int(max(0,at)*1000); af+=f"[{n}:a]{A48},volume={vol},adelay={d}|{d}[x{n}];"; labs+=f'[x{n}]'; n+=1
if M:
    ins+=['-ss',str(S.get('music_start',0)),'-i',M]
    af+=f"[{n}:a]{A48},atrim=duration={T+OD},volume={S.get('music_vol',0.16)},afade=t=in:st=0:d=0.3,afade=t=out:st={T+OD-0.8:.2f}:d=0.8[mu];[mu][key]sidechaincompress=threshold=0.06:ratio=4:attack=15:release=280[duck];"; labs+='[duck]'; n+=1
else: af+="[key]anullsink;"
add(sfx(P,'pop'),0.35,0.02)
for i,st in enumerate(starts[1:]):
    if not segs[i+1].get('soft'): add(sfx(P,'swipe'),0.22,st-0.15)
IMP=S.get('impact',True)
if IMP is not False and segs[-1].get('caps'):
    it=IMP if (isinstance(IMP,(int,float)) and not isinstance(IMP,bool)) else segs[-1]['caps'][0][0]; add(sfx(P,'impact'),0.32,starts[-1]+it-0.03)
if OUT: add(sfx(P,'pop'),0.35,T+0.1)
af+=f"{labs}amix=inputs={labs.count('[')}:normalize=0:dropout_transition=0,apad=whole_dur={T+OD},alimiter=limit=0.7:level=0[a]"
mix=os.path.join(W,'mix.wav'); run([*ins,'-filter_complex',af,'-map','[a]','-t',str(T+OD),mix])
out=os.path.join(P,'out',name+'.mp4'); final_mux(pic,mix,out)
pts=[]
for st,g in zip(starts,segs):
    c=g.get('caps',[]); pts.append(st+((c[0][0]+c[0][1])/2 if c else g['dur']/2))
fr='+'.join(f'eq(n,{int(p*30)})' for p in pts[:8]); run(['-i',out,'-vf',f"select='{fr}',scale=360:-2,tile={min(8,len(pts))}x1",'-frames:v','1','-update','1','-vsync','0',os.path.join(W,'qa.jpg')])
for f in os.listdir(W):
    if f.endswith(('.mp4','.wav','.txt')): os.remove(os.path.join(W,f))
I,pk=loudness(out); print(f"built {out} | {T+OD:.1f} s | {len(segs)} segments | loudness {I} LUFS, peak {pk} dB | qa {os.path.join(W,'qa.jpg')}\nnow run: review.py {out}")
