from kit import *
def make():
    pc = Piece('title', 120, 112, tempo=[(0,.94),(16,1),(38,.92),(41,1.02),(66,1.03),(71,.9),(74,1.03),(92,1.0),(95,.86),(99,.98),(108,.86)], key='D aeolian')
    s = pc.stem('title'); r = rng('title')
    # --- harmony -------------------------------------------------------------------------------------------------
    C = prog('Dm:4 F/A:4 Dm/A:4 Bbmaj7:4 Gm7:4 Dm/F:4 Am:4 Em7b5:2 Asus4:2', 40)
    Dd = prog('Bb:4 F/A:4 Gm7:4 C:4 Dm:4 Gm:2 Am:2', 72); E = prog('Bbmaj7:4 Em7b5:4 Asus4:4 D5:4', 96)
    # --- strings
    ex = [(36,.30),(44,.42),(56,.5),(64,.62),(70,.5),(74,.72),(84,.86),(89,1.0),(94,.72),(98,.5),(106,.32),(111,.2)]
    S = strings(s, -28, ex)
    top = {8:M('D5'),9:M('A4'),10:M('A4'),11:M('E5'),12:M('F5'),13:M('D5'),14:M('C5'),0:M('F4'),1:M('F4')}
    allp = C+Dd+E; V = lead(allp, [('E1','D3'),('D2','D4'),('G3','E4'),('A3','F5')], sop=None)
    sc = 'D E F G A Bb C'; V = [tie(V[0], 8)]+[flow(v, sc, r, .7, .7) for v in V[1:]]
    pad(S, V, 74)
    # violins: descant over the choir at the climax
    S2 = s.track('vln_desc', 'vlns', lv=-26, pan=-.3, width=.8, sends={'cathedral': -6}, expr=[(70,.3),(78,.7),(88,1),(95,.4)])
    S2.line('r:4 F5:2 A5:2 | Bb5:3 A5:1 | G5:2 C6:2 | A5:3 G5:1 | F5:1 G5:1 E5:2', 72, 84, glide=False, ov=.15, fade=.15)
    # --- lute + harp: theme alone
    lu = s.track('lute', None, lv=-23.5, pan=-.12, sends={'cathedral': -9, 'nave': -12})
    def L(txt, b, vel=78, let=3.2):
        for b0, d, ps, v in parse(txt, b):
            for i, p in enumerate(ps): lu.midi.append((b0, d, p, v or vel)); lu.put(st2(synth.pluck(p, let, (v or vel), lu.r)), pc.sec(b0)+i*.028+lu.r.normal(0, .012))
    st2 = synth.st
    L('D5:3@84 C5:1@66 | A4:3@74 G4:1@60 | A4:4@70', 16); L('A4:3@74 G4:1@62 | E4:3@70 D4:1@56 | E4:4@64', 28)
    L('(D3,A3):6@58 F3:2@48 | (D3,A3):4@50 | (C3,G3):4@52 A2:4@50 (E3,B3):4@44', 16)
    ha = s.track('harp', 'harp', lv=-32, pan=-.35, sends={'cathedral': -5}, det=2)
    arp(ha, C, [0,2,3,4,5,4,3,2], 'D2', 'A4', 52, 1/2, let=5, skip=.12); arp(ha, Dd, [0,2,4,5,6,7,6,4], 'D2', 'D5', 66, 1/2, let=5)
    ha.play('D3:1/2@50 A3:1/2 D4:1/2 E4:1/2 A4:6 r:1 | G4:3@46 E4:5 | D2:8@50', 97)
    # --- solo cello
    ce = s.track('cello', CELLO(), lv=-22.5, pan=.1, width=.5, sends={'cathedral': -8}, expr=[(39,.35),(41,.7),(47,.55),(51,.4),(56,.75),(61,.95),(66,.6),(71,.35),(96,.4),(98,.72),(104,.5),(110,.15)], dyn=16, eqs=[('hp',90,0,1),('high',2200,4.5,.7),('peak',320,-2,1)])
    ce.line('D4:3 C4:1 | A3:3 G3:1 | A3:3.6 r:.4 | F3:1 G3:1 A3:1 C4:1 | D4:3 E4:1 | F4:2 E4:1 D4:1 | C4:1 D4:1 A3:2 | G3:2 A3:1.8', 40, 62, ov=.1)
    ce.line('D4:3 C4:1 | A3:2 G3:2 | A3:5.5', 96, 60, ov=.12)
    # --- choir
    chs = {'cathedral': -4}
    c1 = s.track('choir_low', lv=-26, sends=chs, expr=[(60,.2),(72,.62),(88,1),(95,.5),(110,.2)], dyn=14, bright=(1800,14000)); c2 = s.track('choir_hi', lv=-22, sends=chs, expr=[(70,.4),(80,.75),(89,1),(95,.5)], dyn=14, bright=(1800,14000))
    W = lead(Dd, [('F2','D3'),('C3','F4'),('E3','A4'),('G4','F5')], sop={0:'D5',1:'A4',2:'A4',3:'E5',4:'F5',5:'D5',6:'C5'})
    for v in W[:3]: c1.choir(flow(v, sc, r, .5, .5), vowel='u', vowel2='a', vel=78, n=4, att=.5, rel=.9)
    c2.choir('D5:3 C5:1 | A4:3 G4:1 | A4:3 C5:1 | D5:1.5 E5:2.5 | F5:3 E5:1 | D5:2 C5:1 A4:1', 72, 'o', 84, vowel2='a', n=6, att=.3, rel=.7)
    for v in lead(E, [('E2','D3'),('D3','A3'),('G3','D4')])[:3]: c1.choir(v, vowel='u', vel=58, n=4, att=.9, rel=1.6)
    c1.choir('(D3,A3):8@50 | C3:4@44 (A2,E3):4@50', 56, 'm', n=4, att=1.2, rel=1.4)
    # --- horn doubles the theme an octave below, answered
    ho = s.track('horn', 'horn', lv=-25, pan=-.25, sends={'cathedral': -3}, expr=[(71,.3),(80,.65),(89,.95),(95,.3)], dyn=16)
    ho.line('D4:3 C4:1 | A3:3 G3:1 | A3:3 C4:1 | D4:2 E4:2 | F4:3 E4:1 | D4:2 C4:1 A3:1', 72, 78, glide=False, ov=.06)
    tb = s.track('tbn', 'tbn', lv=-29, pan=.3, sends={'cathedral': -4}, expr=[(82,.2),(89,.9),(94,.3)], dyn=16); tb.line('r:8 G2:4 C3:4 D3:4 G2:2 A2:2', 72, 80, glide=False)
    # --- bells, drums, metal
    be = bell(s, lv=-33, shift=-12, send=-2)
    for b, p, v in ((2,'D4',60),(18.5,'D4',40),(39.6,'A3',46),(71.8,'D4',80),(87.8,'D4',88),(95.8,'Bb3',62),(107,'D4',54)): be.n(b, 6, M(p), v)
    ti = s.track('timp', 'timp', lv=-27, pan=.15, sends={'cathedral': -4}); ti.play('A2:1/2@44 A2:1/2@56 D3:3@84 r:4 A2:3@70 r:4.5 A2:1/2@66 C3:3@80 r:1/2 A2:1/2@80 D3:3@96 r:1 G2:2@80 A2:2@84 A#2:4@50', 71)
    dr = s.track('drum', None, lv=-28, sends={'cathedral': -5}, width=.8)
    for b, g in ((72,-3),(80,-6),(88,0),(92,-7),(94,-5)): dr.hit(BD2('mf1' if g < -4 else 'f'), b, g)
    dr.hit(CYM('cresc_7.5s'), 88-pc.beat(pc.sec(88))+pc.beat(pc.sec(88)-7.2), -10); dr.hit(GONG('mp'), 72, -9); dr.hit(GONG('mf'), 88, -7)
    # --- glass, drone, water
    gl = s.track('glass', 'glasses', lv=-36, pan=.3, width=1.2, sends={'glass': -3}); gl.play('A5:9@50 r:1 E5:8@46 r:14 A5:7@40 r:1 | r:60 E6:7@44 D6:8@44', 3)
    vb = s.track('vibes', 'vibes_bow', lv=-36, pan=-.4, sends={'cathedral': -3}); vb.play('D4:8@50 r:2 A3:8@50 r:84 D4:9@46', 6)
    d = synth.drone(pc.L, 36.71*2, r, 12, 1.5); b = pc.beat(np.arange(0, pc.L, 512)/SR); e = np.interp(np.arange(pc.L), np.arange(0, pc.L, 512), curve([(0,.9),(20,.7),(38,.45),(72,.3),(92,.3),(100,.6),(110,.9)], b, 112))
    s.bed(d*e, -19, {'cathedral': -10})
    wd = s.track('water', None, lv=-30, sends={'well': -4, 'cathedral': -6}, hum=.03)
    for b, p, g, pn in ((0.5,'D6',0,-.3),(5,'C6',-5,.4),(9.3,'A5',-3,-.1),(11.6,'G5',-8,.5),(13.2,'A5',-5,.1),(26.7,'D6',-13,.5),(38.6,'E6',-12,-.5),(101.5,'D6',-9,.4),(104.2,'C6',-11,-.4),(106.9,'A5',-10,.2),(109.2,'G5',-13,.45),(110.6,'A5',-12,-.2)):
        wd.midi.append((b, .5, M(p), 60)); wd.put(synth.st(synth.tdrop(440*2**((M(p)-69)/12), g=db(g)), pn), pc.sec(b))
    for i in range(26):
        b = r.choice([r.uniform(0,18), r.uniform(98,112)]); wd.put(synth.st(synth.drop(r, g=db(r.uniform(-24,-13))), r.uniform(-.8,.8)), pc.sec(b))
    return pc
if __name__ == '__main__': finish(make())
