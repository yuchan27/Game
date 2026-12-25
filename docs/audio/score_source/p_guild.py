from kit import *
P = prog('Gm:4 F:4 Bb:4 F/A:4 Gm:4 C:4 F:4 D5:4 | Bb:4 F:4 Gm:4 Dm:4 Eb:4 Bb/D:4 Cm:4 Dsus4:4 | Gm:4 Dm/F:4 Eb:4 Bb:4 Cm:4 Dm:4 | Gm:4 F:4 Bb:4 F/A:4 Gm:4 C:4 Dm:4 G5:4')
Am = 'D5:3 C5:1 | A4:3 C5:1 | D5:2 F5:1 D5:1 | C5:4 | A#4:2 A4:1 G4:1 | G4:2 E4:1 G4:1 | A4:2 F4:1 A4:1 | D4:3.6 r:.4'
Bm = 'D5:1 F5:2 D5:1 | C5:3 A4:1 | A#4:2 D5:1 C5:1 | A4:4 | G4:1 A#4:2 C5:1 | D5:2 A#4:2 | C5:1 D#5:1 D5:1 C5:1 | D5:3.5 r:.5'
def make():
    pc = Piece('guild', 116, 120, tempo=[(0,1),(30,.96),(33,1.02),(62,.93),(65,.97),(86,.92),(89,1.02),(118,.9)], key='G dorian', space='chamber'); s = pc.stem('guild', -19, eqs=(('peak',280,-1.5,.8),('high',5200,3,.6))); r = rng('guild')
    sc = 'G A Bb C D E F'; V = lead(P, [('G1','G3'),('C3','D4'),('G3','G4'),('Bb3','D5')]); F_ = [tie(V[0], 4)]+[flow(v, sc, r, .7, .6) for v in V[1:]]
    ex = [(0,.4),(12,.6),(30,.4),(44,.8),(62,.5),(66,.45),(80,.7),(88,.55),(102,.85),(118,.3)]; S = strings(s, -27.5, ex, send=-6, space='chamber', dyn=12); pad(S, F_, 60)
    ce = s.track('cello', CELLO(), lv=-24, pan=.25, width=.5, sends={'chamber': -5}, dyn=11, expr=ex, eqs=[('hp',75,0,1),('high',2200,4,.7)]); ce.line('G3:3 D3:1 | F3:2 A3:2 | A#3:2 D4:2 | C4:3 A3:1 | D3:2 G3:2 | C3:2 E3:2 | F3:3 C3:1 | D3:4', 0, 58); ce.line('G3:2 A#3:1 A3:1 | F3:2 D3:2 | G3:1 A#3:1 D#4:2 | D4:2 A#3:1 F3:1 | G3:2 D#3:1 G3:1 | F3:2 A3:2', 64, 64, ov=.1); ce.line('A#3:2 G3:2 | A3:2 F3:2 | A#3:3 D4:1 | C4:4 | D4:2 A#3:2 | C4:2 G3:2 | A3:2 F3:2 | G3:3.5', 88, 60)
    fl = s.track('recorder', 'rec_tenor', lv=-23, pan=-.22, sends={'chamber': -5, 'nave': -14}, dyn=8, expr=[(0,.5),(10,.8),(30,.5),(36,.7),(50,1.),(62,.5),(88,.4),(100,.9),(118,.4)]); fl.line(Am, 0, 70, glide=False, ov=.02); fl.line(Bm, 32, 74, glide=False, ov=.02); fl.line('D5:2 C5:1.5 A#4:.5 | A4:3 C5:1 | D5:1 D#5:1 F5:1 D5:1 | C5:4 | A#4:1.5 C5:.5 A4:1 G4:1 | G4:2 E4:1 G4:1 | A4:2 D4:2 | G4:3.4', 88, 72, glide=False, ov=.02)
    lu = s.track('lute', None, lv=-21.5, pan=.12, sends={'chamber': -8})
    pat = [([0,2,3,4,3,2,3,4],.5),([0,None,3,4,5,4,3,2],.5),([0,3,2,4,3,5,4,3],.5)]
    for i, (b, d, h) in enumerate(P):
        pcs, bass, *_ = chord(h); T = [p for p in range(43, 75) if p % 12 in pcs]; T = T[next(j for j, p in enumerate(T) if p % 12 == bass):]; pt, st_ = pat[r.integers(3)]
        for k in range(8):
            q = pt[k]
            if q is None or (k and r.random() < .1): continue
            lu.midi.append((b+k*.5, 1, T[min(q, len(T)-1)], 60)); v = (74 if k == 0 else 52+6*(k % 2 == 0))*(.85 if 64 > b >= 32 else 1); lu.put(synth.st(synth.pluck(T[min(q, len(T)-1)], 2.6, v*r.uniform(.92,1.06), lu.r)), pc.sec(b+k*.5)+lu.r.normal(0, .010))
    pluckt(lu, 'G4:1.5 A4:.5 A#4:1 D5:1 | A4:2 F4:1 A4:1 | G4:1 A#4:1 C5:1 D5:1 | D5:1.5 C5:.5 A#4:2 | C5:1 D#5:1 D5:1 G4:1 | A4:1 F4:1 D4:2', 64, 84, let=3)
    ha = s.track('harp', 'folkharp', lv=-28, pan=-.4, sends={'chamber': -5}); [ha.play(f'({",".join(str("C C# D D# E F F# G G# A A# B".split()[int(v[i][2][0])%12])+str(int(v[i][2][0])//12-1) for v in V)}):4', b, 56, roll=.06) for i, (b, d, h) in enumerate(P) if i % 2 == 0 or b >= 88]
    og = s.track('organ', 'ren8', lv=-31, pan=0, width=.8, sends={'chamber': -6, 'nave': -12}, expr=[(0,.3),(34,.7),(62,.4),(66,.6),(100,.7),(119,.2)], dyn=8)
    for v in F_[:3]: og.line([x for x in v if 32 <= x[0] < 64 or x[0] >= 88], vel=70, glide=False, tr=0 if v is not F_[0] else 12)
    dr = s.track('tabor', None, lv=-31, sends={'chamber': -4}, pan=.05); drum(dr, 'muteS', '5... ..3. 4... 3...', 32, rep=8, fill='5... ..3. 4.3. 4.4.'); drum(dr, 'muteS', '5... ..3. 4... 3.2.', 88, rep=8, fill='5... .... .... ....'); drum(dr, 'mute', '4... .... .... ....', 0, rep=8)
    return pc
if __name__ == '__main__': finish(make())
