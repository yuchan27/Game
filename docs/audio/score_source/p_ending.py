from kit import *
P1 = prog('Dm:4 F/A:4 Dm:4 Bbmaj7:4 Gm7:4 Am:4', 0); P2 = prog('Bb:4 F/A:4 Gm7:4 Dm/F:4 Ebmaj7:4 Bb/D:4 Em7b5:4 Asus4:4', 24)
P3 = prog('Bb:4 F/A:4 Gm:4 C:4 F:4 Bbmaj7:4 Em7b5:4 Asus4:2 A:2 A7:4', 56); P4 = prog('D:4 D/F#:4 Gadd9:4 A:4 | G:4 D/F#:4 Bm:4 A:4 | Em:4 G:4 D/A:4 A7sus4:2 A:2', 92)
P5 = prog("G:4 Gm6:4 D:8", 140)
ALL = P1+P2+P3+P4+P5
def make():
    pc = Piece('ending', 150, 163, tempo=[(0,.98),(22,.88),(25,1.03),(54,.92),(57,1.06),(80,1.08),(88,.92),(91.8,.66),(93,1.02),(120,1.04),(136,.94),(141,.88),(150,.76),(156,.74),(163,.74)], loop=False, key='D minor to D major')
    s = pc.stem('ending', -18); r = rng('end'); sm, sM = 'D E F G A Bb C', 'D E F# G A B C#'
    assert abs(P5[-1][0]+P5[-1][1]-156) < 1e-6; lu = s.track('lute', None, lv=-22.5, pan=-.1, sends={'cathedral': -9, 'chamber': -11})
    pluckt(lu, 'D5:3@80 C5:1@62 | A4:3@70 G4:1@56 | A4:4@68 | F4:1@58 A4:1@62 C5:2@70 | A#4:3@66 A4:1@56 | C5:3@62', 0, 66, let=3.6); pluckt(lu, '(D3,A3):4@50 (A2,F3):4 (D3,A3):4 (A#2,F3):4 (G2,D3,A#3):4 (A2,E3):4', 0, 50, let=4, stagger=.05)
    ce = s.track('cello', CELLO(), lv=-21.5, pan=.1, width=.5, sends={'cathedral': -8}, dyn=15, expr=[(22,.3),(30,.7),(38,.6),(46,.85),(55,.4),(60,.5),(74,.8),(90,.7),(94,.8),(130,.9),(146,.4),(154,.1)], eqs=[('hp',80,0,1),('high',2200,4.5,.7)])
    ce.line('D4:3 C4:1 | A3:3 G3:1 | A#3:2 D4:2 | A3:3 F3:1 | G3:2 A#3:2 | D4:3 A#3:1 | G3:2 A#3:1 G3:1 | A3:3.6', 24, 62, ov=.12); ce.line('F3:3 G3:1 | A3:3 C4:1 | D4:3 A#3:1 | G3:2 C4:2 | A3:4 | D4:4 | A#3:2 G3:2 | A3:4 | A3:3.6', 56, 60, ov=.12)
    ce.line('F#3:4 | A3:4 | B3:3 A3:1 | C#4:3 A3:1 | B3:3 A3:1 | F#3:3 E3:1 | D3:2 F#3:2 | E3:4 | G3:3 B3:1 | D4:4 | A3:4 | E3:2 C#4:1.8', 92, 62, ov=.12)
    # strings: whole piece, from bar 7
    ex = [(23,.2),(32,.4),(46,.55),(55,.4),(60,.6),(78,.85),(90,.95),(91.9,.5),(94,.8),(112,.85),(126,.95),(134,1.),(140,.7),(148,.35),(153,.04)]
    S = strings(s, -27, ex); mid = P2+P3+P4+P5
    V = lead(mid, [('E1','E3'),('D2','D4'),('G3','F#4'),('A3','G5')]); pad(S, [tie(V[0], 8)]+[flow(v, sm if 0 else sm, r, .7, 0) for v in V[1:]], 74, ov=.25, fade=.25)
    vd = s.track('vln_desc', 'vlns', lv=-24.5, pan=-.3, sends={'cathedral': -6}, dyn=15, expr=[(70,.4),(84,.8),(91.5,.6),(94,.6),(108,.8),(126,1.),(138,.7),(146,.3)])
    vd.line('F5:4 | D5:2 F5:2 | E5:2 G5:2 | D5:2 E5:2 | C#5:3 E5:1', 72, 82, glide=False, ov=.15, fade=.15); vd.line('A5:4 | F#5:2 A5:2 | B5:3 A5:1 | A5:2 G5:1 E5:1 | D5:2 G5:2 | A5:3 G5:1 | F#5:4 | E5:2 C#5:2 | G5:3 B5:1 | B5:2 D6:2 | D6:3 A5:1 | D6:2 C#6:2 | B5:2 D6:2 | A#5:4 | A5:7', 92, 84, glide=False, ov=.15, fade=.15)
    # choir: the full theme, clouded first, then the answer
    cl = s.track('choir_low', lv=-25, sends={'cathedral': -4}, dyn=13, bright=(1900,15000), expr=ex); ch = s.track('choir_hi', lv=-21, sends={'cathedral': -4}, dyn=13, bright=(2200,16000), expr=[(55,.4),(72,.7),(88,.9),(91.8,.6),(94,.8),(112,.85),(128,1.),(138,.75),(146,.4),(153,.1)])
    ch.choir('D5:3 C5:1 | A4:3 G4:1 | A4:4 | r:1 G4:1 A4:1 C5:1 | F5:3 E5:1 | D5:2 A4:2 | A#4:1 D5:1 E5:2 | D5:2 C#5:2 | E5:3.4', 56, 'o', 82, vowel2='a', n=6, att=.28, rel=.7)
    ch.choir('D5:3 C#5:1 | A4:3 G4:1 | A4:4 | C#5:3 E5:1 | D5:2 B4:2 | A4:3 F#4:1 | F#4:2 B4:2 | A4:3 r:1 | G4:1 A4:1 B4:2 | D5:3 E5:1 | F#5:4 | E5:2 E5:2 | D5:4 | D5:4 | D5:7', 92, 'a', 88, n=7, att=.24, rel=.9)
    cp = lead(P3+P4+P5, [('E2','F#3'),('B2','F#4'),('E3','B4')])
    for v in cp: cl.choir(tie(v, 4), vowel='o', vowel2='a', vel=78, n=4, att=.45, rel=.9)
    ho = s.track('horn', 'horn', lv=-24, pan=-.25, sends={'cathedral': -3}, dyn=15, expr=[(68,.3),(84,.8),(91.5,.5),(94,.85),(126,1.),(136,.8),(146,.3)]); ho.line('F4:3 E4:1 | D4:2 A3:2 | A#3:2 E4:2 | D4:2 C#4:2 | E4:3.5', 72, 78, glide=False, ov=.05); ho.line('D4:3 C#4:1 | A3:3 G3:1 | A3:4 | C#4:3 E4:1 | D4:2 B3:2 | A3:3 F#3:1 | F#3:2 B3:2 | A3:4 | G3:1 A3:1 B3:2 | D4:3 E4:1 | F#4:4 | E4:4 | D4:4 | A#3:4 | A3:7', 92, 88, glide=False, ov=.05)
    tb = s.track('tbn', 'tbn', lv=-28, pan=.3, sends={'cathedral': -4}, dyn=14, expr=[(76,.3),(90,.7),(92,.8),(130,1.),(148,.3)]); [tb.line(tie([x for x in v if x[0] >= 92 and x[0] < 150], 4), vel=80, glide=False, ov=.03) for v in cp[:2]]
    # water: harp and drops become a stream
    ha = s.track('harp', 'harp', lv=-25.5, pan=-.35, sends={'cathedral': -6}, det=2); arp(ha, P2, [0,2,3,4,5,4,3,2], 'D2', 'A4', 52, .5, let=5, skip=.15); arp(ha, P3, [0,2,4,5,6,7,6,4], 'D2', 'D5', 62, .5, let=5); arp(ha, P4, [0,2,3,4,5,6,7,8,9,8,7,6,5,4,3,2], 'D2', 'F#6', 72, .25, let=5); arp(ha, P5[:2], [0,2,4,5,6,7,8,9], 'D2', 'D6', 62, .5, let=5)
    w = s.track('water', None, lv=-30, sends={'well': -5, 'cathedral': -7}); drops(w, [(12,'D6',-3,-.2),(15.2,'A5',-5,.3),(22.5,'A5',-5,-.4)])
    for a, b, n in ((24,56,18),(56,91,45),(92,140,260),(140,154,30)): drips(w, r, n, a, b, -24, -9)
    st = np.stack([synth.pnoise(pc.L, r, 400, 5000, -2) for _ in range(2)])*bend(pc, [(0,0),(60,0),(90,.12),(96,.7),(130,1.),(146,.5),(155,0)])*(.6+.4*synth.pslow(pc.L, r, 1.2, .2)); s.bed(st*.05, -21, {'cathedral': -8})
    ti = s.track('timp', 'timp', lv=-27, pan=.12, sends={'cathedral': -4}); ti.play('A2:2@50 A2:1@56 A2:1@62 A2:1@66 A2:1@72 A2:.5@76 A2:.5@80 A2:1@86 D3:4@98 r:12 G2:4@80 r:8 A2:2@70 A2:2@78 r:8 A2:4@84 A2:2@80 A2:2@88 G2:4@84 r:4 D3:8@66', 84); be = bell(s, lv=-29, shift=-12, send=-1); [be.n(b, 8, p, v) for b, p, v in ((56,'D4',56),(92,'D4',84),(100,'G3',60),(108,'G3',62),(124,'D4',70),(132,'A3',70),(148,'D4',60))]
    b2 = s.track('bells', 'tubular2', lv=-33, pan=.4, sends={'cathedral': -1}); b2.play('D5:3@70 C#5:1@60 A4:3@62 F#5:1@60 B4:4 E5:4 r:16 G4:1 A4:1 B4:2 D5:4 F#5:4@74 E5:4 r:8 D5:8@50', 92)
    d = s.track('drum', None, lv=-28, sends={'cathedral': -5}); d.hit(CYM('cresc_7.5s'), 84.6, -8); [d.hit(BD2(q), b, g) for q, b, g in (('f',92,0),('mf1',108,-5),('mf1',124,-4),('f',132,-3))]; d.hit(GONG('mp'), 92, -8)
    og = s.track('organ', 'organ_quiet', lv=-28, sends={'cathedral': -4}, dyn=10, expr=[(56,.3),(90,.8),(94,1.),(136,1.),(150,.3)]); [og.line(tie([x for x in v if x[0] >= 72], 8), vel=66, glide=False, ov=.03, fade=.03, skip=.02) for v in cp]
    # last word: the lute asks once more, and for the first time is answered (F#)
    pluckt(lu, 'D5:1.5@70 C#5:.5@58 A4:1@62 G4:1@54 A4:2@58 F#4:4@62', 146, 60, let=5); pluckt(lu, '(D3,A3):6@44 (D3,A3,D4):4@40', 148, 44, let=6, stagger=.06); drops(w, [(153.2,'D6',-2,0)])
    return pc
if __name__ == '__main__': finish(make())
