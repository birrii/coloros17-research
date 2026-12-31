import os, re, sqlite3
W='/workspace/analysis-out/phase-05-6d1'
db=W+'/index/xref.db'
if os.path.exists(db): os.remove(db)
c=sqlite3.connect(db)
c.executescript('''pragma journal_mode=off; pragma synchronous=off;
create table cls(id integer primary key, tag text, name text, super text, ifaces text, access text, path text);
create table mth(id integer primary key, cls int, name text, desc text, access text, line int);
create table ref(m int, kind text, target text, line int);''')
cid=mid=0
for tag in sorted(os.listdir(W+'/smali')):
    refs=[]; cl=[]; ms=[]
    for root,_,files in os.walk(f'{W}/smali/{tag}'):
        for fn in files:
            if not fn.endswith('.smali'): continue
            p=os.path.join(root,fn); cid+=1
            name=sup=acc=''; ifs=[]; cur=None
            for n,raw in enumerate(open(p,errors='replace'),1):
                s=raw.strip()
                if not s: continue
                h=s[0]
                if h=='.':
                    if s.startswith('.method'):
                        mid+=1; cur=mid; sig=s.split()[-1]; i=sig.index('(')
                        ms.append((mid,cid,sig[:i],sig[i:],' '.join(s.split()[1:-1]),n))
                    elif s.startswith('.end method'): cur=None
                    elif s.startswith('.class'): name=s.split()[-1]; acc=' '.join(s.split()[1:-1])
                    elif s.startswith('.super'): sup=s.split()[-1]
                    elif s.startswith('.implements'): ifs.append(s.split()[-1])
                    continue
                if cur is None: continue
                if h=='i':
                    if s.startswith('invoke'): refs.append((cur,'invoke',s.rsplit(', ',1)[-1],n))
                    elif s.startswith(('iget','iput')): refs.append((cur,s[:4],s.rsplit(', ',1)[-1],n))
                elif h=='s':
                    if s.startswith(('sget','sput')): refs.append((cur,s[:4],s.rsplit(', ',1)[-1],n))
                elif h=='c':
                    if s.startswith('const-string'): refs.append((cur,'str',s.split(', ',1)[1][1:-1],n))
                    elif s.startswith('const-class'): refs.append((cur,'class',s.rsplit(', ',1)[-1],n))
                    elif s.startswith('const'):
                        v=s.split(', ',1)[1].split()[0].rstrip('LlsSt')
                        try: iv=int(v,16)
                        except ValueError: continue
                        if abs(iv)>=0x100: refs.append((cur,'num',v,n))
                elif h=='n' and s.startswith('new-instance'): refs.append((cur,'new',s.rsplit(', ',1)[-1],n))
            cl.append((cid,tag,name,sup,' '.join(ifs),acc,os.path.relpath(p,W)))
    c.executemany('insert into cls values(?,?,?,?,?,?,?)',cl)
    c.executemany('insert into mth values(?,?,?,?,?,?)',ms)
    c.executemany('insert into ref values(?,?,?,?)',refs)
    print(tag,len(cl),len(refs),flush=True)
c.executescript('create index r_t on ref(target); create index r_m on ref(m); create index c_n on cls(name); create index c_s on cls(super); create index m_c on mth(cls);')
c.commit()
