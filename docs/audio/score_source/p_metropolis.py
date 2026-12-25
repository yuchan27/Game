from kit import *
P = prog('Fm:16 Eb:4 Db:4 Fm/C:4 C5:4 | Fm:8 Bbm:4 Eb:4 Ab:4 Db:4 Bbm/Db:4 Csus4:4 | Dbmaj7:8 Eb:4 Cm:4 Fm:4 Bbm7:4 Gm7b5:4 C5:4 | Ab:4 Eb/G:4 Fm:4 Db:4 Bbm:4 Fm/C:4 F5:8')
sc = 'F G Ab Bb C Db Eb'
def make():
    pc = Piece('metropolis', 134, 128, tempo=[(0,.97),(14,1),(30,.95),(33,1.01),(62,.96),(66,1.03),(93,.95),(97,1.0),(118,.95),(127,.93)], key='F aeolian'); r = rng('met')
    s = pc.stem('metropolis_explore', -20); cs = {'cathedral': -1}
    mo = s.track('choir_chant', lv=-23.5, pan=-.1, sends=cs, dry=-3, dyn=11, expr=[(0,.35),(8,.75),(15,.5),(22,.8),(31,.3),(94,.4),(106,.7),(124,.2)])       # unison men, plainchant rhythm
    mo.choir('F3:1 G3:1 G#3:2 G3:1 F3:1 D#3:2 | F3:1 G#3:1 A#3:1.5 G#3:.5 G3:1 F3:3 | G3:1 A#3:1 D#3:2 F3:1 G#3:1 G3:.5 F3:1.5 | G#3:1 G3:1 F3:2 G3:4', 0, 'o', 70, n=6, att=.16, rel=.5, vib=.5, scoop=.5, spread=.5)
    mo.choir('r:4 C3:1 D#3:1 G3:2 | F3:1 G3:1 G#3:2 G#3:1 G3:.5 F3:2.5 | F3:1.5 D#3:.5 C#3:2 C3:4 | F3:7.5', 96, 'o', 62, n=6, att=.16, rel=.6, vib=.5, scoop=.5, spread=.5)
    og_ = s.track('choir_organum', lv=-29, pan=.15, sends=cs, dyn=11, expr=[(8,.3),(20,.7),(31,.3)]); og_.choir('C3:1 D#3:1 F3:1.5 D#3:.5 D3:1 C3:3 | D#3:1 F3:1 A#2:2 C#3:1 F3:1 D#3:.5 C#3:1.5 | D#3:1 D3:1 C3:2 D3:4', 8, 'o', 60, n=4, att=.16, rel=.5, vib=.4, spread=.5)
    ch = s.track('choir', lv=-22, sends=cs, dry=-2, dyn=13, bright=(1900,15000), expr=[(31,.35),(40,.6),(54,.75),(62,.4),(68,.7),(84,1.),(94,.5),(98,.65),(110,.75),(122,.35)])
    lines = lead(cut(P,32,120), [('Eb2','F3'),('C3','F4'),('F3','C5'),('C5','G5')], sop={0:'C5',1:'C#5',2:'D#5',3:'C5',4:'F5',5:'F5',6:'F5',7:'F5',8:'G5',9:'G5',10:'F5',11:'F5',12:'F5',13:'C5',14:'C5',15:'D#5',16:'C5',17:'C#5',18:'C#5',19:'C5'})
    for v in lines[:3]: ch.choir(flow(v, sc, r, .75, .6), vowel='o', vowel2='a', vel=70, n=4, att=.4, rel=.9)
    so = s.track('choir_soprano', lv=-22.5, pan=-.15, sends=cs, dry=-2, dyn=13, bright=(2200,16000), expr=[(31,.3),(42,.6),(58,.8),(63,.4),(70,.75),(84,1.),(94,.4),(100,.6),(112,.7),(122,.25)])
    so.choir('r:1 C5:3 G#4:1 G4:1 F4:2 | A#4:1 C#5:2 F5:1 | D#5:3 C#5:1 | C5:3 G#4:1 | C#5:2 F5:1 D#5:1 | C#5:2 A#4:2 | C5:1.5 A#4:.5 G4:2 | r:1 C5:1 F5:4 D#5:2 | G5:3 F5:1 | D#5:2 C5:2 | F5:2 G#5:2 | G5:1 F5:2 C#5:1 | A#4:2 C#5:2 | C5:4 | r:1 D#5:2 C5:1 | A#4:3 G4:1 | G#4:2 C5:2 | F5:3 D#5:1 | C#5:2 A#4:2 | C5:2 G#4:2 | F4:7', 32, 'o', 74, vowel2='a', n=5, att=.22, rel=.7)
    be = bell(s, lv=-31, shift=-12, send=0, pan=.3); [be.n(b, 8, p, v) for b, p, v in ((0,'F3',66),(16,'F3',50),(32,'C4',62),(64,'F3',72),(95.5,'C4',50),(112,'F3',58),(121,'F3',44))]
    b2 = s.track('bells_far', Inst('tubular2', 0), lv=-37, pan=-.5, sends={'cathedral': 0}, dry=-8); b2.play('r:13 C5:1 G#4:1 G4:9 r:36 F5:1 C5:1 C#5:1 G#4:9 r:18 G4:1 C5:1 F4:8 r:19 G#4:1 G4:1 F4:8', 0, 50)
    og = s.track('organ', 'organ_quiet', lv=-29, sends={'cathedral': -3}, width=.9, dyn=10, expr=[(0,.1),(14,.4),(32,.5),(64,.8),(86,.9),(100,.5),(127,.15)]); V = lead(P, [('F2','F3'),('C3','F4'),('G3','C5')], ); [og.line(tie(v, 8), vel=64, glide=False, ov=.03, fade=.03, skip=.02) for v in V]
    pe = s.track('pedal', 'organ_ped', lv=-29, sends={'cathedral': -3}, dyn=9, expr=[(0,.8),(30,.4),(64,.8),(90,.9),(127,.6)]); pe.line([(b, d, [p[0]-12 if p[0] >= 48 else p[0]], x) for b, d, p, x in tie(V[0], 16)], vel=60, glide=False, ov=.03, fade=.04, skip=.02)
    ce = s.track('cello', CELLO(), lv=-24.5, pan=.3, width=.5, sends={'cathedral': -5}, dyn=14, expr=[(47,.2),(58,.7),(64,.5),(74,.9),(90,.6),(104,.8),(126,.2)], eqs=[('hp',75,0,1),('high',2200,4,.7)]); ce.line('C4:3 A#3:1 | G#3:3 F3:1 | A#3:2 C#4:2 | C4:3 G3:1 | F3:3 G#3:1 C4:3 A#3:1 | A#3:2 G3:2 | D#4:3 C4:1 | G#3:3 G3:1 | F3:2 G#3:2 | A#3:4 | G3:3 r:1 | G#3:2 C4:2 | A#3:2 G3:2 | F3:3 G3:1 | G#3:3 F3:1 | F3:2 C#3:2 | C3:4 | F3:6', 48, 58, ov=.12)
    S = strings(s, -31, [(30,.05),(50,.4),(64,.55),(86,.9),(96,.5),(120,.1)], send=-4, parts='cbs celli vlas'); W = lead(P, [('C#2','F3'),('Ab2','C4'),('F3','C5')]); pad(S, [tie(W[0], 8), W[1], W[2]], 56)
    s.bed(windbed(pc, r, 150, 900), -23, {'cathedral': -8}); s.bed(synth.drone(pc.L, 43.65, r, 12, 1.3, .2)*bend(pc, [(0,.9),(40,.5),(90,.6),(120,.9)]), -23, {'cathedral': -8})
    # ============ combat
    c = pc.stem('metropolis_combat', -17); sp = {'nave': -8, 'cathedral': -16}; arc = [(0,.55),(28,.8),(32,.7),(60,.92),(64,.85),(86,1.),(95,.9),(97,.65),(114,.95),(127,.6)]
    a = c.track('celli', 'celli_spic', lv=-20, pan=.3, sends=sp, expr=arc, dyn=8, bright=(3000,15000)); b_ = c.track('basses', 'cbs_spic', lv=-21, pan=.38, sends=sp, expr=arc, dyn=8, bright=(2500,14000)); v_ = c.track('violas', 'vlas_spic', lv=-22.5, pan=-.05, sends=sp, expr=arc, dyn=8, bright=(3000,15000)); n_ = c.track('violins', 'vlns_spic', lv=-23, pan=-.38, sends=sp, expr=arc, dyn=8, bright=(3000,15000))
    ostp(a, cut(P,0,32), '0! . 0 . 1 . 0 . 0! . 0 . 2 . 1 .', .25, 'C2', 84); ostp(b_, cut(P,0,32), '0! . . . 0 . . . 0! . . . 0 . 0 .', .25, 'E1', 90); ostp(v_, cut(P,16,32), '2! . 1 2 . 1 2! . 3 . 2 1 . 2 1 .', .25, 'F3', 80)
    ostp(a, cut(P,32,64), '0! 0 1 0 2! 0 1 0 0! 0 1 2 3! 2 1 0', .25, 'C2', 88); ostp(b_, cut(P,32,64), '0! . 0 . 0! . 0 . 0! . 0 . 0! . . 0', .25, 'E1', 92); ostp(v_, cut(P,32,64), '. 2 . 3 . 2 . 4 . 3 . 2 . 3 . 1', .25, 'F3', 80)
    ostp(a, cut(P,64,96), '0! . 0 0 2! . 0 0 1! . 0 0 3! 2 1 0', .25, 'C2', 92); ostp(b_, cut(P,64,96), '0! . 0 0 0! . 0 0 0! . 0 0 0! . 0 .', .25, 'E1', 94); ostp(n_, cut(P,64,96), '4! 3 2 3 5! 3 2 3 4! 3 2 3 6! 5 4 3', .25, 'F3', 84); ostp(v_, cut(P,64,96), '1! 2 3 2 1! 2 4 2 1! 2 3 2 4! 3 2 1', .25, 'F3', 80)
    ostp(a, cut(P,96,128), '0! . . 0 . . 0! . . 0 . . 1! . 0 .', .25, 'C2', 86); ostp(b_, cut(P,96,128), '0! . . . . . 0! . . . . . 0! . . .', .25, 'E1', 90); ostp(n_, cut(P,104,120), '2! . . 3 . . 4! . . 3 . . 5! . 4 .', .25, 'F3', 80)
    ti = c.track('timp', 'timp', lv=-22, pan=.1, sends={'nave': -5}); ro = c.track('rope', None, lv=-25, sends={'nave': -6}, pan=-.2); k = c.track('frame', None, lv=-20, sends={'nave': -7}); g = c.track('big', None, lv=-21, sends={'cathedral': -7})
    for b, d, h in P:
        bass = 36+(chord(h)[1]) % 12; bass += 12 if bass < 40 else 0
        for q in np.arange(0, d, 4): ti.n(b+q, 1, bass, 96 if b % 32 == 0 else 84); ti.n(b+q+1.5, .5, bass, 60); (ti.n(b+q+3, .5, bass, 74), ti.n(b+q+3.5, .5, bass, 82)) if r.random() < .5 else None
    drum(ro,'rope','6.34 5.34 6.34 5464',0,rep=8,fill='6.34 5.34 6666 7788'); drum(ro,'rope','6.34 5.34 6.45 6.56',32,rep=16,fill='6666 6677 7788 8999'); drum(ro,'rope','5... ..4. 5... 4.44',96,rep=8,fill='5.4. 5.55 5566 6677')
    drum(k,'frame','7... ..5. ..6. ....',0,rep=8); drum(k,'frame','8... ..6. .57. ..5.',32,rep=8,fill='8... ..6. 7.77 7788'); drum(k,'frame','9..5 ..7. 5.8. 5.66',64,rep=8,fill='9..5 ..7. 7788 8899'); drum(k,'frame','8..5 ..6. ..5. ....',96,rep=8,fill='8..5 ..6. 6.6. 7778')
    for b0 in (0,16,32,48,64,72,80,88,96,112): g.hit(BD2('ff' if b0 >= 64 else 'f'), b0, -1)
    g.hit(CYM('cresc_4s'), 59.9, -9); g.hit(GONG('f'), 64, -8); g.hit(CYM('cresc_2s'), 30, -11)
    og = c.track('organ_loud', 'organ_loud', lv=-23.5, sends={'cathedral': -7}, dyn=10, expr=arc, eqs=[('high',4500,-3,.7)]); W = lead(P, [('C#2','F3'),('Ab2','C4'),('F3','C5')]); [og.line(tie(v, 4), vel=90, glide=False, ov=.02, fade=.02, skip=.02) for v in W[1:]]; op = c.track('organ_pedL', 'organ_pedL', lv=-25, sends={'cathedral': -7}); op.line(tie(W[0], 4), vel=90, glide=False, ov=.02, fade=.02, skip=.02)
    co = c.track('choir', lv=-19.5, sends={'cathedral': -4, 'nave': -10}, dyn=8, expr=arc)
    for b0, t in ((0,'F3 C4 F4'),(1.5,'F3 C4 G4'),(3,'F3 C4 G#4'),(8,'F3 C4 F4'),(9.5,'F3 C4 G4'),(11,'G#3 C4 F4'),(16,'G3 A#3 D#4'),(17.5,'G3 A#3 F4'),(20,'G#3 C#4 F4'),(21.5,'G#3 C#4 G#4'),(24,'G#3 C4 F4'),(25.5,'G#3 C4 G4'),(28,'G3 C4 G4')): stab(co, b0, 1.2, t, vel=98)
    Q = cut(P,32,96); W = lead(Q, [('Eb2','F3'),('C3','F4'),('F3','C5'),('C5','G#5')], sop={0:'C5',4:'F5',7:'F5',8:'G5',11:'F5',12:'F5'})
    for i, v in enumerate(W): co.choir(tie(v, 4), vowel='o', vowel2='a', vel=100, n=4, att=.08, rel=.4)
    for b0, t in ((96,'G#3 C4 D#4'),(100,'A#3 D#4 G4'),(104,'G#3 C4 F4'),(108,'G#3 C#4 F4'),(112,'A#3 C#4 F4'),(116,'G#3 C4 F4'),(120,'F3 C4 F4'),(122.5,'F3 C4 F4')): stab(co, b0, 2.2, t, vel=94)
    br = {'nave': -6, 'cathedral': -12}; hn = c.track('horns', 'horn', lv=-22, pan=-.25, sends=br); tb = c.track('tbn', 'tbn', lv=-22.5, pan=.25, sends=br); tp = c.track('trumpet', 'trumpet', lv=-27, pan=-.1, sends=br, eqs=[('high',4000,-3,.7)])
    hn.line('F4:3 G4:1 G#4:3 G4:1 | F4:4 | G4:4 | G#4:3 D#4:1 | F4:4 | C#4:2 A#3:2 | F4:3.5 r:.5 | F4:3 G#4:1 G#4:2 F4:2 | G4:4 | G4:2 D#4:2 | F4:4 | G#4:3 F4:1 | F4:2 A#4:2 | G4:3.5', 32, 100, glide=False, ov=.02); tb.line(tie([(b, d, [p[0]], x) for b, d, p, x in lead(cut(P,64,96), [('F2','F3'),('Ab2','C4')])[1]], 4), vel=98, glide=False, ov=.02); tp.line('r:1 C5:1 F5:4 D#5:2 | G5:3 F5:1 | D#5:2 C5:2 | F5:4 | F5:3 C#5:1 | C#5:4 | C5:3.5', 64, 100, glide=False, ov=.02)
    cb = bell(c, lv=-29, shift=-12, send=-2); [cb.n(b, 6, 'F3', 84) for b in (0,32,64,96)]
    return pc
if __name__ == '__main__': finish(make(), ONLY or None)
