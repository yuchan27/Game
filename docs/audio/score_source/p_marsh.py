from kit import *
P = prog('Em:10 Fmaj7/E:10 Em:5 Dm:5 Am:5 Em:5 | Cmaj7:10 Bbmaj7:10 Am:5 Fmaj7:5 Em:10 | Dm:10 Bb:5 Am:5 Fmaj7:10 Em:10 | Fmaj7/E:10 Em:10 E5:10')
BELL = [(0,64),(17,48),(30,56),(47,60),(62.5,44),(80,66),(97,50),(110,58),(133,52)]
sc = 'E F G A B C D'; WOW = [(13,3,0),(9,11,.3),(4,29,.6)]
def make():
    pc = Piece('marsh', 125, 150, tempo=[(0,1),(38,.98),(42,1.0),(79,.975),(83,1.0),(118,.98),(149,.98)], key='E phrygian, 5/4, drifting pitch', space='cavern'); r = rng('marsh')
    s = pc.stem('marsh_explore', -20, wow=WOW)
    be = s.track('drowned_bell', Inst('tubular', -19), lv=-23, pan=-.1, width=.6, sends={'cavern': 0, 'cathedral': -6}, eqs=[('lp',1500,0,1),('peak',180,3,1)], det=14)
    for b, v in BELL: be.n(b, 9, M('E3') if v > 50 else M('B2'), v+20, cents=r.normal(-22, 14))
    b2 = s.track('bell_ghost', Inst('tubular2', -12), lv=-34, pan=.5, sends={'cavern': 0}, eqs=[('lp',2600,0,1)], det=20)
    for b, v in BELL[1::2]: b2.n(b+1.5, 7, 'E4', 50, cents=35)
    ex = [(0,.2),(12,.5),(22,.3),(34,.45),(42,.4),(58,.8),(70,.45),(82,.4),(96,.75),(106,.9),(120,.3),(149,.15)]
    S = strings(s, -29, ex, send=-5, det=9) if False else strings(s, -29, ex, send=-5); V = lead(P, [('E1','E3'),('B2','D4'),('F3','C4'),('A3','E5')]); pad(S, [tie(V[0], 10)]+[flow(v, sc, r, .7, .4) for v in V[1:]], 58, ov=.35, fade=.35)
    cl = s.track('clarinet', 'clarinet', lv=-22.5, pan=-.25, sends={'cavern': -3}, dyn=13, det=10, expr=[(4,.2),(8,.65),(18,.4),(27,.7),(38,.3),(84,.3),(92,.8),(104,.6),(112,.2)])
    cl.line('r:5 | E4:3 F4:1 E4:1 | C4:2 A3:3 | r:3 A3:2 | B3:3 G3:2 | A3:3 F3:2 | E4:2 C4:1 A3:2 | B3:4 r:1', 0, 52, glide=False, ov=.06); cl.line('F4:3 E4:1 D4:1 | A3:3 D4:2 | D4:2 F4:2 E4:1 | C4:3 A3:2 | A3:1 C4:1 E4:3 | D4:2 C4:3 | B3:5', 80, 56, glide=False, ov=.06)
    vi = s.track('viola_solo', Inst('violin', -9, vib=(9,4.2,1.0)), lv=-23.5, pan=.2, width=.5, sends={'cavern': -3}, dyn=14, expr=[(38,.15),(46,.7),(55,.9),(64,.6),(74,.75),(80,.2),(116,.2),(124,.6),(136,.4),(146,.1)], eqs=[('hp',100,0,1),('high',3000,-2,.7)]); vi.line('r:2 E4:3 | G4:3 E4:2 | D4:3 F4:2 | E4:2 D4:1 A#3:2 | C4:3 A3:2 | A3:2 C4:1 E4:2 | D4:2 B3:3 | r:5', 40, 60, ov=.14); vi.line('F4:3 E4:2 | A3:4 r:1 | B3:3 G3:2 | E3:5', 120, 54, ov=.14)
    vb = s.track('vibes', 'vibes_bow', lv=-31, pan=.4, sends={'cavern': -1}, det=12); vb.play('r:12 E5:5 D5:4 B4:5 r:22 G4:6 r:5 A4:6 r:15 E5:4 D5:4 A4:6 r:12 C5:6 r:18 E5:4 D5:3 B4:9', 0, 56)
    ch = s.track('choir', lv=-29, sends={'cavern': -1}, dyn=12, bright=(900,7000), expr=[(0,.2),(14,.8),(22,.3),(50,.9),(62,.3),(100,.9),(112,.3),(125,.6),(145,.2)]); ch.choir('(E3,F3):9 r:1 (E3,B3):8 r:22 (A#2,F3,A3):9 r:41 (F3,A3,E4):9 r:1 (E3,G3):9 r:1 (E3,F3):9', 10, 'm', 54, vowel2='u', n=4, att=1.6, rel=2.0)
    dt = s.track('zither', Inst('dantranh', -5), lv=-29, pan=-.45, sends={'cavern': -4}, det=16, echo=[(1.5,-8,.5),(3,-15,-.5)]); dt.play('r:7 E3:1.5 F3:6.5 | r:12 B3:.5 A3:.5 E3:9 | r:8 E3:1 G3:1 B3:5 | r:13 F3:.5 A3:.5 E3:7 | r:10 D3:1 A3:.5 F3:8.5 r:14 | E3:1 F3:1 B3:10', 0, 62)
    d = s.track('drum', None, lv=-31, sends={'cavern': -1}); [d.hit(BD2('mp1'), b, -8) for b, _ in BELL[::2]]; d.hit(BRK('BrakeDrum1_Bowed_rr2'), 24, -6, -7); d.hit(BRK('BrakeDrum2_Bowed_rr1'), 66, -7, -10); d.hit(CYM('bow_20'), 115, -9, -5); d.hit(BRK('BrakeDrum1_Bowed_rr2'), 140, -10, -12)
    w = s.track('water', None, lv=-34, sends={'well': -5, 'cavern': -5}); drips(w, r, 60, 0, 150, -24, -8)
    s.bed(synth.drone(pc.L, 41.2, r, 12, 1.2, .3)*bend(pc, [(0,.9),(50,.6),(80,.9),(110,.5)]), -20, {'cavern': -8})
    # ============ combat 5/4: 3+3+2+2
    c = pc.stem('marsh_combat', -17, wow=WOW); sp = {'nave': -8, 'cavern': -14}; arc = [(0,.6),(19,.75),(38,.9),(40,.65),(58,.95),(70,.75),(80,1.),(100,.95),(118,1.),(121,.55),(140,.85),(149,.6)]
    a = c.track('celli', 'celli_spic', lv=-20, pan=.3, sends=sp, expr=arc, dyn=8, bright=(3000,15000)); b_ = c.track('basses', 'cbs_spic', lv=-21, pan=.38, sends=sp, expr=arc, dyn=8, bright=(2500,14000)); v_ = c.track('violas', 'vlas_spic', lv=-23.5, pan=-.15, sends=sp, expr=arc, dyn=8, bright=(3000,15000))
    ostp(a, cut(P,0,40), '0! . . 0 h . 0! . 1 .', .5, 'E2', 82); ostp(b_, cut(P,0,40), '0! . . 0! . . 0! . 0 .', .5, 'E1', 88); ostp(a, cut(P,40,80), '0! 0 1 0! 0 2 1! 0 h! 0', .5, 'E2', 88); ostp(b_, cut(P,40,80), '0! . . 0! . . 0! . l .', .5, 'E1', 90); ostp(v_, cut(P,50,80), '2 . 3! . 2 . 3! . 4 3', .5, 'E3', 82)
    ostp(a, cut(P,80,120), '0! 0 0 1! 0 0 2! 0 1! h', .5, 'E2', 94); ostp(b_, cut(P,80,120), '0! 0 . 0! 0 . 0! . 0! .', .5, 'E1', 94); ostp(v_, cut(P,80,120), '2! 1 2 3! 2 1 2! 1 3! 1 2 1 4! 2 1 2 3! 2 1 2', .25, 'E3', 82)
    ostp(a, cut(P,120,150), '0! . . . . . 0 . h .', .5, 'E2', 86); ostp(b_, cut(P,125,150), '0! . . 0 . . 0! . . .', .5, 'E1', 90); ostp(v_, cut(P,130,150), '. 0 1! . 0 2! . 1 0! .', .5, 'E3', 80)
    k = c.track('frame', None, lv=-19, sends={'nave': -8}, pan=-.1); l = c.track('log', None, lv=-22, sends={'nave': -7, 'cavern': -12}, pan=.35); g = c.track('big', None, lv=-20, sends={'nave': -5})
    A1, A2 = '8... ..7. ...6 ..5. 4...', '8..4 ..7. 5..7 ..7. 5.45'
    drum(k,'frame',A1,0,rep=8,fill='8... ..7. 6..6 ..77 7678'); drum(l,'log','..5. 6... 5.6. 4... 7.5.',10,rep=6,pitch=-3); drum(g,'bass','8... .... .... ..6. ....',0,rep=8)
    drum(k,'frame',A2,40,rep=8,fill='8..4 ..7. 7.7. 7.77 8899'); drum(l,'log','..5. 6.4. 5.6. 4.6. 7.55',40,rep=8,pitch=-3); drum(g,'bass','8... .... 7... ..7. ....',40,rep=8)
    drum(k,'frame','9..5 5.8. 5.58 ..8. 6.56',80,rep=8,fill='9..5 5.8. 7.78 7888 8999'); drum(l,'logH','7.5. 6.45 7.5. 6.5. 7.75',80,rep=8,pitch=-4); drum(g,'big','9... .... 7... ..7. ....',80,rep=8)
    drum(k,'mute','7... ..5. ...5 .... 4...',120,rep=6,fill='7... ..5. 5..5 6.6. 7777'); drum(l,'log','..4. .... 5... .... 5.4.',120,rep=6,pitch=-5); drum(g,'bass','8... .... .... .... ....',120,rep=6)
    g.hit(CYM('cresc_4s'), 75.4, -8, -3); g.hit(GONG('mf'), 80, -6, -4); g.hit(CYM('cresc_2s'), 37.7, -10, -3)
    bt = {'nave': -6, 'cavern': -9}; tb = c.track('tbn', 'tbn', lv=-22, pan=.22, sends=bt, det=10); tu = c.track('tuba', 'tuba', lv=-25, pan=.1, sends=bt); hn = c.track('horns', 'horn', lv=-21, pan=-.25, sends=bt, det=10)
    for b, d, p, v in ((10,5,'F3',88),(15,4.5,'E3',84),(30,4.5,'A2',92),(35,4.5,'B2',94),(60,4.5,'A2',94),(65,4.5,'C3',98),(70,4,'B2',100),(75,4.5,'E3',104),(120,4.5,'F3',92),(125,4.5,'E3',90),(130,9,'B2',90),(140,9,'E3',94)): tb.n(b, d, p, v, sw=SFC); tu.n(b, d, M(p)-12, v-8, sw=SFC)
    hn.line('G4:3 E4:2 | D4:3 E4:2 | F4:3 D4:2 | A3:3 A#3:2', 40, 94, glide=False, ov=.03); hn.line('F4:3 E4:1 D4:1 | A4:5 | D4:2 F4:3 | E4:3 C4:2 | A4:3 C5:2 | A4:2 F4:3 | E4:3 G4:2 | B4:4.6', 80, 104, glide=False, ov=.03); tb.line('D3:3 E3:2 | F3:3 A3:2 | A#3:3 F3:2 | E3:3 A3:2 | F3:5 | A3:2 C4:3 | B3:3 G3:2 | E3:4.6', 80, 98, glide=False, ov=.03)
    ch = c.track('choir', lv=-21.5, sends={'cavern': -5, 'nave': -9}); 
    for b, t in ((20,'G3 B3 E4'),(23,'G3 B3 E4'),(25,'A3 D4 F4'),(28,'A3 D4 F4'),(50,'A3 D4 F4'),(53,'A3 D4 F4'),(56,'A#3 D4 F4'),(70,'G3 B3 E4'),(73,'G3 B3 E4'),(75,'B3 E4 G4')): stab(ch, b, 1.6, t, vel=94)
    satb(ch, cut(P,80,120), vowel='u', vowel2='a', vel=98, n=4, att=.15, rel=.5, sop={0:'A4',1:'A#4',2:'C5',3:'C5',4:'B4'}); ch.choir('(E3,F3,B3):9 r:1 (E3,G3,B3):8', 120, 'm', 84, vowel2='a', n=4, att=.8, rel=.8)
    tr = strings(c, -24, [(0,.2),(9,.6),(19,.9),(21,.3),(45,.5),(59,1.),(61,.4),(82,.7),(119,1.),(122,.3),(148,.7)], sfx='_trem', parts='vlas vlns', dyn=14); W = lead(P, [('E2','E3'),('C3','E4'),('G3','B4'),('C4','G5')]); tr['vlas'].line(W[2], vel=90, glide=False, ov=.12, fade=.12); tr['vlns'].line(W[3], vel=90, glide=False, ov=.12, fade=.12)
    cb = c.track('bell', Inst('tubular', -19), lv=-25, sends={'cavern': -1}, det=12); [cb.n(b, 6, 'E3', v+25) for b, v in BELL]
    return pc
if __name__ == '__main__': finish(make(), sys.argv[1:] or None)
