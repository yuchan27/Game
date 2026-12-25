"""harmonic proof-reading: long semitone / tritone-with-bass clashes between tracks, and forbidden F# check"""
import mido, sys, glob, os
N='C C# D Eb E F F# G Ab A Bb B'.split()
nm=lambda p:N[p%12]+str(p//12-1)
SK=('drum','bell','frame','big','iron','rope','log','mute','small','tabor','water','fx','metal','whisper','timp','spic','engine','steam','anvil','chain','drip','toms','tab')
for f in sorted(glob.glob('../midi/*.mid')):
    n=os.path.basename(f)[:-4]
    if n.startswith('sting') or (len(sys.argv)>1 and n not in sys.argv[1:]): continue
    ev={}
    for t in mido.MidiFile(f).tracks[1:]:
        st,tk=t.name.split(':'); on={}; b=0
        for m in t:
            b+=m.time/480
            if m.type=='note_on':
                if m.velocity: on[m.note]=b
                elif m.note in on: s=on.pop(m.note); ev.setdefault(st,[]).append((s,b,m.note,tk))
    for st,E in ev.items():
        E=[e for e in E if not any(e[3].startswith(k) for k in SK) and e[1]-e[0]>=.9]; E.sort(); out={}
        for i,a in enumerate(E):
            for c in E[i+1:]:
                if c[0]>=a[1]: break
                ov=min(a[1],c[1])-c[0]; d=abs(a[2]-c[2])
                if ov>=1.4 and d%12 in (1,11) and d<=13: out.setdefault((round(c[0],1)),set()).add(f'{a[3]}:{nm(a[2])}/{c[3]}:{nm(c[2])}({ov:.1f})')
        k=sum(1 for e in E if e[2]%12==6)
        print(f'## {st}: {len(out)} clash points, F# notes {k}'); 
        for b in sorted(out): print('  ',b,'; '.join(sorted(out[b])[:4]))
