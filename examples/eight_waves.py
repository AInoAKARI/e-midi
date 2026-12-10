"""Eight Waves / 2045. Original audiovisual score, not a measurement of a person."""
import argparse, array, json, math, random, shutil, subprocess, sys, wave
from pathlib import Path
from core.encoder import EmotionState

BPM, RATE, BEATS, FPS = 96, 24000, 32, 24
BEAT = 60 / BPM
SCORE = [(10,62,84),(12,62,91),(10,62,86),(9,60,88),(12,67,84),(12,69,83),(9,64,85),(10,60,78)]
PALETTE = [(111,210,239),(199,172,251),(244,164,203),(255,204,135),(165,231,192),(128,168,252),(241,240,185),(227,177,242)]
WORDS = ['深層','残響','星','青磁','軌道','薄明','潮騒','渡航']

def render(out, video=False):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    duration = BEATS * BEAT
    audio = [0.0] * round(duration * RATE)
    rng = random.Random(2045)
    cues = []
    # Each beat is a authored cue. Relative offsets are the media clock; timestamp is a fixed score epoch.
    for b in range(BEATS):
        i, lap = b % 8, b // 8
        program, pitch, vel = SCORE[i]
        valence, arousal, tension = 68 + lap*12, 45 + lap*15 + i*2, 60 - lap*7
        state = EmotionState(valence, arousal, tension, i==0, 'wave2045', 1760000000000 + round(b*BEAT*1000))
        packet = state.to_bytes()
        assert len(packet)==23 and packet[:2]==b'\xe0M' and packet[-1]==0
        cues.append(dict(beat=b, offset_ms=round(b*BEAT*1000), word=WORDS[i], pitch=pitch, program=program, velocity=vel, valence=valence, arousal=arousal, tension=tension, bounce=i==0, frame_hex=packet.hex(), color=list(PALETTE[i])))
        f = 440*2**((pitch-69)/12)
        for k in range(round(BEAT*RATE)):
            t=k/RATE; j=round(b*BEAT*RATE)+k
            if j>=len(audio): break
            env=min(1,t/.015)*math.exp(-5*t)*min(1,(BEAT-t)/.04)
            bell=(math.sin(math.tau*f*t)+.32*math.sin(math.tau*f*2*t)+.11*math.sin(math.tau*f*(3+(program-9)*.04)*t))*env*(vel/127)*.34
            kick=.36*math.sin(math.tau*(47*t+4*(1-math.exp(-24*t))))*math.exp(-22*t) if i%4 in (0,2) else 0
            snare=(rng.uniform(-1,1)*.17+math.sin(math.tau*170*t)*.06)*math.exp(-19*t) if i%4 in (1,3) else 0
            ht=t%(BEAT/2); hat=rng.uniform(-1,1)*.06*math.exp(-85*ht)
            pad=.035*lap*math.sin(math.tau*(f/2)*t)*math.sin(math.pi*t/BEAT)**2
            audio[j]=bell+kick+snare+hat+pad
    gain=.88/max(1,max(map(abs,audio)))
    pcm=array.array('h',(round(v*gain*32767) for v in audio))
    if sys.byteorder!='little': pcm.byteswap()
    with wave.open(str(out/'eight-waves.wav'),'wb') as w:
        w.setparams((1,2,RATE,0,'NONE','not compressed')); w.writeframes(pcm.tobytes())
    (out/'eight-waves.emidi').write_bytes(b''.join(bytes.fromhex(c['frame_hex']) for c in cues))
    (out/'eight-waves.json').write_text(json.dumps(dict(title='八つの波 / Eight Waves',worldline='2026 → 2045',emotion_source='authored_performance_cue_not_measured',timestamp_basis='fixed score epoch; live sender must retimestamp',bpm=BPM,duration_seconds=duration,cues=cues),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    if video:
        from PIL import Image, ImageDraw, ImageFont
        ff=shutil.which('ffmpeg')
        if not ff: raise RuntimeError('ffmpeg required for video')
        W,H=960,540
        fontpath='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
        jp=Path(fontpath).exists()
        def font(n): return ImageFont.truetype(fontpath,n,index=0) if jp else ImageFont.load_default(size=n)
        title=font(36); small=font(17); word=font(26)
        base=Image.new('RGB',(W,H)); d=ImageDraw.Draw(base)
        for y in range(H):
            q=y/H; d.line((0,y,W,y),fill=(int(12+18*q),int(20+31*q),int(48+37*q)))
        for _ in range(90):
            x=rng.randrange(W); y=rng.randrange(H); c=rng.randrange(65,142); d.point((x,y),fill=(c,c,min(255,c+25)))
        proc=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(out/'eight-waves.wav'),'-c:v','libx264','-pix_fmt','yuv420p','-crf','21','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',str(out/'eight-waves.mp4')],stdin=subprocess.PIPE)
        try:
            for n in range(round(duration*FPS)):
                beat=n/FPS/BEAT; b=int(beat); i=b%8; lap=b//8; p=beat-b
                im=base.copy(); d=ImageDraw.Draw(im); cx,cy=480,274
                for j in range(1,5):
                    r=117+j*18+8*p; a=12+lap*8-j*2; d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(a+22,a+41,a+65),width=1)
                d.ellipse((cx-138,cy-138,cx+138,cy+138),outline=(70,105,136),width=2)
                for k,col in enumerate(PALETTE):
                    angle=k*math.tau/8-math.pi/2; x=cx+138*math.cos(angle); y=cy+138*math.sin(angle)
                    r=18+lap*2+(13*math.exp(-4*p) if k==i else 0)
                    dim=1 if k==i or k<i else .52
                    c=tuple(int(v*dim) for v in col)
                    d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=(225,235,248),width=1)
                    if k==i:
                        rr=r+8+12*p; d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=col,width=2)
                d.text((480,58),'八つの波' if jp else 'EIGHT WAVES',font=title,anchor='mm',fill=(235,240,255))
                d.text((480,99),'2026  /  2045',font=small,anchor='mm',fill=(155,186,218))
                d.text((480,cy),WORDS[i] if jp else f'WAVE {i+1}',font=word,anchor='mm',fill=PALETTE[i])
                d.text((480,cy+41),f'{lap+1} / 4',font=small,anchor='mm',fill=(155,186,218))
                d.text((480,486),'ひとつの音が、次の色になる。' if jp else 'One note becomes the next colour.',font=small,anchor='mm',fill=(222,231,247))
                proc.stdin.write(im.tobytes())
        finally:
            proc.stdin.close()
        if proc.wait()!=0: raise RuntimeError('video encode failed')
    return cues

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--output',default='eight-waves-output'); ap.add_argument('--video',action='store_true'); args=ap.parse_args()
    cues=render(args.output,args.video); print(f'{len(cues)} score cues, {BEATS*BEAT:.1f}s, {len(cues)*23} E-MIDI bytes')
