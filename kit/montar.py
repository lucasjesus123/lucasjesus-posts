#!/usr/bin/env python3
"""Monta Short no formato do barco.
uso: python3 montar.py clipe.mp4 saida.mp4 "Linha fina" "Linha forte 1|Linha forte 2" "Referencia" [altura do texto, padrao 400]
A frase nunca pode cobrir rosto: confira o quadro e diminua a altura se preciso (minimo 170).
Clipe de ate 5 s (mesmo quadro no inicio e no fim) e repetido 2x. Precisa: ffmpeg, Pillow."""
import sys,os,subprocess,tempfile
from PIL import Image,ImageDraw,ImageFont,ImageFilter
clip,out,fina,forte,ref=sys.argv[1:6]
Y=int(sys.argv[6]) if len(sys.argv)>6 else 400
here=os.path.dirname(os.path.abspath(__file__));FT=os.path.join(here,'instrument-serif.ttf')
W,H=1080,1920;C=(247,233,196,255)
im=Image.new('RGBA',(W,H));sh=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);ds=ImageDraw.Draw(sh)
def fit(t,size,tr,mx=860):
    while True:
        F=ImageFont.truetype(FT,size);w=sum(F.getlength(c)+tr for c in t)-tr
        if w<=mx:return F,w,size
        size-=2
def line(t,y,size,bold,tr,col):
    F,w,size=fit(t,size,tr);x=(W-w)/2
    for c in t:
        ds.text((x,y),c,font=F,fill=(0,0,0,235),stroke_width=bold+3,stroke_fill=(0,0,0,235))
        d.text((x,y),c,font=F,fill=col,stroke_width=bold,stroke_fill=col);x+=F.getlength(c)+tr
    return size
y=Y
s=line(fina,y,112,0,-2,C);y+=int(s*1.0)
fs=min(fit(l,138,-2)[2] for l in forte.split('|'))
for l in forte.split('|'):
    line(l,y,fs,2,-2,C);y+=int(fs*.89)
line(ref,y+38,46,0,.5,(247,233,196,225))
p=tempfile.mktemp(suffix='.png');Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)),im).save(p)
dur=float(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration','-of','csv=p=0',clip]))
n=2 if dur<=5.5 else 1
v=f"[0:v]scale=1098:1920:flags=lanczos,crop=1080:1920,fps=24,unsharp=5:5:0.4,setsar=1"
if n==2: v+=",split[a1][a2];[a1][a2]concat=n=2:v=1:a=0"
v+="[b];[b][1:v]overlay,format=yuv420p[v]"
# som: clipe em WAV, emenda com cruzamento curto, sempre do tamanho do video
tot=dur*n;w1=tempfile.mktemp(suffix='.wav');w2=tempfile.mktemp(suffix='.wav')
run=lambda *a:subprocess.check_call(['ffmpeg','-v','error','-y',*a])
run('-i',clip,'-vn','-ac','2','-ar','48000','-af','highpass=f=35',w1)
import wave,array
with wave.open(w1) as f: x=array.array('h',f.readframes(f.getnframes()))
L=len(x)//2;X=int(.3*48000);need=int(tot*48000);o=list(x)
while len(o)//2<need:
    b=len(o)//2-X
    for k in range(X):
        g=k/X
        for c in (0,1): o[2*(b+k)+c]=int(o[2*(b+k)+c]*(1-g)**.5+x[2*k+c]*g**.5)
    o+=x[2*X:]
o=array.array('h',[max(-32768,min(32767,v_)) for v_ in o[:2*need]])
with wave.open(w2,'w') as f: f.setnchannels(2);f.setsampwidth(2);f.setframerate(48000);f.writeframes(o.tobytes())
run('-i',clip,'-i',p,'-i',w2,'-filter_complex',v+';[2:a]loudnorm=I=-20:TP=-2:LRA=7,aresample=48000[a]','-map','[v]','-map','[a]','-t',str(tot),'-c:v','libx264','-crf','19','-preset','medium','-c:a','aac','-b:a','160k','-movflags','+faststart',out)
print(out,dur*n,'s',os.path.getsize(out))
