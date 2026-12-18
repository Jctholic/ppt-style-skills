import numpy as np, math, json, wave, subprocess, argparse
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import map_coordinates, gaussian_filter1d
from pathlib import Path
p=argparse.ArgumentParser(description="Render a speech-synchronized 2D mouth animation; box and mouth coordinates are in a 1280x720 image.")
p.add_argument('--scene',required=True,type=Path);p.add_argument('--audio',required=True,type=Path);p.add_argument('--words',required=True,type=Path)
p.add_argument('--box',required=True);p.add_argument('--mouth',required=True);p.add_argument('--output',required=True,type=Path)
args=p.parse_args()
fps=25
base=np.asarray(Image.open(args.scene).convert('RGB').resize((1280,720),Image.Resampling.LANCZOS),dtype=np.float32)
X,Y,W,H=map(int,args.box.split(','))
MX,MY,HALF,SLOPE=map(float,args.mouth.split(','))
if min(X,Y)<0 or min(W,H)<=0 or W%2 or H%2 or X+W>1280 or Y+H>720 or not (X<MX<X+W and Y<MY<Y+H and HALF>0):
 raise ValueError("Invalid box or mouth")

arr=base[Y:Y+H,X:X+W].copy()
yy,xx=np.mgrid[0:H,0:W].astype(float);xx+=X;yy+=Y
with wave.open(str(args.audio),'rb') as f:
 assert f.getnchannels()==1 and f.getsampwidth()==2, 'Require mono signed 16-bit PCM WAV'; sr=f.getframerate();audio=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(float)/32768
T=len(audio)/sr;tail=.45;N=math.ceil((T+tail)*fps)
words=json.loads(args.words.read_text(encoding='utf-8'))
syll=[]
for wd in words:
 t=wd['offset']/1e7;d=wd['duration']/1e7;txt=wd['text']
 for k,char in enumerate(txt):
  syll.append((t+d*k/len(txt),t+d*(k+1)/len(txt),char))
closed=set('不布笔悲甫为吾夫风')
rounds=set('诸杜甫吾于书如布忧暮有后')
def rms(t):
 a=max(0,round((t-.025)*sr));b=min(len(audio),round((t+.025)*sr));return np.sqrt(np.mean(audio[a:b]**2)) if b>a else 0
raw=[]
for frame in range(N):
 t=frame/fps
 active=next((v for v in syll if v[0]<=t<v[1]),None)
 if not active:raw.append(0);continue
 a,b,ch=active;phase=(t-a)/(b-a)
 amp=np.clip((rms(t)-.005)/.075,0,1)
 v=(.24+.76*amp)*(math.sin(math.pi*phase)**.7)
 if ch in closed:v*=.78
 raw.append(v)
openings=gaussian_filter1d(raw,.5)
def render(i):
 t=i/fps;o=float(openings[i]);active=next((v for v in syll if v[0]<=t<v[1]),None);ch=active[2] if active else ''
 # lower jaw follows the recorded narration. Taper the deformation to undisturbed skin and beard.
 line=MY+SLOPE*(xx-MX)
 below=1/(1+np.exp(np.clip(-(yy-line-1.5)*1.2,-45,45)))
 taper=np.exp(-((xx-MX)/(HALF*1.75))**2-((yy-MY-14)/(HALF*1.85))**2)
 shift=(HALF*.46)*o*below*taper
 # barely perceptible head sway with no movement near the crop edge
 head=np.exp(-((xx-(MX+9))/max(40,W*.32))**4-((yy-(MY-53))/max(50,H*.35))**4)
 dx=.55*math.sin(t*1.9)*head;dy=.48*math.sin(t*1.15)*head
 sx=xx-X-dx;sy=yy-Y-shift-dy
 frame=np.stack([map_coordinates(arr[:,:,k],[sy,sx],order=1,mode='nearest') for k in range(3)],axis=-1)
 im=Image.fromarray(np.uint8(np.clip(frame,0,255)))
 if o>.075:
  # Draw the opening between the existing lips using a feathered, subpixel
  # warm brown slit rather than a flat oval. The source moustache stays intact.
  A=4;patch=Image.new('RGBA',(W*A,H*A),(0,0,0,0));d=ImageDraw.Draw(patch)
  cx=MX-X;cy=MY-Y;half=HALF*(.88 if ch in rounds else 1.0)+1.0*o;depth=1.2+HALF*.414*o
  pts=[]
  for u in np.linspace(-1,1,40):
   x=cx+u*half; y=cy+SLOPE*u*half-.60*math.sqrt(max(0,1-u*u))*o
   pts.append((round(x*A),round(y*A)))
  for u in np.linspace(1,-1,40):
   x=cx+u*half;y=cy+SLOPE*u*half+depth*math.sqrt(max(0,1-u*u))
   pts.append((round(x*A),round(y*A)))
  d.polygon(pts,fill=(68,37,26,225))
  if depth>4:
   # warm lower inner lip catches a faint reflected light.
   for x in range(round((cx-half*.45)*A),round((cx+half*.45)*A)):
    u=(x/A-cx)/half;y=cy+SLOPE*u*half+depth*math.sqrt(1-u*u)-.6
    d.line((x,round(y*A-1),x,round(y*A+1)),fill=(130,72,47,150),width=1)
  patch=patch.resize((W,H),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(.18));im=Image.alpha_composite(im.convert('RGBA'),patch).convert('RGB')
 return im
# preview mouth states at maximum opening
for path in (args.output,args.output.with_suffix('.max.png'),args.output.with_suffix('.closed.png')):
    if path.exists() or path.is_symlink():p.error(f"Choose a new output name: {path} already exists")
idx=int(np.argmax(openings));args.output.parent.mkdir(parents=True,exist_ok=True);render(idx).save(args.output.with_suffix('.max.png'));render(0).save(args.output.with_suffix('.closed.png'))
proc=subprocess.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',str(args.audio),'-c:v','libx264','-crf','21','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-af','apad','-t',str(N/fps),'-movflags','+faststart',str(args.output)],stdin=subprocess.PIPE)
for i in range(N):proc.stdin.write(render(i).tobytes())
proc.stdin.close();assert proc.wait()==0
print('video',N/fps,'s, region',X,Y,W,H,'max frame',idx)
