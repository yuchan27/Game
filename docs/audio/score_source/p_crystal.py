from kit import *
P = prog('Cm:8 Abmaj7:8 Fm9:8 Gm:8 | Ebmaj7:8 Bb/D:4 Cm:4 Abmaj7:8 Dm7b5:4 Gsus4:4 | Fm9:8 Cm/Eb:8 Dbmaj7:8 Abmaj7/C:8 | Fm:4 Gm:4 Abmaj7:8 Csus2:8 C5:8')
sc = 'C D Eb F G Ab Bb'
def make():
    pc = Piece('crystal', 120, 128, tempo=[(0,1),(30,.985),(34,1.0),(63,.98),(67,1.01),(95,.98),(99,1.0),(126,.98)], key='C aeolian (lydian colouring)', space='glass'); r = rng('crys')
    s = pc.stem('crystal_explore', -20.5); EC = [(1.5,-7,.7),(3,-12,-.7),(4.5,-17,.5),(6,-22,-.5)]
    gl = s.track('glass', 'glasses', lv=-25, width=1.3, sends={'glass': -4}, dyn=12, expr=[(0,.4),(14,.8),(30,.4),(40,.9),(62,.4),(80,.9),(96,.4),(110,.7),(127,.3)], eqs=[('high',6000,2,.7)])
    gl.play('(G5,D6):8 (C6,D#6):8 (G5,C6):8 D6:8 | (G5,D#6):8 F5:4 D#6:4 (C6,G5):8 (F5,C6):4 D6:4 | (G5,C6):8 D#6:8 (F5,C6):8 G5:8 | C6:4 D6:4 (C6,D#6):8 (D6,G5):8 (G5,C6):7', 0, 58)
    ch = s.track('chimes', 'chimes', lv=-23, pan=-.3, sends={'glass': -3}, echo=EC, hum=.02)
    ch.play('r:3 G4:1.5 D5:1.5 C5:2 | r:1 G4:1 D#5:3 C5:3 | r:4 A#4:1 G#4:1 G4:2 | r:2 D5:2 A#4:4 | r:3 G5:1.5 D5:1.5 A#4:2 | r:2 F5:2 r:1 D#5:3 | r:2 C5:1 D#5:1 G5:4 | r:2 G#5:1 F5:1 D5:1 C5:3', 0, 62)
    ch.play('r:3 G5:1.5 F5:1.5 C5:2 | r:2 D#5:1 D5:1 C5:4 | r:2 F5:2 G#5:1 F5:3 | r:3 G5:1 D#5:4 | r:2 C5:1 G#4:1 r:1 D5:1 A#4:2 | r:2 C5:1 G4:1 D#5:4 | r:3 D5:1 C5:1 A4:0.01 G4:2.99 | r:8', 64, 64)
    vb = s.track('vibes', 'vibes_bow', lv=-30, pan=.35, sends={'glass': -2}); vb.play('(C4,G4):8 (D#4,C5):8 (G#3,F4):8 (A#3,D5):8 | (G4,A#4):8 D4:4 D#4:4 (C4,G4):8 F4:4 G4:4 | (G#4,C5):8 (D#4,G4):8 (F4,G#4):8 (D#4,C5):8 | G#4:4 G4:4 (C4,D#4):8 (D4,G4):8 (C4,G4):8', 0, 54)
    vl = s.track('violin_hi', Inst('violin', 0), lv=-24.5, pan=.15, width=.5, sends={'glass': -2, 'cathedral': -8}, dyn=15, expr=[(16,.1),(22,.6),(30,.3),(36,.7),(46,.9),(60,.35),(68,.5),(82,1.),(94,.4),(104,.6),(118,.15)], eqs=[('high',3500,-3,.7),('hp',200,0,1)])
    vl.line('G5:6 F5:2 | D5:3 D#5:1 A#4:4 | A#4:4 D#5:3 D5:1 | D5:4 C5:4 | D#5:5 D5:1 C5:2 | C5:3 F5:1 G5:4', 16, 50, glide=False, ov=.12, fade=.12); vl.line('G5:5 G#5:1 F5:2 | G5:6 D#5:2 | F5:5 G#5:3 | G5:4 D#5:3.5', 64, 54, glide=False, ov=.12, fade=.12); vl.line('C6:4 A#5:4 | G5:6 D#5:2 | D5:8', 96, 48, glide=False, ov=.12, fade=.12)
    ex = [(0,.1),(16,.35),(30,.2),(44,.6),(60,.3),(76,.75),(94,.5),(108,.4),(126,.1)]; S = strings(s, -29.5, ex, send=-5, space='cathedral'); V = lead(P, [('C#2','F3'),('G2','D4'),('Eb3','Bb4'),('Bb3','F5')]); pad(S, [tie(V[0], 8)]+[flow(v, sc, r, .6, .4) for v in V[1:]], 55, ov=.3, fade=.3)
    ha = s.track('harp', 'harp', lv=-29, pan=-.45, sends={'glass': -3}, echo=[(.75,-8,.6),(1.5,-14,-.6)]); arp(ha, cut(P,32,64), [0,None,3,5,None,7,8,None], 'C2', 'C6', 52, .5, let=4, skip=.25); arp(ha, cut(P,64,96), [0,3,None,6,8,None,9,7], 'C2', 'G6', 60, .5, let=4, skip=.15)
    co = s.track('choir', lv=-28, sends={'glass': -1}, dyn=13, bright=(1500,14000), expr=[(30,.1),(46,.6),(60,.3),(80,.9),(96,.3),(112,.6),(127,.1)]); co.choir('(D#5,G5):8 (D5,F5):4 (C5,D#5):4 (C5,G5):8 (C5,F5):4 (C5,D5):4 | (C5,G5):8 (C5,D#5):8 (C5,F5):8 (C5,G5):8 | (C5,F5):4 (A#4,D5):4 (C5,D#5):8 (C5,D5):8', 32, 'u', 58, n=4, att=1.2, rel=1.6, breath=2.5)
    w = s.track('whispers', None, lv=-36, sends={'glass': -2}); [w.put(synth.whisper(r, r.uniform(2.5,5), 2), pc.sec(b), db(r.uniform(-6,0))) for b in (5,21,37,50,60,75,88,103,118)]
    d = s.track('fx', None, lv=-32, sends={'glass': 0}, width=1.2)
    for b, f, g, p_ in ((0,CYM('bow_13'),-6,3),(15,ID+'Bell Tree/x',0,0),(30,MS+'Misc 1/glass_break3.wav',-13,-5),(47,CYM('bow_7'),-8,5),(63.8,GONG('pp'),-8,4),(79,CYM('bow_20'),-7,2),(95.5,MS+'Misc 1/glass_break6.wav',-14,-7),(111,CYM('bow_17'),-8,0)):
        if os.path.exists(f): d.hit(f, b, g, p_)
    for i in range(16): d.put(synth.st(synth.metal(r, r.choice([1046.5,1174.7,1568,2093,2489]), 3.5, 7, .9, .5), r.uniform(-.9,.9)), pc.sec(r.uniform(0,128)), db(r.uniform(-24,-14)))
    s.bed(synth.drone(pc.L, 65.41, r, 12, 1.5, .25)*bend(pc, [(0,.8),(40,.4),(64,.7),(90,.4),(110,.8)]), -22, {'glass': -6}); s.bed(synth.drone(pc.L, 523.25, r, 5, 1.4, .8, .1), -38, {'glass': -2})
    # ============= combat: splintering sixteenths
    c = pc.stem('crystal_combat', -17, eqs=(('peak',300,-1.5,.8),('high',5200,2.5,.6))); sp = {'nave': -9, 'glass': -15}; arc = [(0,.55),(28,.8),(32,.65),(62,.9),(64,.8),(80,1.),(95,.9),(97,.6),(110,.85),(120,.7),(127,.55)]
    g1 = c.track('shards', 'chimes', lv=-25.5, pan=-.35, sends={'glass': -7}, expr=arc, dyn=8, bright=None); g2 = c.track('shards2', Inst('psalt_pluck', 0), lv=-26, pan=.4, sends={'glass': -7}, expr=arc, dyn=8, bright=None)
    pats = [('4 . 2 . 3 . . 2 . 4 . 3 . 2 . .','. . 5 . . 4 . . . 5 . . 4 . 3 .',0,32),('2 3 4 . 2 3 5 . 2 3 4 . 5 4 3 .','. 5 . 4 . 5 . 6 . 5 . 4 . 3 . 4',32,64),('4 2 3 5 . 2 3 6 4 2 3 5 . 6 5 3','5 . 4 6 . 5 4 . 7 . 5 4 6 . 5 4',64,96),('. . 4 . . 3 . . 5 . . 3 . 2 . .','. 4 . . 5 . . . 4 . . 5 . . 3 .',96,128)]
    for p, q, a0, b0 in pats: ostp(g1, cut(P,a0,b0), p, .25, 'C4', 80, 3); ostp(g2, cut(P,a0,b0), q, .25, 'C5', 78, 3)
    vi = c.track('violas', 'vlas_spic', lv=-22, pan=.12, sends=sp, expr=arc, dyn=8, bright=(3000,15000)); vn = c.track('violins', 'vlns_spic', lv=-23, pan=-.35, sends=sp, expr=arc, dyn=8, bright=(3000,15000)); ce = c.track('celli', 'celli_spic', lv=-20.5, pan=.3, sends=sp, expr=arc, dyn=8, bright=(3000,15000)); cb = c.track('basses', 'cbs_spic', lv=-21, pan=.4, sends=sp, expr=arc, dyn=8, bright=(2500,14000))
    ostp(ce, cut(P,0,32), '0! . . 0 . . 1! . . 0 . . 2! . 0 .', .25, 'C2', 86); ostp(cb, cut(P,0,32), '0! . . . . . 0 . . . . . 0! . . .', .25, 'E1', 88); ostp(vi, cut(P,16,32), '2 1 2 . 3! . 2 1 2 . 3! . 2 . 1 .', .25, 'C3', 78)
    ostp(ce, cut(P,32,64), '0! 0 . 0 1! . 0 . 0! 0 . 2 1! . 0 .', .25, 'C2', 88); ostp(cb, cut(P,32,64), '0! . . 0 . . 0! . . 0 . . 0! . 0 .', .25, 'E1', 90); ostp(vi, cut(P,32,64), '2! 1 2 3 1 2 3! 2 1 2 3! 2 1 3 2 1', .25, 'C3', 80)
    ostp(ce, cut(P,64,96), '0! 0 1 0 0! 0 2 0 0! 0 1 0 3! 2 1 0', .25, 'C2', 92); ostp(cb, cut(P,64,96), '0! . 0 . 0! . 0 . 0! . 0 . 0! . . 0', .25, 'E1', 92); ostp(vn, cut(P,64,96), '3! 2 1 2 4! 2 1 2 5! 3 2 3 4! 3 2 1', .25, 'G3', 84); ostp(vi, cut(P,64,96), '. 2 . 3 . 2 . 4 . 2 . 3 . 4 . 2', .25, 'C3', 80)
    ostp(ce, cut(P,96,128), '0! . . . . . 0 . . . 1! . . . 0 .', .25, 'C2', 84); ostp(vn, cut(P,104,128), '. . 3! 2 . . 4! 2 . . 3! 2 . 5! 3 2', .25, 'G3', 78); ostp(cb, cut(P,104,128), '0! . . . . . . . 0! . . 0 . . . .', .25, 'E1', 90)
    k = c.track('frame', None, lv=-20, sends={'nave': -8}); m = c.track('metal', None, lv=-25, sends={'glass': -5}, width=1.3); g = c.track('big', None, lv=-20.5, sends={'nave': -5})
    drum(k,'frameS','8..5 ..7. .5.. 7...',0,rep=8,fill='8..5 ..7. 7.77 6789'); drum(k,'frame','8.45 ..7. 4.6. 7.45',32,rep=8,fill='8.45 7.7. 7788 8899'); drum(k,'frame','9.56 4.8. 5.65 8.56',64,rep=8,fill='9.56 8.8. 7788 9999'); drum(k,'muteS','7... ..5. .4.. 6...',96,rep=8,fill='7..5 ..6. 6.66 5678')
    drum(g,'bass','8... .... ..6. ....',0,rep=8); drum(g,'bass','8... ..6. ..7. ....',32,rep=8); drum(g,'big','9... .... 7... ..6.',64,rep=8); drum(g,'bass','8... .... .... ....',96,rep=8)
    for b0, n in ((8,3),(24,5),(32,8),(44,2),(56,4),(64,8),(72,7),(80,6),(88,3),(112,5)): m.hit(MS+f'Misc 1/glass_break{n}.wav', b0, -6, -3)
    for b0 in np.arange(2,96,4): m.hit(MET([3,5,8,11,14][int(b0)//4 % 5]), b0+(.5 if b0 % 8 else 0), -11, 2)
    m.hit(CYM('cresc_4s'), 59.9, -8, 2); g.hit(GONG('mf'), 64, -7, 2)
    br = {'nave': -6, 'glass': -14}; hn = c.track('horns', 'horn', lv=-22, pan=-.25, sends=br); tb = c.track('tbn', 'tbn', lv=-23.5, pan=.25, sends=br)
    hn.line('G4:3 D#4:3 F4:2 | D4:4 C4:4 | C4:3 D#4:3 G4:2 | F4:4 G4:3.5', 32, 92, glide=False, ov=.03); hn.line('G#4:3 G4:3 F4:2 | G4:4 C5:4 | G#4:3 F4:3 C#4:2 | D#4:4 G4:3.6', 64, 104, glide=False, ov=.03); tb.line('F3:3 C3:3 G#3:2 | D#3:4 G3:4 | C#3:3 F3:3 G#3:2 | C4:4 G3:3.6', 64, 100, glide=False, ov=.03)
    for b0, d, p, v in ((16,3.5,'F2',86),(20,3.5,'G#2',88),(24,3.5,'G2',92),(28,3.5,'D3',96),(96,3.5,'F2',92),(100,3.5,'G2',92),(104,7,'G#2',94),(112,7,'C3',90)): tb.n(b0, d, p, v, sw=SFC)
    co = c.track('choir', lv=-21, sends={'glass': -6, 'nave': -8}); 
    for b0, t in ((8,'C5 D#5 G5'),(11,'C5 D#5 G5'),(24,'A#4 D5 G5'),(26.5,'A#4 D5 G5'),(29,'D5 G5 A#5'),(48,'C5 D#5 G#5'),(51,'C5 D#5 G5'),(56,'C5 D5 F5'),(60,'C5 D5 G5'),(104,'C5 D#5 G#5'),(107,'C5 D#5 G5'),(112,'C5 D5 G5')): stab(co, b0, 1.5, t, vel=92, n=4)
    satb(co, cut(P,64,96), vowel='o', vowel2='a', vel=98, n=4, att=.12, rel=.5, sop={0:'G5',1:'G5',2:'F5',3:'G5'}, rg=(('C3','F3'),('G3','F4'),('C4','C5'),('C5','G5')))
    wh = c.track('whispers', None, lv=-33, sends={'glass': -4}); [wh.put(synth.whisper(r, 3.5, 3), pc.sec(b0)) for b0 in (0,28,60,96,120)]
    return pc
if __name__ == '__main__': finish(make(), ONLY or None)
