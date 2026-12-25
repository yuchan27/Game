from kit import *
P = prog('Gm:16 Ab/G:8 Gm:8 | Fm/G:8 Gm:8 Eb/G:8 Ab/G:8 | Cm:8 Ebmaj7:8 Fm:8 Db:4 Ab:4 | Gm:8 Ab:8 Bbm:8 Fm:8 | Gm:16 Ab/G:8 Gm:8 G5:8')
sc = 'G Ab Bb C D Eb F'
def make():
    pc = Piece('factory', 120, 168, tempo=[(0,1)], key='G phrygian', space='nave'); r = rng('fac')
    s = pc.stem('factory_explore', -19.5)
    en = s.track('engine', None, lv=-25, sends={'nave': -4, 'cavern': -9}, hum=.004, eqs=[('low',80,3,.7)])     # one slow machine turn = 8 beats; it limps
    for q in range(21):
        b = q*8; soft = -5 if 64 <= b < 80 or b > 150 else 0
        en.hit(BD(5,1), b, -2+soft); en.hit(BD(3,2), b+.75, -9+soft); en.hit(BD(5,2), b+4, -5+soft); en.hit(BRK('BrakeDrum1_YarnM_v2_rr1'), b+4.02, -8+soft, -9); 
        if q % 4 != 2: en.hit(BRK('BrakeDrum2_Susp_v2_rr1'), b+6.5, -11+soft, -7)
        if q % 5 == 3: en.hit(P1+'Bass Drum 2/bassdrum_rub12.wav', b+2, -7)
    stm = s.track('steam', None, lv=-34, sends={'nave': -5}, width=1.2)
    for q in range(21):
        n = int(r.uniform(1.2,2.4)*SR); z = np.stack([lp(hp(r.standard_normal(n), 1500), 6000) for _ in range(2)])*np.exp(-np.arange(n)/(.45*SR))*np.minimum(1, np.arange(n)/(.08*SR))*.1; stm.put(z, pc.sec(q*8+4.3), db(r.uniform(-5,0)))
    an = s.track('anvil', None, lv=-32, sends={'cavern': -1}, pan=.4)
    for b, g in ((11.5,-4),(12.25,-9),(27.5,-6),(51.5,-3),(52.25,-8),(53,-11),(83.5,-5),(107.5,-3),(108.25,-7),(131.5,-6),(147.5,-4),(148.25,-9)): an.hit(ANV(1+int(b) % 3, 2), b, g, -3)
    ch_ = s.track('chain', None, lv=-39, sends={'cavern': -3}, pan=-.5); [ch_.hit(MS+'Misc 1/chain_grind.wav', b, -4, -4, cut=4, fade=2) for b in (30, 72, 118, 158)]
    ex = [(0,.25),(14,.5),(24,.35),(40,.6),(60,.5),(70,.65),(84,.9),(94,.6),(110,.95),(126,.6),(136,.4),(150,.55),(167,.2)]
    S = strings(s, -29, ex, send=-6); V = lead(P, [('F1','F3'),('Bb2','D4'),('G3','Bb4'),('C4','F5')]); pad(S, [tie(V[0], 8)]+[flow(v, sc, r, .7, .5) for v in V[1:]], 64)
    bs = s.track('bassoon', 'bassoon', lv=-22.5, pan=-.2, sends={'nave': -4}, dyn=12, expr=[(6,.3),(12,.7),(20,.5),(30,.7),(38,.3),(62,.4),(74,.8),(92,.9),(100,.3),(134,.4),(146,.7),(160,.2)])
    bs.line('G3:3 G#3:1 G3:4 | C3:3 F3:1 D#3:2 C3:2 | D3:4 D#3:1 D3:3 | C3:3 D3:1 F3:3.5', 8, 60, glide=False, ov=.05); bs.line('G3:2 D#4:2 D4:1 C4:3 | A#3:3 G3:1 A#3:4 | G#3:3 G3:1 F3:4 | F3:2 G#3:2 G#3:1 G3:1 D#3:2', 64, 68, glide=False, ov=.05); bs.line('r:4 G3:3 G#3:1 | G3:2 D3:6 | G#3:3 G3:1 D#3:4 | D3:6 r:2', 128, 58, glide=False, ov=.05)
    ho = s.track('horn_mute', 'horn_mute', lv=-26, pan=.3, sends={'cavern': -2}, dyn=12, expr=[(38,.3),(50,.7),(62,.3),(94,.4),(108,.95),(126,.4)]); ho.line('C4:4 G#3:4 | A#3:6 G3:2 | G3:4 D#4:4 | D#4:3 D4:1 C4:3.5', 40-8, 64, glide=False, ov=.05); ho.line('D4:4 A#3:4 | C4:3 D#4:1 G#4:4 | F4:4 C#4:4 | C4:3 G#3:1 F3:3.5', 96, 76, glide=False, ov=.05)
    ce = s.track('cello', CELLO(), lv=-25, pan=.15, width=.5, sends={'nave': -5}, dyn=14, expr=[(94,.4),(110,1.),(126,.4),(140,.2),(160,.3)], eqs=[('hp',75,0,1),('high',2200,4,.7)]); ce.line('G3:3 A#3:1 D4:4 | D#4:3 D4:1 C4:4 | C#4:4 A#3:3 G#3:1 | G#3:4 F3:3.5', 96, 64, ov=.1)
    lo = s.track('low_brass', 'tuba', lv=-29, sends={'nave': -4}, expr=ex, dyn=12); lo.line(tie([(b, d, p, v) for b, d, p, v in V[0]], 8), vel=60, glide=False, ov=.05)
    og = s.track('organ_ped', 'organ_ped', lv=-33, sends={'cathedral': -3}); og.play('G2:15.5 r:16.5 G2:15.5 r:16.5 C2:8 D#2:8 F2:8 C#2:4 G#2:4 | r:32 G2:16', 0, 60)
    s.bed(synth.drone(pc.L, 49, r, 18, .95, .25, odd=.8)*bend(pc, [(0,.9),(64,.6),(96,.8),(130,.7)]), -20, {'cavern': -10}); s.bed(synth.drone(pc.L, 98, r, 10, 1.1, 1.2, .12, inh=.004), -34, {'cavern': -4})
    # ============ combat
    c = pc.stem('factory_combat', -16.8, eqs=(('peak',300,-1.5,.8),('high',5200,2.8,.6))); sp = {'nave': -11}; arc = [(0,.6),(28,.8),(32,.72),(62,.9),(64,.8),(94,.95),(96,1.),(126,1.),(129,.6),(150,.85),(167,.65)]
    a = c.track('celli', 'celli_spic', lv=-20, pan=.3, sends=sp, expr=arc, dyn=8, bright=(3000,15000)); b_ = c.track('basses', 'cbs_spic', lv=-20.5, pan=.38, sends=sp, expr=arc, dyn=8, bright=(2500,14000)); v_ = c.track('violas', 'vlas_spic', lv=-23, pan=-.15, sends=sp, expr=arc, dyn=8, bright=(3000,15000))
    ostp(a, cut(P,0,32), '0! . 0 h . 0 0! . . 0 l . 0! . h .', .25, 'G2', 86); ostp(b_, cut(P,0,32), '0! . . . 0 . . . 0! . . . 0 . 0 .', .25, 'E1', 92)
    ostp(a, cut(P,32,64), '0! 0 . 0 h! . 0 . 0! 0 . 1 h! . l .', .25, 'G2', 88); ostp(b_, cut(P,32,64), '0! . . 0 . . 0! . . . 0! . 0 . . .', .25, 'E1', 94); ostp(v_, cut(P,48,64), '2 . 2 3! . 2 . 2 2 . 2 4! . 3 . 2', .25, 'D3', 82)
    ostp(a, cut(P,64,96), '0! . 0 . 1! . 0 . 2! . 1 . 0! . h .', .25, 'C2', 90); ostp(b_, cut(P,64,96), '0! . 0 . . . 0 . 0! . 0 . . . 0 .', .25, 'E1', 94); ostp(v_, cut(P,64,96), '2! 1 2 . 3! 1 2 . 4! 2 3 . 3! 2 1 .', .25, 'D3', 82)
    ostp(a, cut(P,96,128), '0! 0 h 0 0! 0 1 0 0! 0 h 0 2! 1 h 0', .25, 'G2', 94); ostp(b_, cut(P,96,128), '0! . . 0 0! . . 0 0! . . 0 0! . 0 0', .25, 'E1', 96); ostp(v_, cut(P,96,128), '3! 2 3 4 3! 2 3 5 3! 2 3 4 5! 4 3 2', .25, 'D3', 84)
    ostp(b_, cut(P,128,168), '0! . . . . . . . 0! . . 0 . . . .', .25, 'E1', 92); ostp(a, cut(P,136,168), '0! . . h . . 0 . . . l . . . 0 .', .25, 'G2', 86); ostp(v_, cut(P,144,160), '. . 2! . . 3 . . 2! . . 4 . . 3 .', .25, 'D3', 80)
    k = c.track('drums', None, lv=-19, sends={'nave': -8}); m = c.track('iron', None, lv=-22, sends={'nave': -6, 'cavern': -14}, pan=.25, eqs=[('high',4000,-2,.7)]); g = c.track('big', None, lv=-19.5, sends={'nave': -6}); m2 = c.track('iron2', None, lv=-25, sends={'nave': -6}, pan=-.45)
    drum(g,'bass','9... .... ..7. ....',0,rep=42); 
    for b0, e0, pt, fl in ((0,8,'....  8... .... 8..5','.... 8... ..6. 8878'),(32,8,'..5. 8..4 ..5. 8.64','..5. 8..4 6.7. 8888'),(64,8,'.5.5 8... .56. 8..6','.5.5 8... 7.7. 8.99'),(96,8,'5.56 9..5 5.65 9.76','5.56 9..5 8.89 9999'),(128,10,'.... 7... .... ..5.','.... 7... 5.6. 7788')): drum(k,'frame',pt,b0,rep=e0,fill=fl)
    drum(m,'anvil','.... 7... .... ....',8,rep=6); drum(m,'anvil','.... 7..5 .... 7...',32,rep=8); drum(m,'brake','..5. ..6. ..5. ..64',64,rep=8); drum(m,'anvil','..6. 8..6 ..6. 8.65',96,rep=8,pitch=-1); drum(m,'anvil','.... .... .... 6...',128,rep=10,pitch=-3)
    drum(m2,'brake','5... ..4. ..5. ....',16,rep=4); drum(m2,'side','4.45 4.54 4.45 4.55',96,rep=8,g=-3); drum(m2,'log','6..5 ..6. .5.. 6...',64,rep=8,pitch=-4); drum(m2,'brake','6... .... ..4. ....',128,rep=10,pitch=-5)
    for b0 in (0,32,64,96,128): g.hit(BD2('ff'), b0, 0); 
    g.hit(GONG('f'), 96, -8, -5); g.hit(CYM('cresc_4s'), 90.4, -9, -2); g.hit(CYM('cresc_2s'), 61.2, -11, -2); [m2.hit(MS+'Misc 1/chain_grind.wav', b0, -8, -2, cut=2.5) for b0 in (30, 62, 126, 158)]
    br = {'nave': -7}; tb = c.track('tbn', 'tbn', lv=-20.5, pan=.2, sends=br); tu = c.track('tuba', 'tuba', lv=-24, sends=br); hn = c.track('horns', 'horn', lv=-22, pan=-.25, sends=br)
    RIFF = [(0,1.4,'G2'),(1.5,.5,'G#2'),(2,1.8,'G2'),(6,.5,'F2'),(6.5,1.4,'G2')]
    for b0 in (16,24,32,40,96,136,144,152): [ (tb.n(b0+o, d, p, 100, sw=SFZP), tu.n(b0+o, d, M(p)-(12 if M(p) > 41 else 0), 92, sw=SFZP)) for o, d, p in RIFF ]
    tb.line('D#3:4 G#3:4 | G3:2 A#3:2 G3:3', 48, 98, glide=False, ov=.02); tb.line('C3:3 D#3:1 G3:4 | A#3:3 G3:1 D3:4 | G#3:3 G3:1 F3:4 | F3:2 G#3:2 C4:3.5', 64, 100, glide=False, ov=.02); hn.line('G3:3 D#4:1 D4:4 | G4:3 D#4:1 D4:4 | C4:3 D#4:1 G#4:4 | G#4:2 F4:2 D#4:3.5', 64, 100, glide=False, ov=.02); hn.line('D4:2 A#3:2 G4:4 | D#4:2 C4:2 G#4:4 | F4:2 C#4:2 A#4:4 | G#4:2 F4:2 C4:3.5', 96, 106, glide=False, ov=.02); tb.line('G#2:3 C3:1 D#3:4 | C#3:3 A#2:1 F3:4 | F3:2 C3:2 G#2:3.5', 104, 102, glide=False, ov=.02)
    co = c.track('choir', lv=-21.5, sends={'nave': -6, 'cathedral': -10})
    for b0, t in ((56,'C4 D#4 G#4'),(57.5,'C4 D#4 G#4'),(60,'C4 D#4 G#4'),(62,'D4 F4 A#4')): stab(co, b0, 1.2, t, vel=98)
    satb(co, cut(P,96,128), vowel='o', vowel2='a', vel=100, n=4, att=.1, rel=.45, sop={0:'D5',1:'D#5',2:'F5',3:'F5'}, rg=(('F2','E3'),('C3','F4'),('F3','Bb4'),('C5','F5'))); co.choir('(G2,D3,G3):6 r:2 (G#2,D#3,G#3):6 r:2 (G2,D3,A#3):6', 136, 'o', 90, vowel2='a', n=4, att=.15, rel=.5)
    return pc
if __name__ == '__main__': finish(make(), ONLY or None)
