import numpy as np,colorsys
from PIL import Image
S="/mnt/user-data/uploads/common--FINAL FANTASY IX/HadesWorkshopAssets/p0data4/assets/resources/models/2/8/"
CREAM=np.array([0.96,0.92,0.82]); CREAM2=np.array([0.88,0.82,0.70]); RED=np.array([0.72,0.16,0.14])
BROWN=np.array([0.42,0.27,0.15]); BOOT=np.array([0.36,0.22,0.12])
def tri(t): t=t-np.floor(t); return 1-abs(2*t-1)
def shade(base,v,k=0.9): return np.clip(base*(0.35+k*v),0,1)
def paint(texf,posf,out,mesh):
    im=np.array(Image.open(S+texf).convert('RGB'))/255.; pos=np.load(posf); H,W,_=im.shape; o=im.copy()
    for yy in range(H):
        for xx in range(W):
            r,g,b=im[yy,xx]
            if r>0.98 and g<0.02 and b>0.98: continue
            h,s,v=colorsys.rgb_to_hsv(r,g,b); hd=h*360
            p=pos[yy,xx]; has=not np.isnan(p[0])
            x,y,z=(p if has else (0,0,0)); ax=abs(x)
            if mesh==0:
                isblue=185<=hd<=265 and s>0.12
                isstraw=15<=hd<=55 and s>0.2 and v>0.25
                isteal=150<=hd<185 and s>0.2
                isgreyl=s<0.25 and v>0.45
                isred=(hd<15 or hd>330) and s>0.3
                if has and z>-0.3 and (isred or (s>0.2 and v<0.5)):   # botas
                    o[yy,xx]=shade(BOOT,v,1.2); continue
                if isstraw and (not has or z<-2.3):                      # chapeu
                    c=shade(CREAM,v,0.75)
                    if has and -2.98<z<-2.70 and np.hypot(x,y+0.383)<0.47:  # faixa vermelha (so na copa, nao na ponta)
                        c=shade(RED,v,0.8)
                    o[yy,xx]=c; continue
                if isblue or isteal or isgreyl:                          # tecido (casaco, calca, mangas)
                    c=shade(CREAM if (isblue or isteal) else CREAM2,v,0.7 if isgreyl else 0.85)
                    if has:
                        if ax<0.85 and z>-1.0:                           # barra da calca: triangulos
                            lx=x-np.sign(x)*0.30; ang=np.arctan2(y+0.15,lx)/(2*np.pi)
                            if (-0.2-z) < 0.30*tri(ang*6) +0.04: c=shade(RED,v,0.85)
                        if ax>0.85 and -1.75<z<-0.6:                     # punhos das mangas
                            t=( (ax-0.6)*0.7 + (z+1.9)*0.7 )
                            if t>1.05: 
                                ang=np.arctan2(y,z+1.2)/(2*np.pi)
                                if (t-1.05) > 0.22*(1-tri(ang*5)): c=shade(RED,v,0.85)
                    o[yy,xx]=c; continue
            else:
                isstraw=15<=hd<=55 and s>0.2 and v>0.25
                isred=(hd<20 or hd>330) and s>0.3
                if has and (isred or isstraw) and ax>0.85 and z>-1.6:     # luvas
                    o[yy,xx]=shade(BROWN,v,1.1); continue
                if isstraw and (not has or z<-2.2):                      # aba do chapeu
                    o[yy,xx]=shade(CREAM,v,0.75); continue
    Image.fromarray((o*255).astype(np.uint8)).save(out)
paint('8_1.png','pos0.npy','glin_8_1.png',0)
paint('8_0.png','pos1.npy','glin_8_0.png',1)

def olhos(out,orig,rects):
    o=np.array(Image.open(out).convert('RGB')); a=np.array(Image.open(S+orig).convert('RGB'))
    for x0,y0,x1,y1 in rects:
        for yy in range(y0,y1):
            for xx in range(x0,x1):
                r,g,b=a[yy,xx]/255.; h,s_,v=colorsys.rgb_to_hsv(r,g,b)
                if v<0.3 or (20<=h*360<=75 and s_>0.12): o[yy,xx]=a[yy,xx]
    Image.fromarray(o).save(out)
olhos('glin_8_0.png','8_0.png',[(64,105,174,128)])
olhos('glin_8_1.png','8_1.png',[(440,160,512,240)])
