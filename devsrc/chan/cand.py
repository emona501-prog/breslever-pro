import json,glob,re,sys
W='/home/claude/breslever-pro/www/data/'
def strip(s): return re.sub(r'\s+',' ',re.sub(r'[֑-ׇ]','',re.sub(r'<[^>]+>','',s or ''))).strip()
def cand(v,pat,lo=140,hi=1100):
    d=json.load(open(glob.glob(W+'b*_V%d.*'%v)[0]))
    out=[]
    for si,s in enumerate(d):
        for ci,c in enumerate(s.get('c',[])):
            for ii,it in enumerate(c.get('i',[])):
                b=it.get('b')
                if not isinstance(b,list): continue
                for bi,x in enumerate(b):
                    if x[0]!='p' or not isinstance(x[1],str): continue
                    t=strip(x[1])
                    if re.search(pat,t) and lo<=len(t)<=hi:
                        out.append(dict(v=v,id=s['id'],si=si,ci=ci,ii=ii,bi=bi,sec=strip(s.get('short','')),ch=strip(c.get('t','')),n=strip(it.get('n','')),len=len(t),t=t,html=x[1]))
    return out
if __name__=='__main__':
    pat=sys.argv[1]
    for v in map(int,sys.argv[2].split(',')):
        C=cand(v,pat); print('== V%d'%v,len(C))
        for c in C[:60]: print('  [%s|%s|%s] %d: %s'%(c['sec'][:14],c['ch'][:30],c['n'],c['len'],c['t'][:150]))
