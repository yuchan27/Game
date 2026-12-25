from kit import *
P = prog('Dm:12 Ebmaj7/D:12 Dm:6 Gm/D:6 | Dm:6 Cm/Eb:6 Gm:6 Dm:6 Gm:6 Ab:6 Gm:6 Asus4:3 A:3 | Bb:6 F/A:6 Gm:6 Dm/F:6 Eb:6 Cm:6 Ab:6 A:6 | Dm:12 Ebmaj7/D:12 Gm/D:9 A/C#:9 | Dm:6 Eb:6 F:6 Gm:6 Ab:6 Cm/G:6 Bb/F:6 Em7b5:6 A7:12 | Dm:6 Bb:6 Gm:6 Eb:6 Cm:6 A:12 | Dm:12 D5:12')
I, II, III, IV, V_, VI, VII = 0, 36, 84, 132, 174, 234, 276
sc = 'D Eb F G A Bb C'
INV = 'D4:4 D#4:2 | G4:4 G#4:2 | G4:6 | F4:3 D4:3 | G4:4 A#4:2 | C5:4 D#5:2 | D5:3 A#4:3 | A4:3 C#5:3'          # the well theme turned upside down: rising, never settling
T3 = 'D5:4 C5:2 | A4:4 C5:2 | A#4:4 A4:1 G4:1 | A4:6 | G4:2 A#4:2 D#5:2 | D5:2 C5:4 | C5:2 D#5:4 | E5:3 C#5:3'
T5 = 'D5:4 D#5:2 | G5:4 F5:2 | F5:3 C5:3 | D5:4 A#4:2 | D#5:3 C5:3 | G5:3 D#5:3 | F5:3 D5:3 | E5:3 G5:3 | G5:6 | G5:3 E5:1 C#5:2'
T6 = 'F5:6 | F5:3 D5:3 | G5:3 D5:3 | G5:3 A#5:3 | G5:3 D#5:3 | E5:6 | C#5:6'
def low(st, sp, arc, hard):
    a = st.track('celli', 'celli_spic', lv=-20, pan=.3, sends=sp, expr=arc, dyn=8, bright=(3000,15000)); b = st.track('basses', 'cbs_spic', lv=-21, pan=.4, sends=sp, expr=arc, dyn=8, bright=(2500,14000)); v = st.track('violas', 'vlas_spic', lv=-23, pan=-.05, sends=sp, expr=arc, dyn=8, bright=(3000,15000)); n = st.track('violins', 'vlns_spic', lv=-23.5, pan=-.38, sends=sp, expr=arc, dyn=8, bright=(3000,15000)); return a, b, v, n
