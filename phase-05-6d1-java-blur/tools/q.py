#!/usr/bin/env python3
"""q.py cls <substr> | info <Lcls;> | callers <target-substr> | str <substr> | m <Lcls;> <method> (dump smali) | sql <query>"""
import sys, sqlite3, re
W='/workspace/analysis-out/phase-05-6d1'
c=sqlite3.connect(W+'/index/xref.db'); a=sys.argv[1:]
J='from ref r join mth m on m.id=r.m join cls k on k.id=m.cls'
def rows(q,p=()):
    for x in c.execute(q,p): print(' | '.join(str(v) for v in x))
if a[0]=='cls': rows("select tag,name,super,ifaces from cls where name glob ? limit 200",(f'*{a[1]}*',))
elif a[0]=='info':
    rows("select tag,name,super,ifaces,path from cls where name=?",(a[1],))
    rows("select m.access,m.name||m.desc,m.line from mth m join cls k on k.id=m.cls where k.name=?",(a[1],))
elif a[0] in ('callers','str'):
    op="r.kind='str' and r.target glob ?" if a[0]=='str' else "r.target glob ? and r.kind!='str'"
    pat=a[1].replace('[','[[]')
    rows(f"select k.tag,k.name,m.name||m.desc,r.line,r.kind,r.target {J} where {op} limit {a[2] if len(a)>2 else 80}",(f'*{pat}*',))
elif a[0]=='m':
    for tag,path in c.execute("select tag,path from cls where name=?",(a[1],)):
        out=[];on=False
        for n,l in enumerate(open(f'{W}/{path}'),1):
            s=l.strip()
            if s.startswith('.method') and (s.split()[-1].startswith(a[2]+'(') or s.split()[-1]==a[2]): on=True
            if on and s and not s.startswith(('.line','.local','.end local','.restart','.param','.end param','.annotation','.end annotation','value =','}')): out.append(f'{n}:{s}')
            if s=='.end method': on=False
        t='\n'.join(out)
        for a_,b_ in (('Lcom/oplusos/systemui/common/blurability/','B/'),('Lcom/oplusos/systemui/','OS/'),('Lcom/oplus/systemui/','O/'),('Lcom/android/systemui/','A/'),('Ljava/lang/',''),('$vendor__oplus__packages__apps__systemui__oplus_common__android_common__OplusCommon','$oc'),('Lkotlin/jvm/internal/Intrinsics;->','kt.')): t=t.replace(a_,b_)
        t=re.sub(r'\n\d+:(invoke-static[^\n]*kt\.checkNotNull[^\n]*|invoke-static \{\}, Ljava/lang/invoke/VarHandle[^\n]*)','',t)
        print(f'## {tag} {path}'); print(t)
elif a[0]=='sql': rows(a[1])
