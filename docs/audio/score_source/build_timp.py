import glob, re
V='../samples/vcsl/Membranophones/Struck Membranophones/Timpani 2/Hit/'
F={'1C':40.0,'1D':41.8,'2A':43.3,'2B':45.3,'3A':46.2,'3B':48.1,'3C':50.0,'4A':53.3,'5A':55.2,'5B':57.2}
ks=sorted(F.items(),key=lambda x:x[1]); L=['<global>','ampeg_release=1.5 amp_veltrack=75 loop_mode=no_loop']
vs=sorted({int(re.search(r'_v(\d)_',f)[1]) for f in glob.glob(V+'*')}); print(vs)
for j,(d,m) in enumerate(ks):
    k=round(m); lo=0 if j==0 else round(ks[j-1][1])+1 if round(ks[j-1][1])+1<=k else k; hi=k if j<len(ks)-1 else 127
    lo=0 if j==0 else round(ks[j-1][1])+1; hi=k if j<len(ks)-1 else 127
    for i,v in enumerate(vs):
        fs=sorted(glob.glob(V+f'Timpani{d}_hit_v{v}_rr*'));
        for r,f in enumerate(fs): L.append(f"<region> sample={f} lokey={lo} hikey={hi} pitch_keycenter={k} tune={-round((m-k)*100)} lovel={1+127*i//len(vs)} hivel={127*(i+1)//len(vs)}"+(f' seq_length={len(fs)} seq_position={r+1}' if len(fs)>1 else ''))
open('../sfz/timp.sfz','w').write('\n'.join(L)); print(len(L))
