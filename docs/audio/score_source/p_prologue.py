from kit import *
def make():
    pc = Piece('prologue', 70, 56, tempo=[(0,1),(22,.98),(30,1.03),(41,1.0),(44,.88),(55,.86)], key='D aeolian'); s = pc.stem('prologue', -19); r = rng('pro3')
    P = prog('Dm:8 Bb/D:8 Gm/D:8 Dm:4 C:4 Bbmaj7:6 Am:6 Em7b5:4 D5:8')
    ex = [(0,.12),(6,.25),(20,.45),(30,.7),(38,.95),(42.5,1.),(44.5,.35),(48,.12),(55,.05)]
    S = strings(s, -27.5, ex); V = lead(P, [('D2','D3'),('F2','D4'),('F3','C4'),('A3','D5')]); pad(S, [tie(V[0], 8)]+[flow(v, 'D E F G A Bb C', r, .8, .6) for v in V[1:]], 70)
    tr = strings(s, -31, [(0,0),(24,.05),(32,.5),(42,1.),(44,.1),(50,0)], sfx='_trem', parts='celli vlas vlns'); 
    for p, v in zip(('celli','vlas','vlns'), V[1:]): tr[p].line([x for x in v if 24 <= x[0] < 44], vel=82, glide=False, ov=.2, fade=.2)
    ce = s.track('cello', CELLO(), lv=-22, pan=.08, width=.5, sends={'cathedral': -7}, dyn=15, expr=[(0,.2),(5,.6),(12,.7),(19,.45),(26,.8),(36,1.),(43,.6),(46,.2)], eqs=[('hp',80,0,1),('high',2200,4,.7)])
    ce.line('r:3 A2:1 | D3:3 E3:1 | F3:3 E3:1 D3:3 r:1 | G3:3 A3:1 A#3:3 A3:1 | F3:2 A3:2 | G3:1 E3:1 G3:1 C4:1 | D4:5 C4:1 | C4:3 A3:3 | A#3:2 G3:2', 0, 62, ov=.12)
    ch = s.track('choir', lv=-25, sends={'cathedral': -3}, expr=[(8,.2),(22,.5),(38,.95),(43,.9),(46,.3)], dyn=13, bright=(1500,12000))
    satb(ch, cut(P,8,44), vowel='m', vowel2='o', vel=66, rg=(('D2','D3'),('A2','A3'),('D3','E4')), n=4, sc='D E F G A Bb C')
    be = bell(s, lv=-30, shift=-12, send=0); be.n(0.4, 8, M('D4'), 60); be.n(16, 8, M('D4'), 44); be.n(44, 8, M('D4'), 78)
    d = s.track('drum', None, lv=-27, sends={'cathedral': -3}); d.hit(BD2('mf1'), 0.4, -8); d.hit(BD2('mp1'), 16, -8); d.hit(BD2('mp2'), 24, -9); d.hit(BD2('f'), 44, 0); d.hit(CYM('cresc_7.5s'), 37.6, -12); d.hit(GONG('mp'), 44, -8); d.hit(P1+'Bass Drum 2/bassdrum_rub10.wav', 10, -9); d.hit(CYM('bow_17'), 5, -12); d.hit(CYM('bow_20'), 20, -13)
    gl = s.track('glass', 'glasses', lv=-36, sends={'glass': -2}, pan=-.3); gl.play('A5:7@46 r:3 D6:6@44 r:6 A#5:7@48 r:16 A5:8@40', 2)
    w = s.track('water', None, lv=-29, sends={'well': -4, 'cathedral': -4}); drops(w, [(46.2,'D6',0,-.2),(48.5,'C6',-1,.25),(50.4,'A5',-2,-.1),(53,'G5',-3,.15)]); drips(w, r, 9, 45, 55, -22, -14)
    s.bed(synth.drone(pc.L, 36.71, r, 14, 1.15, .22)*bend(pc, [(0,1),(24,.8),(44,.6),(55,.8)]), -17, {'cathedral': -9}); return pc
if __name__ == '__main__': finish(make())
