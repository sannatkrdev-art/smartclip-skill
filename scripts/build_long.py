#!/usr/bin/env python3
"""Build one horizontal long video (1920x1080, 30 fps): many lines grouped into chapters.     build_long.py <project> <spec.json>
Output: <project>/out/<name>.mp4 and a contact sheet <project>/work/<name>/qa.jpg.

spec = {
 "name": "long_rage",
 "title": ["LINE ONE", "LINE TWO"],            # 2.6 s title card on a blurred frame. Optional.
 "accent": "#FFD60A",
 "music": ["a.wav", {"file": "b.wav", "start": 12}],   # files in <project>/audio/music. The bed changes track at a chapter change so it never loops for minutes. Optional.
 "music_vol": 0.14,
 "cap_y": 0.77, "cap_size": 68,                # caption height as a share of the frame (keep clear of the source's own subtitles) and size (68 reads on a phone)
 "label_pos": "tr",                            # chapter label corner: tr or tl. It must not cover the speaker.
 "chapters": [ {"label": "HE HATES THE MAP",   # max 5 words, the speaker's own words where possible
                "segs": [ {"t0": 812.4, "dur": 9.2, "caps": [[0.3, 2.0, "Ye *map* kya hai"]]} ]} ],
 "impact": true,                               # hit sound on the first caption of the very last segment
 "outro": {"line1": "SUBSCRIBE FOR MORE", "line2": "full video on the channel"}     # optional
}
Cuts inside a chapter are plain hard cuts. A chapter change gets a white flash, a swipe sound and the numbered label for 3 s."""
import sys, os, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
P,SRC=project(sys.argv[1]); S=json.load(open(sys.argv[2])); name=S['name']; W=os.path.join(P,'work',name); os.makedirs(W,exist_ok=True); os.makedirs(os.path.join(P,'out'),exist_ok=True)
_,_,_,sdur=probe(SRC); ACC=S.get('accent','#FFD60A'); accA=ass_colour(ACC); CY=int(1080*S.get('cap_y',0.77)); CS=S.get('cap_size',68); LP=S.get('label_pos','tr')
HEAD=("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
 "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
 "Style: T1,Anton,150,&H00FFFFFF,&H00FFFFFF,&H00140B0B,&H96000000,0,0,0,0,100,100,2,0,1,9,4,5,40,40,40,1\n"
 f"Style: T2,Anton,190,{accA},{accA},&H00140B0B,&H96000000,0,0,0,0,100,100,2,0,1,10,5,5,40,40,40,1\n"
 "Style: Lab,Anton,66,&H00FFFFFF,&H00FFFFFF,&H00140B0B,&H96000000,0,0,0,0,100,100,1,0,1,6,3,7,40,40,40,1\n"
 f"Style: Cap,Montserrat Black,{CS},&H00FFFFFF,&H00FFFFFF,&H00140B0B,&H96000000,0,0,0,0,100,100,0,0,1,6,3,5,60,60,40,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
vlist=[]; alist=[]; T=0.0; marks=[]; chap_at=[]; k=0; allsegs=[(ci,si,g) for ci,c in enumerate(S['chapters']) for si,g in enumerate(c['segs'])]
title=S.get('title') or []
def enc(inp,fc,D,out): run([*inp,'-filter_complex',fc,'-map','[v]','-an','-r','30','-frames:v',str(round(D*30)),'-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p',out])
FIT="fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080"
if title:
    D=2.6; a=HEAD+f"Dialogue: 1,{tc(0.1)},{tc(D)},T1,,0,0,0,,{{\\pos(960,440)\\fscx135\\fscy135\\t(0,180,\\fscx100\\fscy100)\\fad(60,0)}}{title[0]}\n"
    if len(title)>1: a+=f"Dialogue: 1,{tc(0.3)},{tc(D)},T2,,0,0,0,,{{\\pos(960,640)\\frz-2\\fscx140\\fscy140\\t(0,200,\\fscx100\\fscy100)\\fad(60,0)}}{title[1]}\n"
    ap=os.path.join(W,'title.ass'); open(ap,'w').write(a); o=os.path.join(W,'v_title.mp4')
    enc(['-ss',str(allsegs[0][2]['t0']),'-t',str(D+0.2),'-i',SRC],f"[0:v]{FIT},gblur=sigma=24,eq=brightness=-0.22:saturation=1.15,ass='{esc(ap)}':fontsdir='{esc(FONTS)}',fade=t=out:st={D-0.15}:d=0.15:color=white[v]",D,o)
    run(['-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t',str(D),os.path.join(W,'a_title.wav')]); vlist.append(o); alist.append(os.path.join(W,'a_title.wav')); T+=D
for ci,si,g in allsegs:
    D=round(float(g['dur'])*30)/30; g['dur']=D
    if g['t0']<0 or g['t0']+D>sdur: sys.exit(f"chapter {ci+1} segment {si} is outside the source")
    a=HEAD
    if si==0:
        chap_at.append(T); lab=S['chapters'][ci].get('label','')
        if lab:
            pos="\\an9\\pos(1870,46)" if LP=='tr' else "\\an7\\pos(50,46)"
            a+=f"Dialogue: 3,{tc(0.05)},{tc(min(3.0,D))},Lab,,0,0,0,,{{{pos}\\fscx125\\fscy125\\t(0,150,\\fscx100\\fscy100)\\fad(60,200)}}{{\\c{accA}}}{ci+1}.  {{\\c&HFFFFFF&}}{lab}\n"
    for c0,c1,t in g.get('caps',[]): a+=f"Dialogue: 2,{tc(c0)},{tc(min(c1,D))},Cap,,0,0,0,,{{\\an5\\pos(960,{CY})\\fscx110\\fscy110\\t(0,90,\\fscx100\\fscy100)}}{accent_text(t,accA)}\n"
    ap=os.path.join(W,f'c{k}.ass'); open(ap,'w').write(a); raw=os.path.join(W,f'raw{k}.mov')
    run(['-ss',str(g['t0']),'-t',str(D+0.1),'-i',SRC,'-c:v','libx264','-crf','14','-preset','fast','-c:a','pcm_s16le','-ar','48000',raw])
    flash=",fade=t=in:st=0:d=0.12:color=white" if si==0 and (ci>0 or title) and not g.get('soft') else ""
    o=os.path.join(W,f'v{k:03d}.mp4'); enc(['-t',str(D),'-i',raw],f"[0:v]{FIT},scale=w='2*floor(960*(1+0.03*t/{D}))':h='2*floor(540*(1+0.03*t/{D}))':eval=frame:flags=bicubic,crop=1920:1080,unsharp=5:5:0.35,ass='{esc(ap)}':fontsdir='{esc(FONTS)}'{flash}[v]",D,o)
    w=os.path.join(W,f'a{k:03d}.wav'); run(['-t',str(D),'-i',raw,'-vn','-af',f"{A48},afade=t=in:st=0:d=0.03,afade=t=out:st={D-0.04:.3f}:d=0.04,apad=whole_dur={D}",'-t',str(D),w])
    vlist.append(o); alist.append(w); marks.append((T,g)); T+=D; k+=1; os.remove(raw)
OUT=outro_card(W,S,1920,1080); OD=2.6 if OUT else 0.0
if OUT: vlist.append(OUT)
open(os.path.join(W,'v.txt'),'w').write('\n'.join(f"file '{v}'" for v in vlist)); open(os.path.join(W,'a.txt'),'w').write('\n'.join(f"file '{v}'" for v in alist))
pic=os.path.join(W,'pic.mp4'); run(['-f','concat','-safe','0','-i',os.path.join(W,'v.txt'),'-r','30','-c:v','libx264','-crf','18','-preset','fast','-pix_fmt','yuv420p',pic])
voice=os.path.join(W,'voice.wav'); run(['-f','concat','-safe','0','-i',os.path.join(W,'a.txt'),'-af','loudnorm=I=-15:TP=-2.5:LRA=11','-ar','48000',voice])
TT=T+OD; ins=['-i',voice]; n=1; af="[0:a]asplit=2[vo][key];"; labs='[vo]'; tracks=[t if isinstance(t,dict) else dict(file=t) for t in (S.get('music') or [])]
def add(path,vol,at):
    global ins,n,af,labs
    ins+=['-i',path]; d=int(max(0,at)*1000); af+=f"[{n}:a]{A48},volume={vol},adelay={d}|{d}[x{n}];"; labs+=f'[x{n}]'; n+=1
if tracks:
    nc=len(chap_at); cuts=[0.0]+[chap_at[min(nc-1,round(j*nc/len(tracks)))] for j in range(1,len(tracks))]+[TT]; beds=''
    for j,t in enumerate(tracks):
        a0,a1=cuts[j],cuts[j+1]; d=int(a0*1000); L=a1-a0+0.5
        if L<1: continue
        ins+=['-ss',str(t.get('start',0)),'-i',music(P,t['file'])]; af+=f"[{n}:a]{A48},atrim=duration={L},volume={S.get('music_vol',0.14)},afade=t=in:st=0:d=0.5,afade=t=out:st={L-(1.5 if j==len(tracks)-1 else 0.6):.2f}:d={1.5 if j==len(tracks)-1 else 0.6},adelay={d}|{d}[m{j}];"; beds+=f'[m{j}]'; n+=1
    af+=f"{beds}amix=inputs={beds.count('[')}:normalize=0:dropout_transition=0[mu];[mu][key]sidechaincompress=threshold=0.06:ratio=4:attack=15:release=300[duck];"; labs+='[duck]'
else: af+="[key]anullsink;"
if title: add(sfx(P,'pop'),0.35,0.1)
for j,t in enumerate(chap_at):
    if j>0 or title: add(sfx(P,'swipe'),0.22,t-0.15)
if S.get('impact',True) and marks and marks[-1][1].get('caps'): add(sfx(P,'impact'),0.3,marks[-1][0]+marks[-1][1]['caps'][0][0]-0.03)
if OUT: add(sfx(P,'pop'),0.35,T+0.1)
af+=f"{labs}amix=inputs={labs.count('[')}:normalize=0:dropout_transition=0,apad=whole_dur={TT},alimiter=limit=0.7:level=0[a]"
mix=os.path.join(W,'mix.wav'); run([*ins,'-filter_complex',af,'-map','[a]','-t',str(TT),mix]); out=os.path.join(P,'out',name+'.mp4'); final_mux(pic,mix,out)
step=max(2.0,TT/30); cols=6; rows=int(TT/step)//cols+1; run(['-i',out,'-vf',f"fps=1/{step:.2f},scale=320:-2,tile={cols}x{rows}",'-frames:v','1','-update','1',os.path.join(W,'qa.jpg')])
for f in os.listdir(W):
    if f.endswith(('.mp4','.wav','.txt')): os.remove(os.path.join(W,f))
I,pk=loudness(out); print(f"built {out} | {TT:.1f} s ({TT/60:.1f} min) | {len(S['chapters'])} chapters, {len(marks)} segments | loudness {I} LUFS, peak {pk} dB | qa {os.path.join(W,'qa.jpg')}")
for j,t in enumerate(chap_at): print(f"  chapter {j+1} at {int(t//60)}:{t%60:04.1f}  {S['chapters'][j].get('label','')}")
print(f"now run: review.py {out}")
