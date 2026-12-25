from kit import *
P = prog('Dm:6 C:6 Am:6 Dm:6 | F:6 C/E:6 Dm:3 G/D:3 Am:6 | Am:6 F:6 G:6 Dm:6 | F:3 C:3 Dm:6 G:3 Am:3 Dm:6 | Dm:6 C/D:6 Dm:6 Am:6 D5:6')
MEL = 'A4:2 G4:1 | F4:1 E4:1 D4:1 | E4:2 G4:1 | E4:3 | C4:1 D4:1 E4:1 | A4:2 G4:1 | D4:3 | r:3 | C5:2 A4:1 | F4:1 G4:1 A4:1 | G4:2 E4:1 | C4:3 | D4:1 F4:1 A4:1 | B4:2 D5:1 | C5:1 B4:1 A4:1 | E4:3 | r:3 | E4:1 A4:2 | C5:2 A4:1 | F4:3 | B4:2 A4:1 | G4:1 D4:2 | F4:1 E4:1 D4:1 | A3:3 | A4:1 C5:2 | G4:1 E4:2 | F4:2 E4:1 | D4:3 | B3:1 D4:1 G4:1 | E4:2 C4:1 | D4:3 | r:3 | D5:2 C5:1 | A4:3 | r:3 | G4:1 E4:2 | F4:2 E4:1 | D4:3 | C4:1 E4:2 | r:3 | D4:4.5 r:1.5'
sc = 'D E F G A B C'
def make():
    pc = Piece('village', 126, 126, tempo=[(0,1),(22,.95),(25,1.02),(46,.96),(49,1.0),(70,.94),(73,1.03),(94,.94),(97,.99),(124,.93)], key='D dorian', space='nave'); r = rng('vil')
    s = pc.stem('village_0', -22.7, eqs=(('peak',260,-1.5,.8),('high',5500,2,.6)))
    lu = s.track('lute', None, lv=-20, pan=-.08, sends={'chamber': -7, 'nave': -13}); pluckt(lu, MEL, 0, 72, let=3.4)
    rr = rng('dry')
    for b, d, h in P:            # bass courses; some simply missing
        pcs, bass, root, q = chord(h); lo = 36+(bass-36) % 12; lo += 12 if lo < 38 else 0
        for k in range(int(d/3)):
            if rr.random() < .2: continue
            pluckt(lu, f'({"CCDDEFFGGAAB"[lo%12]}{"#" if lo%12 in (1,3,6,8,10) else ""}{lo//12-1}):1', b+3*k, 54, let=3.6)
            if rr.random() < .55:
                f = [p for p in range(lo+5, lo+20) if p % 12 in pcs]; pluckt(lu, ' '.join(f'{"C C# D D# E F F# G G# A A# B".split()[p%12]}{p//12-1}:1' for p in rr.choice(f, 2, replace=False)), b+3*k+1, 40, let=2.6)
    ps = s.track('psaltery', Inst('psalt_bow', -12), lv=-33, pan=.35, sends={'cathedral': -4}, expr=[(0,.1),(30,.5),(45,.2),(75,.6),(100,.2),(118,.4),(125,.1)]); ps.play('r:27 A4:9 r:9 E4:6 r:21 D4:10 r:16 A4:9 r:9 D4:8', 0, 50)
    s.bed(synth.drone(pc.L, 73.42, r, 9, 1.7, .2)*bend(pc, [(0,.8),(24,.5),(50,.75),(80,.5),(110,.9)]), -21, {'nave': -8}); s.bed(synth.drone(pc.L, 110, r, 7, 1.9, .2), -29, {'nave': -8})
    w = s.track('drip', None, lv=-41, sends={'well': -2}); drips(w, r, 7, 0, 126, -14, -8)
    # ---- a trickle: cello + soft bass
    s = pc.stem('village_1', -23.7); ce = s.track('cello', CELLO(), lv=-20, pan=.15, width=.5, sends={'nave': -7}, dyn=14, expr=[(0,.2),(8,.55),(16,.75),(23,.45),(30,.75),(38,.5),(46,.6),(52,.85),(62,1.),(70,.5),(78,.7),(86,.6),(95,.3),(102,.6),(112,.55),(121,.2)], eqs=[('hp',80,0,1),('high',2200,4,.7)])
    ce.line('r:3 D3:3 | E3:3 G3:3 | A3:3 C4:2 B3:1 | A3:6 | A3:2 C4:1 F3:3 | G3:3 E3:3 | F3:3 D3:2 G3:1 | A3:3 E3:3 | C4:4 B3:1 A3:1 | A3:3 C4:3 | D4:4 B3:2 | A3:3 F3:3 | F3:3 E3:3 | D3:2 E3:1 F3:3 | G3:3 E3:3 | D3:6 | r:3 A3:3 | G3:4 E3:2 | F3:3 A3:3 | E3:6 | D3:5', 0, 62, ov=.12)
    V = lead(P, [('F1','E3'),('A2','C4'),('E3','A4')]); S = strings(s, -29, [(0,.2),(20,.4),(48,.6),(64,.8),(90,.4),(125,.2)], send=-6, parts='cbs vlas'); S['cbs'].line(tie(V[0], 6), vel=58, glide=False, ov=.2, fade=.2); S['vlas'].line([x for x in flow(V[2], sc, r) if x[0] >= 24], vel=56, glide=False, ov=.25, fade=.25)
    w = s.track('water', None, lv=-33, sends={'well': -3, 'nave': -8}); drips(w, r, 46, 0, 126, -22, -9); drops(w, [(23,'A5',-4,.3),(71,'D6',-5,-.3),(95,'A5',-5,.2)])
    # ---- the water has returned: choir, harp, recorder
    s = pc.stem('village_2', -21.7); ch = s.track('choir', lv=-23, sends={'cathedral': -5}, dyn=12, bright=(2500,16000), expr=[(0,.35),(16,.6),(26,.75),(46,.5),(60,.95),(72,.6),(80,.9),(94,.5),(104,.65),(124,.3)])
    satb(ch, P, vowel='o', vowel2='a', vel=68, n=4, sc=sc, r=r, rg=(('F2','E3'),('C3','E4'),('E3','A4'),('G4','E5')), att=.7, rel=1.3)
    ha = s.track('harp', 'harp', lv=-22, pan=-.3, sends={'nave': -7}, det=2); arp(ha, P[:4], [0,2,4,5,6,4], 'D2', 'A4', 58, .5, let=4, skip=.2); arp(ha, P[4:9], [0,2,3,5,6,7], 'D2', 'E5', 64, .5, let=4, skip=.08); arp(ha, P[9:13], [0,3,5,6,8,6], 'D2', 'E5', 66, .5, let=4, skip=.05); arp(ha, P[13:19], [0,2,4,6,7,8], 'D2', 'E5', 66, .5, let=4, skip=.1); arp(ha, P[19:], [0,4,None,6,None,5], 'D2', 'D5', 54, .5, let=5, skip=.2)
    fl = s.track('recorder', 'rec_tenor', lv=-25, pan=.28, sends={'nave': -5}, expr=[(0,.3),(26,.6),(36,.8),(48,.3),(73,.6),(84,.8),(95,.3)], dyn=9)
    fl.line('C5:2 A4:1 | F4:1 G4:1 A4:1 | G4:2 E4:1 | C4:3 | D4:1 F4:1 A4:1 | B4:2 D5:1 | C5:1 B4:1 A4:1 | E4:2.6', 24, 70, glide=False, ov=.03, tr=0); fl.line('A4:1 C5:2 | G4:1 E4:2 | F4:2 E4:1 | D4:3 | B4:1 D5:1 G5:1 | E5:2 C5:1 | D5:3', 72, 74, glide=False, ov=.03)
    gl = s.track('chimes', 'chimes', lv=-32, pan=.4, sends={'glass': -4}); gl.play('r:12 E5:3 r:9 D5:3 r:18 G5:3 A5:3 r:6 E5:6 r:9 D5:6 r:6 A4:6 r:3 F5:3 r:9 D5:6 r:3 E5:6 r:3 A5:6', 0, 58)
    w = s.track('water', None, lv=-34, sends={'well': -4}); drips(w, r, 130, 0, 126, -24, -10); return pc
if __name__ == '__main__': finish(make(), sys.argv[1:] or None)
