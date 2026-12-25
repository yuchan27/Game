from kit import *
P = prog('D5:12 Ebmaj7/D:8 Dm:4 Gm/D:8 | Dm:8 Bb:8 Ab:8 Gm:4 Asus4:4 | Bbmaj7:8 Ebmaj7:8 Gm:8 Cm:4 Am:4 | Dm:12 Ebmaj7/D:8 D5:8')
sc = 'D Eb F G A Bb C'
def make():
    pc = Piece('facility', 126, 124, tempo=[(0,1),(30,.97),(34,1.0),(62,.975),(66,1.01),(95,.96),(99,1),(122,.98)], key='D phrygian', space='cavern'); r = rng('fac2')
    s = pc.stem('facility_explore', -20.5)
    e = bend(pc, [(0,1),(20,.7),(34,.85),(60,.5),(80,.55),(96,.9),(112,1.)]); s.bed(synth.drone(pc.L, 36.71, r, 20, .95, .18)*e, -14, {'cavern': -8}); s.bed(synth.drone(pc.L, 55, r, 8, 1.3, .3, .1)*bend(pc, [(0,.1),(24,.6),(50,.3),(74,.8),(100,.2)]), -24, {'cavern': -5}); s.bed(synth.drone(pc.L, 207.65, r, 9, .8, 2.2, .14, inh=.012)*bend(pc, [(0,0),(14,.5),(30,.1),(44,.8),(58,.1),(80,.2),(104,.9),(118,.1)]), -41, {'cavern': -1})   # tritone shimmer of wet iron
    og = s.track('organ', 'organ_quiet', lv=-24.5, sends={'cathedral': -2}, dyn=13, expr=[(0,.1),(14,.45),(28,.3),(36,.5),(52,.75),(63,.4),(72,.8),(86,1.),(95,.5),(108,.4),(123,.1)], width=.9); V = lead(P, [('D2','D3'),('A2','D4'),('D3','A4'),('Bb3','G5')], sop={4:'A4',5:'D5',6:'C5',7:'Bb4',8:'A4',9:'D5',10:'G5',11:'D5',12:'Eb5',13:'C5',14:'D5'})
    for v in V[1:]: og.line(flow(v, sc, r, .9, .5), vel=62, glide=False, ov=.02, fade=.025, skip=.02)
    pe = s.track('pedal', 'organ_ped', lv=-25.5, sends={'cathedral': -3}, dyn=10, expr=[(0,.7),(30,.5),(64,.8),(86,1.),(123,.6)]); pe.line('r:20 D2:4 G2:6 F2:2 | D2:8 A#2:4 D2:4 G#2:8 G2:4 A2:4 | A#2:8 D#2:8 G2:6 F2:2 C2:4 A2:4 | D3:3 C3:1 A2:8 r:16', 0, 64, glide=False, ov=.02, fade=.03, skip=.02)    # the theme's first notes, only in the pedal
    lo = s.track('choir_deep', lv=-28, sends={'cavern': 0}, dyn=12, bright=(900,8000), expr=[(8,.2),(20,.8),(31,.3),(46,.8),(62,.4),(84,1.),(96,.5),(108,.8),(122,.2)]); lo.choir('(D2,A2):8 (D#2,A#2):7 r:1 | r:6 (A#2,D3):8 (G#2,D#3):8 (G2,D3):3 (A2,D3):4 | (A#2,F3):8 (G2,D#3):8 (G2,D3):8 (C3,G3):4 (A2,E3):4 | (D2,A2):12 (D#2,A#2):8', 8, 'm', 58, vowel2='u', n=4, att=1.4, rel=1.8, part='B')
    ce = s.track('cello', CELLO(), lv=-23.5, pan=.2, width=.5, sends={'cavern': -3}, dyn=15, expr=[(31,.2),(40,.6),(54,.8),(63,.35),(72,.7),(84,1.),(95,.4),(112,.1)], eqs=[('hp',70,0,1),('high',2200,4,.7)]); ce.line('r:2 D3:4 D#3:2 | F3:3 D3:5 | C3:3 D#3:1 G#3:4 | G3:2 A#3:2 A3:4 | A3:2 D4:4 C4:2 | A#3:3 G3:5 | A#3:3 A3:1 G3:4 | D#3:2 G3:2 E3:4 | F3:4 D3:7', 32, 58, ov=.14)
    S = strings(s, -31, [(30,.05),(48,.45),(62,.3),(84,.9),(96,.35),(122,.05)], send=-4, parts='cbs celli', space='cavern'); pad(S, [tie(V[0], 8), V[1]], 54)
    w = s.track('drips', None, lv=-29, sends={'well': -4, 'cavern': -3}, width=1.2, hum=0)     # four leaks with their own slow, slightly irregular periods
    for f0, per, g, pn in ((1180,7.7,-1,-.6),(840,11.3,0,.5),(1520,5.9,-7,.75),(620,17.9,1,-.2)):
        t = r.uniform(0, per)
        while t < 126: w.put(synth.st(synth.drop(r, f0*r.uniform(.97,1.03), g=db(g+r.uniform(-4,0)), tau=.07), pn), t); t += per*r.uniform(.9, 1.1)
    drips(w, r, 25, 0, 124, -26, -14)
    m = s.track('metal', None, lv=-31, sends={'cavern': 0}, width=1.2)
    for b, f, g, p_ in ((6,BRK('BrakeDrum1_Bowed_rr2'),-4,-14),(27,GONG('pp'),-6,-9),(40,CYM('bow_20'),-8,-8),(60,BRK('BrakeDrum2_Bowed_rr1'),-6,-12),(76,GONG('p'),-6,-10),(93,P1+'Bass Drum 2/bassdrum_rub10.wav',-2,-8),(104,BRK('BrakeDrum1_Bowed_rr2'),-5,-17),(117,CYM('bow_13'),-10,-10)): m.hit(f, b, g, p_)
    [m.hit(BD2('mp1'), b, -4, -4) for b in (0,12,32,48,64,80,96,108)]
    # ============ combat
    c = pc.stem('facility_combat', -17); sp = {'nave': -9, 'cavern': -17}; arc = [(0,.6),(28,.8),(32,.72),(62,.92),(64,.85),(88,1.),(95,.95),(97,.65),(112,.9),(123,.65)]
    a = c.track('celli', 'celli_spic', lv=-20, pan=.3, sends=sp, expr=arc, dyn=8, bright=(3000,15000)); b_ = c.track('basses', 'cbs_spic', lv=-20.5, pan=.38, sends=sp, expr=arc, dyn=8, bright=(2500,14000)); v_ = c.track('violas', 'vlas_spic', lv=-23, pan=-.15, sends=sp, expr=arc, dyn=8, bright=(3000,15000))
    ostp(a, cut(P,0,32), '0! . . 0 . . h! . . 0 . . 0! . l .', .25, 'D2', 86); ostp(b_, cut(P,0,32), '0! . . . . . 0! . . . . . 0! . . .', .25, 'E1', 90)
    ostp(a, cut(P,32,64), '0! 0 h 0 0! 0 1 0 0! 0 h 0 2! 1 h 0', .25, 'D2', 88); ostp(b_, cut(P,32,64), '0! . . 0 . . 0! . . 0 . . 0! . 0 .', .25, 'E1', 92); ostp(v_, cut(P,48,64), '2! . 1 2! . 1 3! . 2 3! . 2 4! . 3 .', .25, 'D3', 82)
    ostp(a, cut(P,64,96), '0! 0 0 1! 0 0 2! 0 0 1! 0 0 3! 2 1 0', .25, 'C2', 92); ostp(b_, cut(P,64,96), '0! . . 0! . . 0! . . 0! . . 0! . 0 .', .25, 'E1', 94); ostp(v_, cut(P,64,96), '4! 2 3 4! 2 3 5! 3 4 5! 3 4 6! 5 4 2', .25, 'C3', 82)
    ostp(a, cut(P,96,124), '0! . . h . . 0! . . . . . l! . 0 .', .25, 'D2', 88); ostp(b_, cut(P,96,124), '0! . . 0 . . 0! . . . . . 0! . . .', .25, 'E1', 92); ostp(v_, cut(P,108,124), '. . 3! 2 . . 3! 2 . . 4! 2 . 3 2 .', .25, 'D3', 80)
    o2 = c.track('organ_fig', 'organ_loud', lv=-24.5, sends={'cathedral': -7}, dyn=9, expr=arc, eqs=[('high',4500,-3,.7)], hum=.004)
    ostp(o2, cut(P,32,64), '3 . 5 . 4 . 3 . 2 . 4 . 3 . 5 .', .25, 'D3', 86, .8); ostp(o2, cut(P,64,96), '6! 5 4 3 5! 4 3 2 4! 3 5 4 6! 5 7 5', .25, 'C3', 90, .9)
    op = c.track('organ_pedL', 'organ_pedL', lv=-24, sends={'cathedral': -7}, dyn=9, expr=arc); op.line(tie(lead(P, [('D2','C#3'),('A2','C4')])[0], 8), vel=90, glide=False, ov=.02, fade=.03, skip=.02)
    ti = c.track('timp', 'timp', lv=-20.5, pan=.1, sends={'nave': -5}); 
    for b in range(0, 124, 4):
        bass = 36+(chord([h for x, d, h in P if x <= b][-1])[1]) % 12; bass += 12 if bass < 40 else 0
        ti.play('X:.75@96 X:.75@66 H:.5@88 X:1@72 X:.5@60 X:.5@80'.replace('X', f'{"C C# D D# E F F# G G# A A# B".split()[bass%12]}{bass//12-1}').replace('H', f'{"C C# D D# E F F# G G# A A# B".split()[(bass+1)%12]}{(bass+1)//12-1}'), b)
    k = c.track('frame', None, lv=-20, sends={'nave': -7}); g = c.track('big', None, lv=-19.5, sends={'nave': -5, 'cavern': -13}); an = c.track('anvil', None, lv=-26, sends={'cavern': -6}, pan=.35)
    drum(k,'frame','8..5 ..7. .5.. 6...',0,rep=8,fill='8..5 ..7. 6.66 7788'); drum(k,'frame','8.45 .57. 5.4. 7.56',32,rep=8,fill='8.45 .57. 7788 8899'); drum(k,'frame','9.57 5.8. 6.58 5.78',64,rep=8,fill='9.57 5.8. 7888 9999'); drum(k,'mute','7... ..5. ..6. ....',96,rep=7,fill='7..5 ..6. 6.6. 7778')
    drum(g,'bass','9... .... ..7. ....',0,rep=8); drum(g,'big','8... ..6. .... 6...',32,rep=8); drum(g,'big','9... ..7. ..8. ....',64,rep=8); drum(g,'bass','9... .... .... ..6.',96,rep=7)
    drum(an,'anvil','.... .... .... 7...',16,rep=12,pitch=-5); drum(an,'anvil','.... 7... .... 7..5',64,rep=8,pitch=-5); drum(an,'brake','.... .... 6... ....',96,rep=7,pitch=-8)
    g.hit(CYM('cresc_4s'), 60, -8, -3); g.hit(GONG('ff'), 64, -8, -6); g.hit(GONG('mf'), 0, -11, -6)
    br = {'nave': -6, 'cavern': -11}; tb = c.track('tbn', 'tbn', lv=-21.5, pan=.22, sends=br); tu = c.track('tuba', 'tuba', lv=-24.5, sends=br); hn = c.track('horns', 'horn', lv=-21.5, pan=-.25, sends=br)
    for b, d, p, v in ((8,3.5,'D3',88),(12,7,'D#3',94),(20,3.5,'D3',92),(24,7,'G2',94),(96,5.5,'D3',98),(102,5.5,'D3',94),(108,7,'D#3',100),(116,7,'D3',94)): tb.n(b, d, p, v, sw=SFC); tu.n(b, d, M(p)-12, v-6, sw=SFC)
    hn.line('A3:3 G3:1 F3:2 D3:2 | F3:3 A#3:1 D4:4 | C4:3 D#4:1 G#4:4 | G4:2 A#4:2 | A4:3.5', 32, 96, glide=False, ov=.02); hn.line('D5:3 C5:1 A4:2 F4:2 | G4:3 A#4:1 D#5:4 | D5:3 A#4:1 G4:4 | D#4:2 G4:2 | E4:3.5', 64, 106, glide=False, ov=.02); tb.line('A#3:3 A3:1 F3:4 | D#3:3 G3:1 A#3:4 | A#3:3 G3:1 D3:4 | C3:2 D#3:2 | A2:3.5', 64, 100, glide=False, ov=.02)
    co = c.track('choir', lv=-21, sends={'cavern': -6, 'nave': -8}); 
    for b0, t in ((12,'D3 G3 A#3'),(15,'D3 G3 D4'),(24,'D3 G3 A#3'),(27,'D3 G3 D4'),(108,'D#3 G3 A#3'),(111,'D#3 G3 D4'),(116,'D3 A3 D4')): stab(co, b0, 2, t, vel=96)
    co.choir('(A2,D3,F3):7 r:1 (A#2,D3,F3):7 r:1 (C3,D#3,G#3):7 r:1 (A#2,D3,G3):4 (A2,D3,E3):3.6', 32, 'o', 90, vowel2='a', n=4, att=.15, rel=.5)
    satb(co, cut(P,64,96), vowel='o', vowel2='a', vel=100, n=4, att=.1, rel=.4, sop={0:'F5',1:'G5',2:'G5',3:'Eb5',4:'E5'}, rg=(('D2','Eb3'),('A2','F4'),('F3','C5'),('C5','G5')))
    return pc
if __name__ == '__main__': finish(make(), ONLY or None)