def make():
    pc = Piece('boss', 125, 300, tempo=[(0,1),(34,.985),(38,1.0),(82,.985),(86,1.01),(130,.99),(136,.985),(172,.97),(176,1.015),(230,1.0),(236,1.01),(274,.985),(298,.99)], key='D minor / phrygian, 3/4', space='nave'); r = rng('boss')
    # -------------------- phase 1: dread, choir and strings, the inverted theme
    s = pc.stem('boss_1', -17.5); sp = {'nave': -8, 'cathedral': -15}
    arc = [(0,.35),(30,.6),(36,.55),(80,.8),(84,.72),(128,.9),(134,.4),(170,.7),(174,.8),(230,.98),(236,1.),(272,.95),(277,.5),(299,.35)]
    a, b, v, n = low(s, sp, arc, False)
    ostp(a, cut(P,12,II), '0! . . 0 . .  h! . . 0 . .', .5, 'D2', 80); ostp(b, cut(P,0,II), '0! . . . . . . . . . . .', .5, 'D1', 88)
    ostp(a, cut(P,II,III), '0! . 0 1 . 0', .5, 'C2', 84); ostp(b, cut(P,II,III), '0! . . . 0 .', .5, 'E1', 88); ostp(v, cut(P,60,III), '. 2 1 . 3 1', .5, 'D3', 78)
    ostp(a, cut(P,III,IV), '0! 0 1 0 2 1', .5, 'C2', 88); ostp(b, cut(P,III,IV), '0! . . 0 . .', .5, 'E1', 90); ostp(v, cut(P,III,IV), '1! 2 3 1! 3 2', .5, 'D3', 80)
    ostp(b, cut(P,IV,V_), '0! . . . . .', .5, 'D1', 84); ostp(v, cut(P,144,V_), '1 . 2 . 1 .', .5, 'D3', 70)
    ostp(a, cut(P,V_,VI), '0! 0 1 2! 1 0', .5, 'C2', 90); ostp(b, cut(P,V_,VI), '0! . 0 0! . 0', .5, 'E1', 92); ostp(n, cut(P,V_+12,VI), '2! 3 4 3 4 2', .5, 'A3', 80); ostp(v, cut(P,V_,VI), '. 1 2 . 2 3', .5, 'D3', 80)
    ostp(a, cut(P,VI,VII), '0! 1 2 0! 2 1', .5, 'C2', 92); ostp(b, cut(P,VI,VII), '0! . 0 0! . 0', .5, 'E1', 94); ostp(n, cut(P,VI,VII), '4! 3 2 4! 2 3', .5, 'A3', 82); ostp(a, cut(P,VII,300), '0! . . h . .', .5, 'D2', 82); ostp(b, cut(P,VII,300), '0! . . . . .', .5, 'D1', 86)
    S = strings(s, -26, arc, send=-7, dyn=13); W = lead(P, [('C2','F3'),('A2','D4'),('Eb3','Bb4'),('C4','G5')]); pad(S, [tie(W[0], 12)]+[tie(w, 12) for w in W[1:]], 82, ov=.12, fade=.12, sw=None)
    so = s.track('choir_theme', lv=-19.5, sends={'cathedral': -5, 'nave': -9}, dyn=11, bright=(2200,16000), expr=[(34,.45),(60,.7),(83,.8),(100,.85),(131,.8),(174,.8),(210,.95),(236,1.),(275,.9)])
    so.choir(INV, II, 'o', 86, vowel2='a', n=6, att=.18, rel=.5); so.choir(INV, II, 'o', 78, tr=-12, vowel2='a', n=5, att=.18, rel=.5); so.choir(T3, III, 'a', 88, n=6, att=.14, rel=.45); so.choir(T5, V_, 'o', 94, vowel2='a', n=6, att=.12, rel=.45); so.choir(T6, VI, 'a', 100, n=6, att=.1, rel=.5)
    cb = s.track('choir_body', lv=-23, sends={'cathedral': -5, 'nave': -9}, dyn=11, expr=arc)
    for x in lead([p for p in P if III <= p[0] < IV or V_ <= p[0] < VII], [('F2','F3'),('A2','E4'),('E3','Bb4')]): cb.choir(tie(x, 6), vowel='o', vowel2='a', vel=86, n=4, att=.14, rel=.45)
    cb.choir('(D3,A3):11 r:1 (D#3,G3):11 r:1 (D3,G3):8 r:1 (C#3,A3):8', IV, 'm', 70, vowel2='u', n=5, att=.8, rel=1.)
    ce = s.track('cello', CELLO(), lv=-21, pan=.15, width=.5, sends={'cathedral': -7}, dyn=13, expr=[(131,.4),(142,.8),(154,.7),(166,1.),(174,.4)], eqs=[('hp',80,0,1),('high',2200,5,.7)]); ce.line('r:2 D3:2 D#3:2 | G3:4 F3:2 | G3:4 G#3:2 | A#3:3 G3:3 | A#3:3 G3:3 D3:3 | E3:3 A3:3 C#4:3', IV, 72, ov=.1)
    ti = s.track('timp', 'timp', lv=-21.5, pan=.1, sends={'nave': -5}); k = s.track('frame', None, lv=-22, sends={'nave': -7}); g = s.track('big', None, lv=-21, sends={'nave': -5, 'cathedral': -11})
    for b0 in range(0, 36, 6): ti.n(b0, 2, 'D2' if 0 else 'D3', 84); ti.n(b0+5, .5, 'D3', 56); ti.n(b0+5.5, .5, 'A2', 62)
    for x, d, h in P:
        if x < II or IV <= x < V_ or x >= VII: continue
        q = 36+chord(h)[1] % 12; q += 12 if q < 40 else 0
        for y in range(0, int(d), 3): ti.n(x+y, 1, q, 92 if y % 6 == 0 else 76); ti.n(x+y+2, .5, q, 62) if (x+y) % 6 else ti.n(x+y+2.5, .5, q, 66)
    ti.play('D3:9@84 D3:3@60 | D3:9@84 D3:3@66 | D3:9@86 C#3:1@70 C#3:1@76 C#3:1@80 C#3:.5@84 C#3:.5@86 C#3:.5@88 C#3:.5@90 C#3:.5@92 C#3:.5@94 C#3:3@100', IV)
    drum(g,'big','8... .... ....',0,step=.25,rep=12); drum(k,'frame','7..... ..5.6.',II,.25,rep=16,fill='7.6.6. 7.7.8.'); drum(g,'bass','8..... ......',II,.25,rep=16); drum(k,'frame','8...5. 6.5.6.',III,.25,rep=16,fill='8.7.7. 8.8.9.'); drum(g,'bass','8..... ..6...',III,.25,rep=16)
    drum(k,'frame','8...5. 7.5.6.',V_,.25,rep=20,fill='8.8.8. 9.9.9.'); drum(g,'big','9..... ..6...',V_,.25,rep=20); drum(k,'frame','9...6. 8.6.7.',VI,.25,rep=14,fill='9.7... ......'); drum(g,'big','9..... ..8...',VI,.25,rep=14); drum(g,'big','7..... ...... ...... ......',VII,.25,rep=4)
    g.hit(GONG('mf'), 0, -7, -3); g.hit(CYM('cresc_4s'), 26, -11, -2); g.hit(GONG('f'), V_, -9, -3); g.hit(CYM('cresc_7.5s'), V_-17.4, -9, -2); g.hit(CYM('cresc_2s'), VI-4.8, -10); g.hit(GONG('ff'), VI, -8, -3)
    hn = s.track('horns', 'horn', lv=-22.5, pan=-.25, sends={'nave': -6, 'cathedral': -11}, dyn=10, expr=arc); hn.line(INV, II, 80, glide=False, ov=.02, tr=-0); hn.line(T3, III, 88, glide=False, ov=.02, tr=-12); hn.line(T5, V_, 98, glide=False, ov=.02, tr=-12); hn.line(T6, VI, 104, glide=False, ov=.02, tr=-12)
    tb = s.track('tbn', 'tbn', lv=-24.5, pan=.25, sends={'nave': -6}, dyn=10, expr=arc); [tb.line(tie(x, 6), vel=88, glide=False, ov=.02) for x in lead([p for p in P if V_ <= p[0] < VII], [('D2','E3'),('A2','F4')])]
    be = bell(s, lv=-29, shift=-12, send=-1); [be.n(x, 6, 'D4', 80) for x in (0, II, III, IV, IV+24, V_, VI, VII)]
    s.bed(synth.drone(pc.L, 36.71, r, 14, 1.1, .3)*bend(pc, [(0,1),(36,.4),(130,.3),(140,.9),(172,.5),(276,.8)]), -19, {'nave': -10})
    # -------------------- phase 2: same bones, flood
    t = pc.stem('boss_2', -15.8, drive=.8); sp = {'nave': -9, 'cathedral': -18}
    arc = [(0,.7),(30,.88),(36,.8),(80,.95),(84,.88),(128,1.),(133,.62),(170,.92),(174,.92),(230,1.),(236,1.),(274,1.),(277,.75),(299,.7)]
    a, b, v, n = low(t, sp, arc, True)
    ostp(a, cut(P,0,II), '0! 0 h 0 1! 0 0 h 0! 0 2 1', .25, 'D2', 90); ostp(b, cut(P,0,II), '0! . 0 . 0! . . 0 0! . 0 .', .25, 'D1', 94); ostp(v, cut(P,12,II), '2! 1 2 3! 1 2 4! 1 2 3! 2 1', .25, 'D3', 82)
    ostp(a, cut(P,II,III), '0! 0 1 0 0! 0 2 0 0! 1 2 1', .25, 'C2', 92); ostp(b, cut(P,II,III), '0! . 0 0 0! . 0 0 0! . 0 .', .25, 'E1', 94); ostp(v, cut(P,II,III), '3! 1 2 3! 1 2 4! 2 3 4! 2 1', .25, 'C3', 84); ostp(n, cut(P,60,III), '4! . 3 5! . 3 6! . 4 5! . 3', .25, 'G3', 82)
    ostp(a, cut(P,III,IV), '0! 1 0 2 0! 1 0 3 0! 2 1 0', .25, 'C2', 94); ostp(b, cut(P,III,IV), '0! . 0 . 0! . 0 . 0! . 0 0', .25, 'E1', 96); ostp(n, cut(P,III,IV), '6! 5 4 5 6! 5 4 3 5! 4 3 4', .25, 'G3', 84); ostp(v, cut(P,III,IV), '3! 2 1 2 3! 2 1 2 4! 3 2 1', .25, 'C3', 84)
    ostp(a, cut(P,IV,V_), '0! . 0 h . 0 0! . . 0 h .', .25, 'D2', 90); ostp(b, cut(P,IV,V_), '0! . . 0 . . 0! . . . . .', .25, 'D1', 94); ostp(v, cut(P,150,V_), '2! 1 2 3! 1 2 2! 1 2 4! 3 2', .25, 'D3', 82)
    ostp(a, cut(P,V_,VI), '0! 0 1 2 0! 0 1 3 0! 3 2 1', .25, 'C2', 96); ostp(b, cut(P,V_,VI), '0! 0 . 0 0! 0 . 0 0! 0 0 0', .25, 'E1', 96); ostp(n, cut(P,V_,VI), '5! 6 7 6 5! 6 7 5 8! 7 6 5', .25, 'G3', 86); ostp(v, cut(P,V_,VI), '3! 4 5 4 3! 4 5 3 6! 5 4 3', .25, 'C3', 86)
    ostp(a, cut(P,VI,VII), '0! 2 1 2 0! 2 1 2 3! 2 1 0', .25, 'C2', 98); ostp(b, cut(P,VI,VII), '0! 0 0 0 0! 0 0 0 0! 0 0 0', .25, 'E1', 98); ostp(n, cut(P,VI,VII), '8! 7 6 7 8! 7 6 5 7! 6 5 6', .25, 'G3', 88); ostp(v, cut(P,VI,VII), '4! 3 2 3 4! 3 2 3 5! 4 3 2', .25, 'C3', 88); ostp(a, cut(P,VII,300), '0! 0 h 0 1! 0 0 h 0! 0 l 0', .25, 'D2', 92); ostp(b, cut(P,VII,300), '0! . 0 . 0! . . 0 0! . 0 .', .25, 'D1', 94)
    k = t.track('frame', None, lv=-19.5, sends={'nave': -8}); k2 = t.track('toms', None, lv=-23, sends={'nave': -8}, pan=.35); g = t.track('big', None, lv=-19.5, sends={'nave': -6}); an = t.track('iron', None, lv=-26.5, sends={'nave': -6}, pan=-.35); ro = t.track('rope', None, lv=-26, sends={'nave': -7}, pan=-.2)
    for b0, e0, pt, fl in ((0,12,'8.5. 6..5 7.5.','8.77 7788 8899'),(II,16,'8.56 5.6. 7.56','8.77 7788 8899'),(III,16,'9.56 5.7. 8.67','9.88 8899 9999'),(IV,14,'8... ..6. 5...','8.6. 7788 8999'),(V_,20,'9.67 6.8. 8.78','9.88 8999 9999'),(VI,14,'9.78 7.8. 9.89','9.88 8999 9999'),(VII,8,'8.5. 6..5 7.5.','8.66 6677 7788')): drum(k,'frame',pt,b0,rep=e0,fill=fl)
    drum(g,'big','9... .... 7...',0,rep=44); drum(g,'big','9... .... ....',IV,rep=14); drum(g,'big','9... ..7. 8...',V_,rep=34); drum(g,'big','9... .... 7...',VII,rep=8)
    drum(k2,'log','..6. 7.5. ..6.',0,rep=12,pitch=-4); drum(k2,'log','.56. 7.6. .567',II,rep=32,pitch=-4); drum(k2,'log','6.67 7.67 7.78',V_,rep=34,pitch=-5); drum(an,'anvil','.... 8... 8...',II,rep=32,pitch=-2); drum(an,'anvil','.... .... 7...',IV,rep=14,pitch=-6); drum(an,'anvil','.... 8.6. 8.6.',V_,rep=34,pitch=-2); drum(ro,'rope','6.45 6.45 6.66',III,rep=16); drum(ro,'rope','6666 7666 8677',V_,rep=34,g=-2)
    for x in (0, II, III, IV, V_, V_+36, VI, VI+18, VII): g.hit(GONG('ff'), x, -10, -3)
    [g.hit(CYM('cresc_2s'), x-4.8, -9) for x in (II, III, V_, VI, 300)]; g.hit(CYM('cresc_4s'), V_-9.6, -9)
    ti = t.track('timp', 'timp', lv=-22, pan=.1, sends={'nave': -6})
    for x, d, h in P:
        q = 36+chord(h)[1] % 12; q += 12 if q < 40 else 0
        for y in range(0, int(d), 3): ti.n(x+y, .7, q, 98); ti.n(x+y+.75, .7, q, 70); ti.n(x+y+1.5, .5, q, 84); ti.n(x+y+2.25, .5, q, 74)
    br = {'nave': -7, 'cathedral': -14}; hn = t.track('horns', 'horn', lv=-20, pan=-.25, sends=br, dyn=7, expr=arc); tb = t.track('tbn', 'tbn', lv=-20.5, pan=.25, sends=br, dyn=7, expr=arc); tu = t.track('tuba', 'tuba', lv=-24, sends=br); tp = t.track('trumpet', 'trumpet', lv=-24.5, pan=-.08, sends=br, eqs=[('high',4500,-3,.7)], dyn=7, expr=arc)
    for x in range(0, 36, 12): [tb.n(x+o, d, p, 104, sw=SFZP) for o, d, p in ((0,2.5,'D3'),(3,1.4,'D#3'),(4.5,1.4,'D3'),(6,2.5,'A2'),(9,2.8,'D3'))]; [tu.n(x+o, d, p, 96, sw=SFZP) for o, d, p in ((0,2.5,'D2'),(6,2.5,'A1'),(9,2.8,'D2'))]
    tb.line(INV, II, 104, glide=False, ov=.01, tr=-12); hn.line(INV, II, 106, glide=False, ov=.01); hn.line(T3, III, 108, glide=False, ov=.01, tr=-12); tb.line(T3, III, 106, glide=False, ov=.01, tr=-12); hn.line(T5, V_, 112, glide=False, ov=.01, tr=-12); tb.line(T5, V_, 108, glide=False, ov=.01, tr=-24 if 0 else -12); tp.line(T5, V_, 100, glide=False, ov=.01); tp.line(T6, VI, 106, glide=False, ov=.01); hn.line(T6, VI, 114, glide=False, ov=.01, tr=-12)
    [tb.n(x, d-.2, 36+chord(h)[1] % 12+(12 if chord(h)[1] < 4 else 0), 110, sw=SFC) for x, d, h in cut(P,VI,VII)]; [tu.n(x, min(d, 6)-.2, 24+chord(h)[1] % 12+(12 if chord(h)[1] < 5 else 0), 100, sw=SFC) for x, d, h in cut(P,II,300)]
    [(tb.n(IV+x, 2.6, p, 104, sw=SFC)) for x, p in ((0,'D3'),(6,'A2'),(12,'D#3'),(18,'A#2'),(24,'D3'),(33,'C#3'),(36,'E3'),(39,'G3'))]
    og = t.track('organ', 'organ_loud', lv=-24, sends={'cathedral': -8}, dyn=8, expr=arc, eqs=[('high',4500,-3,.7)]); [og.line(tie(x, 6), vel=90, glide=False, ov=.02, fade=.02, skip=.02) for x in lead(P, [('C2','F3'),('A2','D4'),('F3','Bb4')])[1:]]
    co = t.track('choir', lv=-19, sends={'cathedral': -6, 'nave': -9}, dyn=7, expr=arc)
    for x in (0,12,24): stab(co, x, 1.3, 'D3 A3 D4', vel=104); stab(co, x+3, 1.0, 'D#3 A#3 D#4' , vel=100); stab(co, x+4.5, 1.2, 'D3 A3 D4', vel=100)
    for T, x in ((INV, II), (T3, III), (T5, V_), (T6, VI)): co.choir(T, x, 'a', 104, n=6, att=.07, rel=.35)
    co.choir(INV, II, 'a', 98, tr=-12, n=5, att=.07, rel=.35); co.choir(T5, V_, 'a', 100, tr=-12, n=5, att=.07, rel=.35)
    for x in lead([p for p in P if III <= p[0] < IV or V_ <= p[0] < VII], [('F2','F3'),('A2','E4'),('E3','Bb4')]): co.choir(tie(x, 6), vowel='o', vowel2='a', vel=96, n=3, att=.08, rel=.4)
    for x, c_ in ((0,'D3 A3 D4'),(6,'D3 A3 F4'),(12,'D#3 A#3 D#4'),(18,'D#3 A#3 G4'),(24,'D3 A#3 G4'),(28.5,'D3 A#3 D4'),(33,'C#3 A3 E4'),(37.5,'E3 A3 C#4')): stab(co, IV+x, 1.6, c_, vel=100)
    return pc
if __name__ == '__main__': finish(make(), ONLY or None)
