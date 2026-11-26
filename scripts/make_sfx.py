"""Make three plain fallback sounds (pop, swipe, impact) so a build never fails for a missing file.
They are synthesised here, so they are free to use. Licensed sounds the user puts in <project>/audio/sfx/ win over these."""
import os, subprocess
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','sfx'); os.makedirs(D,exist_ok=True)
S={'pop':"sine=f=520:d=0.09,afade=t=out:st=0.02:d=0.07,volume=0.9",
   'swipe':"anoisesrc=d=0.32:c=pink:a=0.8,highpass=f=900,lowpass=f=6000,afade=t=in:st=0:d=0.16,afade=t=out:st=0.16:d=0.16",
   'impact':"sine=f=58:d=0.7,afade=t=out:st=0.03:d=0.67,volume=1.6[a];anoisesrc=d=0.12:c=brown:a=0.9,lowpass=f=900,afade=t=out:st=0:d=0.12[b];[a][b]amix=inputs=2:normalize=0"}
for k,f in S.items():
    o=os.path.join(D,k+'.wav')
    if os.path.exists(o): continue
    subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f,'-ar','48000','-ac','2',o],check=True); print('made',o)
