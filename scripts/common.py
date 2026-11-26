"""Shared helpers for the smartclip builders."""
import os, re, json, subprocess, sys
SKILL=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); FONTS=os.path.join(SKILL,'fonts')
NICE=[] if os.name=='nt' else ['nice','-n','10']
def run(a): subprocess.run([*NICE,'ffmpeg','-v','error','-y','-threads','4',*a],check=True)   # low priority, 4 threads: keeps the machine usable
def tc(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def esc(p): return p.replace('\\','/').replace(':','\\:').replace("'","\\'").replace(',','\\,')          # path inside an ffmpeg filter
def probe(p):
    r=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate:format=duration','-of','json',p],capture_output=True,text=True)
    j=json.loads(r.stdout); s=j['streams'][0]; a,b=s['r_frame_rate'].split('/'); return int(s['width']),int(s['height']),float(a)/float(b),float(j['format']['duration'])
def project(path):
    P=os.path.abspath(path); src=os.path.join(P,'src.mp4')
    if not os.path.exists(src): sys.exit(f"{P} is not a prepared project (no src.mp4). Run prepare.py first.")
    return P,src
def ass_colour(hexrgb): h=hexrgb.lstrip('#'); return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}&".upper()           # ASS wants BGR
def accent_text(t,acc):                                                                                 # *word* -> accent colour; *** inside a word stays as stars
    t=t.replace('***','\x00'); t=re.sub(r'\*(.+?)\*',lambda m:'{\\c'+acc+'}'+m.group(1)+'{\\c&HFFFFFF&}',t); return t.replace('\x00','***')
def sfx(P,name):                                                                                        # the user's licensed sound first, else the built-in plain one
    d=os.path.join(P,'audio','sfx')
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.lower().startswith(name) and f.lower().endswith(('.wav','.mp3','.m4a','.aac','.flac')): return os.path.join(d,f)
    f=os.path.join(SKILL,'assets','sfx',name+'.wav')
    if not os.path.exists(f): subprocess.run([sys.executable,os.path.join(SKILL,'scripts','make_sfx.py')],check=True)
    return f
def music(P,name):
    if not name: return None
    for c in (name,os.path.join(P,'audio','music',name)):
        if os.path.exists(c): return c
    sys.exit(f"music file not found: {name} (put it in {P}/audio/music/)")
def loudness(p):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    i=re.findall(r'I:\s+(-?[\d.]+) LUFS',r); k=re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r); return (float(i[-1]) if i else None),(float(k[-1]) if k else None)
A48="aformat=sample_rates=48000:channel_layouts=stereo"
def final_mux(pic,mix,out,target=-14.0):
    I,_=loudness(mix); gain=0 if I is None else max(-6.0,min(8.0,target-I))
    run(['-i',pic,'-i',mix,'-c:v','copy','-af',f'volume={gain:.2f}dB,alimiter=limit=0.84:level=0','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out])
def outro_card(W,spec,w,h,fps=30,dur=2.6):
    """Optional end card: {"line1": "FOLLOW FOR MORE", "line2": "@handle"}. Returns the mp4 path or None."""
    o=spec.get('outro')
    if not o: return None
    acc=ass_colour(spec.get('accent','#FFD60A')); s=h/1920 if h>w else h/1080; cx=w//2
    a=("[Script Info]\nScriptType: v4.00+\n"+f"PlayResX: {w}\nPlayResY: {h}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
       f"Style: A,Anton,{int(170*s)},&H00FFFFFF,&H00FFFFFF,&H00140B0B,&H96000000,0,0,0,0,100,100,2,0,1,6,0,5,40,40,40,1\n"
       f"Style: B,Montserrat Black,{int(84*s)},{acc},{acc},&H00140B0B,&H96000000,0,0,0,0,100,100,0,0,1,5,0,5,40,40,40,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
       f"Dialogue: 1,{tc(0.1)},{tc(dur)},A,,0,0,0,,{{\\pos({cx},{int(h*0.45)})\\fscx130\\fscy130\\t(0,200,\\fscx100\\fscy100)\\fad(80,0)}}{o.get('line1','FOLLOW FOR MORE')}\n")
    if o.get('line2'): a+=f"Dialogue: 1,{tc(0.45)},{tc(dur)},B,,0,0,0,,{{\\pos({cx},{int(h*0.45+190*s)})\\fad(160,0)}}{o['line2']}\n"
    open(os.path.join(W,'outro.ass'),'w').write(a); out=os.path.join(W,'outro.mp4')
    run(['-f','lavfi','-i',f'color=c=0x1A1A2E:s={w}x{h}:r={fps}:d={dur}','-vf',f"ass='{esc(os.path.join(W,'outro.ass'))}':fontsdir='{esc(FONTS)}',format=yuv420p",'-c:v','libx264','-crf','17','-preset','fast','-t',str(dur),out]); return out
