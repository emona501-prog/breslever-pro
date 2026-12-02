from PIL import Image, ImageFilter
import numpy as np
from collections import deque
im=Image.open('/mnt/user-data/uploads/c0b666f2-image.jpg').convert('RGB')
A=np.asarray(im).astype(int)
names=['sun','moon','sunc','moonc','cloud','fog','drizzle','rain','heavy','snow','storm','wind']
rows=[(40,600),(650,1300),(1330,2040)]
cols=[(0,530),(530,1025),(1025,1525),(1525,2048)]
k=0
for (y0,y1) in rows:
    for (x0,x1) in cols:
        C=A[y0:y1,x0:x1]; h,w,_=C.shape
        bgish=(C.min(axis=2)>236)&((C.max(axis=2)-C.min(axis=2))<14)
        bg=np.zeros((h,w),bool); q=deque()
        for x in range(w):
            for y in (0,h-1):
                if bgish[y,x]: bg[y,x]=1; q.append((y,x))
        for y in range(h):
            for x in (0,w-1):
                if bgish[y,x] and not bg[y,x]: bg[y,x]=1; q.append((y,x))
        while q:
            y,x=q.popleft()
            for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                yy,xx=y+dy,x+dx
                if 0<=yy<h and 0<=xx<w and not bg[yy,xx] and bgish[yy,xx]:
                    bg[yy,xx]=1; q.append((yy,xx))
        I=Image.fromarray(np.dstack([C.astype(np.uint8),np.where(bg,0,255).astype(np.uint8)]),'RGBA')
        al=I.split()[3].filter(ImageFilter.GaussianBlur(1.1)); I.putalpha(al)
        bb=al.point(lambda v:255 if v>40 else 0).getbbox(); I=I.crop(bb)
        s=max(I.size)+16
        S=Image.new('RGBA',(s,s),(0,0,0,0)); S.paste(I,((s-I.size[0])//2,(s-I.size[1])//2),I)
        S=S.resize((160,160),Image.LANCZOS); S.save(names[k]+'.webp',quality=88); S.save(names[k]+'.png')
        print(names[k],bb,(w,h)); k+=1
sheet=Image.new('RGBA',(160*12,320),(22,36,74,255))
sheet.paste((247,242,231,255),(0,160,160*12,320))
for i,n in enumerate(names):
    I=Image.open(n+'.png'); sheet.paste(I,(i*160,0),I); sheet.paste(I,(i*160,160),I)
sheet.convert('RGB').save('check.png')
