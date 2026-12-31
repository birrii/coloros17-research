import zipfile, re, os, subprocess, hashlib, csv, concurrent.futures as cf
D='/workspace/project/magiskboot/dump'; W='/workspace/analysis-out/phase-05-6d1'
BAK='/workspace/project/magiskboot/tools/baksmali-3.0.10-fat-release.jar'
ART={'systemui':'com.android.systemui__system_ext__SystemUI.apk',
 'plugin':'com.oplus.systemui.plugins__system_ext__SystemUIPlugin.apk',
 'launcher':'com.android.launcher__system_ext__OplusLauncher.apk',
 'blursvc':'system_ext__BlurService.apk',
 'framework':'framework/framework.jar','oplusfw':'framework/oplus-framework.jar',
 'services':'framework/services.jar','oplussvc':'framework/oplus-services.jar',
 'uxdesign':'com.oplus.uxdesign__system_ext__UXDesign.apk'}
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda:f.read(1<<20),b''): h.update(c)
    return h.hexdigest()
jobs=[]; rows=[]
for k,rel in ART.items():
    z=zipfile.ZipFile(f'{D}/{rel}'); asha=sha(f'{D}/{rel}')
    for i in sorted(z.infolist(),key=lambda i:i.filename):
        if re.fullmatch(r'classes\d*\.dex',i.filename):
            n=i.filename[7:-4] or '1'; tag=f'{k}@{n}'; b=z.read(i)
            open(f'{W}/dex/{tag}.dex','wb').write(b)
            rows.append(dict(tag=tag,artifact=rel,artifact_sha256=asha,dex=i.filename,dex_sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),
                             class_defs=int.from_bytes(b[96:100],'little'),method_ids=int.from_bytes(b[88:92],'little')))
            jobs.append(tag)
def run(tag):
    with open(f'{W}/logs/{tag}.log','w') as log:
        r=subprocess.run(['java','-Xmx2500m','-jar',BAK,'d','-j','1',f'{W}/dex/{tag}.dex','-o',f'{W}/smali/{tag}'],stdout=log,stderr=log)
    n=sum(len([f for f in fs if f.endswith('.smali')]) for _,_,fs in os.walk(f'{W}/smali/{tag}'))
    return tag,r.returncode,n,os.path.getsize(f'{W}/logs/{tag}.log')
with cf.ThreadPoolExecutor(4) as ex: res={t:(rc,n,l) for t,rc,n,l in ex.map(run,jobs)}
for r in rows: r['exit_code'],r['smali_files'],r['log_bytes']=res[r['tag']]
with open(f'{W}/index/dex-coverage.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n'); w.writeheader(); w.writerows(rows)
bad=[r['tag'] for r in rows if r['exit_code'] or r['class_defs']!=r['smali_files']]
print('dex',len(rows),'mismatch',bad)
