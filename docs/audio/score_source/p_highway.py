from kit import *
H = 'Am:8 F/A:4 Am:4 Em:4 | Dm/A:4 Am:4 F:4 C/E:4 Dm:4 Em:4 | Am:4 G:4 F:6 Dm:6 | F:4 C/E:4 Dm:4 Am/C:4 Bbmaj7:8 F/A:4 Em:4 | Dm:4 F:4 Am/E:4 Em:4 F:4 G:4 | Am:8 Fmaj7:8 Dm9:8 Am:4 Em7:4 A5:8'
A, B, C, D, E_, F_ = 0, 20, 44, 64, 96, 120
def make():
    pc = Piece('highway', 132, 160, tempo=[(0,1),(18,.985),(22,1.0),(63,.98),(66,1.015),(94,1.0),(118,.985),(122,1.0),(156,.97)], key='A aeolian (phrygian colouring)')
    P = prog(H); r = rng('highway'); sc = 'A B C D E F G'
    # ================= explore ==================
    s = pc.stem('highway_explore', -19)
    ex = [(0,.12),(14,.18),(22,.42),(40,.34),(48,.46),(60,.3),(66,.62),(80,.86),(88,.66),(97,.36),(112,.5),(121,.26),(140,.18),(158,.1)]
    S = strings(s, -28.5, ex, send=-6); V = lead(P, [('E1','E3'),('E2','D4'),('A3','F4'),('C4','F5')], sop=None); V = [tie(V[0], 8)]+[flow(v, sc, r, .65, .55) for v in V[1:]]
    pad(S, V, 66)
    ho = s.track('horn', 'horn', lv=-22, pan=-.15, width=.5, sends={'cavern': -1, 'cathedral': -8}, dry=-3, expr=[(0,.3),(5,.75),(10,.6),(14,.55),(19,.2),(44,.35),(48,.6),(56,.5),(63,.15),(95,.3),(104,.7),(112,.55),(120,.3),(126,.62),(134,.4),(148,.5),(159,.15)], dyn=15)
    ho.line('r:3 E4:1 | A4:6 G4:1 E4:1 | D4:1.5 E4:4.5 r:2', A, 64, glide=False, ov=.05)
    ho.line('A4:2 B4:1 C5:1 | D5:3 B4:1 | C5:4 A4:2 | F4:2 A4:2 G4:1.6', C, 58, glide=False, ov=.05)
    ho.line('D4:1 F4:1 A4:2 | C5:3 A4:1 | E4:4 | G4:3 E4:1 | A4:3 F4:1 | D4:3.5', E_, 66, glide=False, ov=.05)
    ho.line('r:4 E4:1 A4:5 | G4:1 E4:3 r:4 | r:3 A3:1 D4:2 F4:2 | E4:4 r:4 | r:2 E4:1 A3:5', F_, 58, glide=False, ov=.05)
    ce = s.track('cello', CELLO(), lv=-23, pan=.18, width=.5, sends={'cathedral': -7}, dyn=15, expr=[(19,.25),(25,.65),(33,.8),(41,.4),(47,.2),(62,.3),(74,.8),(86,.95),(95,.4),(100,.55),(112,.7),(121,.35),(150,.3),(159,.1)], eqs=[('hp',85,0,1),('high',2200,4,.7)])
    ce.line('r:2 A3:1 B3:1 | C4:3 B3:1 | A3:2 G3:2 | E3:3 G3:1 | A3:4 | E3:3', B, 60)
    ce.line('A3:3 C4:1 | G3:3 E3:1 | F3:2 E3:1 D3:1 | E3:4 | D4:3 C4:1 A#3:2 A3:2 | C4:3 A3:1 | G3:2 B3:1.8', D, 64)
    ce.line('r:2 A3:2 | F3:2 G3:1 A3:1 | C4:3 B3:1 | B3:3 G3:1 | C4:2 A3:2 | B3:2 G3:2 | A3:7', E_, 58); ce.line('r:12 E3:1 D3:3 | A3:4 G3:1 E3:6', F_+4, 52)
    vn = s.track('violins', 'vlns', lv=-24.5, pan=-.3, sends={'cathedral': -5}, expr=[(63,.3),(72,.7),(82,.95),(90,.7),(97,.25)], dyn=16)
    vn.line('A4:3 C5:1 | G4:3 E4:1 | F4:2 E4:1 D4:1 | E4:4 | D5:3 C5:1 A#4:2 A4:2 | C5:3 A4:1 | G4:2 B4:2', D, 74, glide=False, ov=.14, fade=.12)
    lu = s.track('lute', None, lv=-27, pan=.3, sends={'cavern': -7, 'cathedral': -10})   # a road with stones missing: irregular broken figure
    for b0, tx in ((A+8,'A2:1/2 E3:1/2 A3:1 r:1 B3:1/2 E3:1/2 r:2 C4:1 B3:1 r:1 G3:1/2 E3:3/2'),(B,'(D3,A3):1 r:1/2 F3:1/2 r:2 (A2,E3):1 r:1 C4:1/2 B3:1/2 A3:1 F2:1/2 C3:1/2 A3:2 r:1 (E3,G3):1 C4:1/2 G3:1/2 r:2 D3:1 A3:1/2 F3:1/2 r:2 E3:1/2 B3:1/2 r:3'),
        (C,'A2:1/2 E3:1/2 C4:1 r:2 G2:1/2 D3:1/2 B3:1 r:2 F2:1/2 C3:1/2 A3:1 r:1 G3:1/2 A3:1/2 r:2 D3:1/2 A3:1/2 F3:1 r:4'),(E_+4,'F2:1/2 C3:1/2 A3:1 r:2 E3:1/2 A3:1/2 C4:1 r:2 E3:1/2 B3:1/2 G3:1 r:2 F3:1 C4:1/2 A3:1/2 r:2 G2:1/2 D3:1/2 B3:1 r:2'),
        (F_,'(A2,E3):1 C4:1/2 B3:1/2 A3:1 r:5 F2:1/2 C3:1/2 E3:1/2 A3:3/2 r:5 D3:1/2 A3:1/2 E4:1/2 F4:3/2 r:5 A2:1/2 E3:1/2 A3:1 r:2 E3:1/2 G3:1/2 D4:1 r:2 (A2,E3,A3):8')): pluckt(lu, tx, b0, 62)
    dr = s.track('drum', None, lv=-30, sends={'cavern': -2}, pan=-.1)
    for b, g in ((0,-4),(3,-11),(20,-6),(43.5,-12),(44,-5),(64,-3),(72,-7),(80,-2),(88,-6),(96,-6),(120,-4),(136,-9),(152,-10)): dr.hit(BD2('mp1'), b, g)
    for b in (19, 43, 62.5, 95, 119, 150): dr.hit(FM('L',2,1), b, -10); dr.hit(FM('L',2,2), b+.5, -13)
    dr.hit(CYM('bow_13'), 36, -14); dr.hit(CYM('bow_7'), 114, -14); dr.hit(CYM('roll_mp1_nloop'), 76, -17, cut=5, fade=4)
    be = bell(s, lv=-36, shift=-12, send=0, space='cavern'); be.n(0, 6, 'A3', 50); be.n(64, 6, 'A3', 60); be.n(120, 6, 'E3', 46)
    s.bed(windbed(pc, r), -17); s.bed(synth.drone(pc.L, 55, r, 10, 1.6), -26, {'cathedral': -8})
    # ================= combat ==================
    c = pc.stem('highway_combat', -17); sp = {'nave': -9}
    arc = [(0,.55),(18,.7),(20,.62),(42,.78),(44,.6),(62,.72),(64,.92),(80,1.),(94,.9),(96,.55),(118,.8),(120,.8),(140,.95),(152,.8),(159,.6)]
    o1 = c.track('celli', 'celli_spic', lv=-20, pan=.3, sends=sp, expr=arc, dyn=9, bright=(3000,15000)); o2 = c.track('basses', 'cbs_spic', lv=-21, pan=.4, sends=sp, expr=arc, dyn=9, bright=(2500,14000)); o3 = c.track('violas', 'vlas_spic', lv=-23, pan=-.1, sends=sp, expr=arc, dyn=9, bright=(3000,15000))
    Q_ = lambda a, b: [(x, min(d, b-x), h) for x, d, h in P if a <= x < b]
    ostp(o1, Q_(A,B), '0! . 0 0 1! . 0 0 0! . 0 2 1! 0 h 0', .5, 'A2', 80); ostp(o2, Q_(A,B), '0! . . 0 . . 0! . 0! . . 0 . 0 h .', .5, 'E1', 86)
    ostp(o1, Q_(B,C), '0! 0 1 0 2! 0 1 0 0! 0 1 2 3! 2 1 0', .5, 'A2', 84); ostp(o2, Q_(B,C), '0! . . 0 . . 0! . ', .5, 'E1', 90); ostp(o3, Q_(B+8,C), '. . 2! . . 3 . . 2! . . 4 . 3 . 2', .5, 'E3', 82)
    ostp(o1, Q_(C,D), '0! . . 0! . . 0! .', .5, 'A2', 92); ostp(o2, Q_(C,D), '0! . . 0! . . 0! .', .5, 'E1', 94); ostp(o3, Q_(C+8,D), '0! 1 2 0! 1 2 0! 2', .5, 'A3', 84)
    ostp(o1, Q_(D,E_), '0! 0 2 1 0! 0 3 2 1! 0 2 1 0! 1 2 3', .25*2, 'A2', 92); ostp(o2, Q_(D,E_), '0! 0 . 0 0! . 0 0', .5, 'E1', 94); ostp(o3, Q_(D,E_), '0 1 2 1 3! 1 2 1', .25, 'E3', 82)
    ostp(o1, Q_(E_,F_), '0! . . . 0 . . . 0! . . h . 0 . .', .5, 'A2', 84); ostp(o3, Q_(E_,F_), '. 0 1 . 0 2 . 1', .5, 'A3', 78); ostp(o2, Q_(E_+8,F_), '0! . . . . . 0 0', .5, 'E1', 88)
    ostp(o1, Q_(F_,160), '0! 0 h 0 1! 0 0 0 0! 0 h 0 2! 1 h 0', .5, 'A2', 90); ostp(o2, Q_(F_,160), '0! . . 0 . 0 0! .', .5, 'E1', 94); ostp(o3, Q_(F_+16,152), '3! 2 1 2 3! 2 1 2 4! 2 1 2 3! 2 1 0', .25, 'E3', 80)
    k = c.track('frame', None, lv=-18.5, sends={'nave': -8}, pan=-.12, eqs=[('low',90,2,.7)]); k2 = c.track('small', None, lv=-25, sends={'nave': -7}, pan=.3); bg = c.track('big', None, lv=-20, sends={'nave': -6, 'cathedral': -14})
    a1, a2 = '8..4 ..6. ..7. 4.3.', '8..4 ..6. .57. 4.65'
    drum(k,'frame',a1,A,rep=5,fill='8..4 ..6. 7.7. 7567'); drum(bg,'bass','8... .... .... ..5.',A,rep=5)
    drum(k,'frame',a2,B,rep=6,fill='8..4 ..6. 7.76 6789'); drum(k2,'muteS','..4. 5.4. ..4. 5.45',B,rep=6); drum(bg,'bass','8... ..6. ..7. ....',B,rep=6)
    drum(k,'frame','8..5 ..7. ..6. ....',C,rep=2); drum(k,'mute','8.4. 4.7. 4.4. 7.4. 5.5.',C+8,rep=2); drum(k,'frame','9... ..77',C+18,rep=1); drum(bg,'big','8... .... ....',C+8,rep=4)
    drum(k,'frame','9..5 4.7. .58. 5.45',D,rep=8,fill='9..5 7.7. 7878 8899'); drum(k2,'frameS','..5. 7..4 ..5. 7.54',D,rep=8); drum(bg,'bass','9... ..6. 7... ..5.',D,rep=8); [bg.hit(BD2('f'), b, -2) for b in (D, D+16, D+24)]
    drum(k,'mute','7..3 ..5. ..6. 3...',E_,rep=6,fill='7..3 ..5. 6.6. 6677'); drum(k2,'side','.... 5... .... 5..3',E_+8,rep=4,g=-4); drum(bg,'bass','7... .... .... ....',E_,rep=6)
    drum(k,'frame','9..5 ..7. 5.7. 5.45',F_,rep=8,fill='9..5 ..7. 5.7. 7878'); drum(k2,'muteS','4.45 6.45 4.45 6.45',F_+16,rep=4); drum(bg,'bass','9... ..6. ..7. ..6.',F_,rep=8); drum(k,'frame','9... .... 6... ....',F_+32,rep=2,fill='7... ..5. 6.6. 6667')
    bg.hit(CYM('cresc_4s'), D-4.9, -9); bg.hit(CYM('cresc_2s'), F_-2.5, -11); bg.hit(GONG('mf'), D, -10)
    # brass: rising answer to the horn call, in low octaves
    be_ = {'nave': -6, 'cathedral': -14}; tb = c.track('tbn', 'tbn', lv=-22, pan=.25, sends=be_); hn = c.track('horns', 'horn', lv=-21, pan=-.25, sends=be_); tu = c.track('tuba', 'tuba', lv=-26, pan=.1, sends=be_)
    for b, d, p, v in ((8,4,'A2',88),(12,3.5,'C3',90),(16,3.5,'B2',94),(44,3.5,'A2',96),(48,3.5,'B2',98),(52,5.5,'C3',100),(58,5,'D3',104),(120,7,'A2',96),(128,7,'C3',98),(136,7,'D3',100),(144,3.5,'E3',102),(148,3.5,'D3',100)): tb.n(b, d, M(p), v, sw=SFC); tu.n(b, d, M(p)-12 if M(p) > 45 else M(p), v-6, sw=SFC)
    hn.line('r:2 A3:1 B3:1 | C4:3 B3:1 | A3:2 G3:2 | E3:3 G3:1 | A3:4 | E3:3.5', B, 92, glide=False, ov=.03)
    hn.line('A4:3 C5:1 | G4:3 E4:1 | F4:2 E4:1 D4:1 | E4:4 | D5:3 C5:1 A#4:2 A4:2 | C5:3 A4:1 | G4:2 B4:2', D, 104, glide=False, ov=.03); tb.line('A3:3 C4:1 | G3:3 E3:1 | F3:2 E3:1 D3:1 | E3:4 | D4:3 C4:1 A#3:2 A3:2 | C4:3 A3:1 | G3:2 B3:2', D, 98, glide=False, ov=.03)
    ch = c.track('choir', lv=-21, sends={'cathedral': -7, 'nave': -10}, eqs=[('hp',120,0,1)])
    for b, d, t in ((20,1.4,'A3 D4 F4'),(24,1.4,'A3 C4 E4'),(36,1.4,'A3 D4 F4'),(40,3,'G3 B3 E4'),(52,1,'A3 C4 F4'),(53.5,1,'A3 C4 F4'),(55,2,'A3 C4 F4'),(58,1,'A3 D4 F4'),(59.5,1,'A3 D4 F4'),(61,2.6,'A3 D4 A4')): stab(ch, b, d, t, vel=96)
    W = lead(Q_(D,E_), [('F2','E3'),('C3','E4'),('E3','A4'),('E4','F5')], sop={0:'C5',1:'C5',2:'D5',3:'C5',4:'D5',5:'C5',6:'B4'})
    for v in W: ch.choir(tie(v), vowel='o', vowel2='a', vel=98, n=4, att=.12, rel=.5)
    for b, t in ((136,'A3 D4 F4'),(139,'A3 E4 F4'),(144,'A3 C4 E4'),(148,'G3 B3 D4')): stab(ch, b, 2.2, t, vel=94)
    return pc
if __name__ == '__main__': finish(make(), sys.argv[1:] or None)
