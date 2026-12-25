from kit import *
S1 = {'cathedral': -4}
def new(name, sec, beats, key, target=-17, space='cathedral'):
    pc = Piece(name, sec, beats, loop=False, space=space, key=key); return pc, pc.stem(name, target), rng(name)
def orch(s, chords, vel, expr, lv=-22, sfx='', space=None, parts='cbs celli vlas vlns'):
    S = strings(s, lv, expr, send=-5, sfx=sfx, parts=parts, space=space); V = lead(chords, [('C2','F3'),('A2','D4'),('F3','Bb4'),('Bb3','G5')][:len(parts.split())]); pad(S, V, vel); return V
def sting_death():        # the theme falls and does not rise: D C A G ... Eb
    pc, s, r = new('sting_death', 6.8, 6.8, 'D phrygian'); P = prog('D5:1.2 Gm/D:1.6 Ebmaj7/D:3')
    orch(s, P, 84, [(0,.95),(1.2,.7),(3,.6),(5.8,.05)]); c = s.track('choir', lv=-21, sends=S1); c.choir('(D3,A3,D4):1.2 (D3,G3,A#3):1.6 (D3,G3,A#3):2.4', 0, 'a', 88, vowel2='u', n=5, att=.1, rel=1.2, part='T')
    ce = s.track('cello', CELLO(), lv=-20, sends=S1, eqs=[('high',2200,4,.7)]); ce.line('D4:.9 C4:.5 A3:.9 G3:.7 D#3:2.4', .25, 64, ov=.1)
    d = s.track('drum', None, lv=-19, sends=S1); d.hit(BD2('ff'), 0, 0); d.hit(GONG('f'), 0, -6, -5); d.hit(BD2('mf1'), 1.2, -8); b = bell(s, lv=-25, shift=-12); b.n(.02, 6, 'D3', 90); b.n(2.8, 4, 'D3', 60); return pc
def sting_return():       # home: theme fragment warm, open fifth, no third
    pc, s, r = new('sting_return', 6.6, 6.6, 'D dorian', -18.5, 'nave'); l = s.track('lute', None, lv=-20.5, sends={'nave': -7}); pluckt(l, 'D4:.45 A4:.45 C5:.6 A4:.4 G4:.5 A4:2.6', .02, 74, let=4); pluckt(l, '(D3,A3):1.5 (C3,G3):.9 (D3,A3):3', .02, 56, let=4)
    h = s.track('harp', 'harp', lv=-25, sends={'nave': -5}); h.play('D3:.15@50 A3:.15 D4:.15 E4:.15 G4:.2 A4:.2 D5:3', 2.3, 58)
    orch(s, prog('Dsus2:1.5 C:.9 D5:2.6'), 60, [(0,.2),(1.4,.7),(2.6,.8),(5.4,.05)], -25); c = s.track('choir', lv=-26, sends=S1); c.choir('(D4,A4):1.4 (C4,G4):.9 (D4,A4):2.2', 0, 'u', 66, vowel2='o', n=5, att=.3, rel=1.2); w = s.track('water', None, lv=-31, sends={'well': -3}); drops(w, [(3.1,'D6',0,.2),(4.0,'A5',-5,-.3)]); return pc
def sting_boss_intro():
    pc, s, r = new('sting_boss_intro', 6.9, 6.9, 'D phrygian', -15.5); d = s.track('drum', None, lv=-17.5, sends=S1); [d.hit(BD2(q), b, g) for q, b, g in (('f',0,-3),('mf1',1.0,-9),('f',2.0,-4),('mf2',2.6,-8),('ff',3.2,0),('ff',4.55,-2))]; d.hit(CYM('cresc_4s'), -.65, -7, -1); d.hit(GONG('ff'), 3.2, -5, -4)
    ex = [(0,.25),(2.9,.95),(3.2,1.),(5.4,.4),(6.4,.02)]; t = strings(s, -21, ex, sfx='_trem', parts='celli vlas vlns'); 
    for p, n in zip(('celli','vlas','vlns'), ('D3:1.6 D#3:1.6 D3:2.4','A3:1.6 A#3:1.6 A3:2.4','D4:1 G4:1 G#4:1.2 F4:2.4')): t[p].line(n, 0, 92, glide=False)
    c = s.track('choir', lv=-18, sends=S1); c.choir('D4:.8 D#4:.4 G4:.8 G#4:.4 | (D3,A3,D4,G4):1.2', .4, 'o', 92, vowel2='a', n=6, att=.08, rel=.4); c.choir('(D3,G#3,D4,F4):1.9', 4.45, 'a', 98, vowel2='o', n=5, att=.06, rel=.6)
    for nm, i, ps in (('tbn','tbn',('D3','A3')),('tuba','tuba',('D2',)),('horns','horn',('D4','F4'))):
        t = s.track(nm, i, lv=-20.5 if nm != 'tuba' else -23, sends={'nave': -5}); [ (t.n(3.2, 1.2, M(p), 108, sw=SFZP), t.n(4.5, 1.8, M(p)-(0 if p != 'A3' else 1), 104, sw=[(0,1),(1,.3)])) for p in ps ]
    b = bell(s, lv=-24, shift=-12); b.n(0, 4, 'D3', 80); b.n(3.2, 4, 'D3', 100); return pc
def sting_boss_felled():  # the inversion breaks and falls back to the theme's shape; ends on D without third
    pc, s, r = new('sting_boss_felled', 7.0, 7.0, 'D aeolian', -16.5); P = prog('Bb:1.3 F/A:1.0 Gm:1.2 D5:2.6'); orch(s, P, 92, [(0,1),(3.5,.95),(4.2,.8),(6.3,.05)], -20)
    c = s.track('choir', lv=-18.5, sends=S1); c.choir('D5:.9 C5:.4 A4:1.0 G4:1.2 A4:2.3', 0, 'a', 96, vowel2='o', n=7, att=.1, rel=1.); c.choir('(A#3,F4):1.3 (A3,F4):1.0 (G3,D4):1.2 (D3,A3,D4):2.3', 0, 'a', 88, vowel2='o', n=4, att=.1, rel=1.)
    h = s.track('horn', 'horn', lv=-21, sends=S1); h.line('D4:.9 C4:.4 A3:1.0 G3:1.2 A3:2.2', 0, 104, glide=False, ov=.02); t = s.track('tbn', 'tbn', lv=-23, sends=S1); t.line('A#2:1.3 A2:1.0 G2:1.2 D3:2.2', 0, 98, glide=False, ov=.02)
    d = s.track('drum', None, lv=-19, sends=S1); d.hit(BD2('ff'), 0, 0); d.hit(BD2('f'), 2.3, -5); d.hit(BD2('ff'), 3.5, -2); d.hit(GONG('f'), 3.5, -8); d.hit(CYM('hit_f1'), 0, -8, -3); b = bell(s, lv=-23, shift=-12, inst='tubular2'); [b.n(x, 5, p, v) for x, p, v in ((0,'D4',90),(1.3,'A3',70),(3.5,'D4',90))]; return pc
def sting_contract():
    pc, s, r = new('sting_contract', 4.2, 4.2, 'G dorian', -18, 'chamber'); l = s.track('lute', None, lv=-20, sends={'chamber': -6, 'nave': -12}); pluckt(l, 'G4:.3 A#4:.3 C5:.3 D5:.6 C5:.25 A4:.25 G4:1.8', .02, 80, let=3); pluckt(l, '(G2,D3,A#3):.9 (F3,C4):1.1 (G2,D3,G3):2', .02, 62, let=3.4)
    f = s.track('rec', 'rec_tenor', lv=-24, sends={'chamber': -4, 'nave': -10}); f.line('G4:.3 A#4:.3 C5:.3 D5:.6 C5:.25 A4:.25 G4:1.3', .02, 74, glide=False, ov=.02); d = s.track('tab', None, lv=-27, sends={'chamber': -4}); d.hit(FM('L',3,1), 0, 0); d.hit(FM('L',2,1), .9, -5); d.hit(FM('L',3,2), 2.0, -2); h = s.track('harp', 'folkharp', lv=-26, sends={'nave': -7}); h.play('(G2,D3,G3,A#3,D4,G4):2', 2.0, 64, roll=.05); return pc
def sting_discovery():
    pc, s, r = new('sting_discovery', 5.2, 5.2, 'D dorian', -19); g = s.track('chimes', 'chimes', lv=-22, sends={'glass': -4}, echo=[(.75,-8,.6),(1.5,-14,-.6)]); g.play('A4:.25 C5:.25 D5:.5 E5:.25 G5:.25 A5:2', .02, 66); h = s.track('harp', 'harp', lv=-25, sends={'cathedral': -5}); h.play('D3:.1 A3:.1 D4:.1 E4:.1 G4:.1 A4:.1 C5:.1 E5:2', .9, 60)
    w = s.track('glass', 'glasses', lv=-29, sends={'glass': -3}); w.play('(E5,A5):3.2', .3, 56); c = s.track('choir', lv=-26, sends=S1); c.choir('(D4,A4,E5):2.6', .5, 'u', 66, vowel2='o', n=5, att=.7, rel=1.1); t = s.track('water', None, lv=-30, sends={'well': -3}); drops(t, [(0,'D6',0,0),(1.6,'A6',-5,.4)]); return pc
def sting_stance_break():
    pc, s, r = new('sting_stance_break', 2.6, 2.6, 'D', -14.5, 'nave'); d = s.track('drum', None, lv=-16, sends={'nave': -6}); d.hit(BD2('ff'), 0, 0); d.hit(BRK('BrakeDrum2_Hammer3_v3_rr1'), 0, -7, -5); d.hit(ANV(2,3), .015, -9, -4); d.hit(MS+'Misc 1/glass_break4.wav', .03, -11, -8); d.hit(GONG('smack_1') if os.path.exists(GONG('smack_1')) else GONG('f'), 0, -8, -4)
    t = s.track('tbn', 'tbn_stac', lv=-20, sends={'nave': -5}); [t.n(0, .5, p, 115) for p in ('D3','D#3','A2')]; b = bell(s, lv=-22, shift=-7, send=-3, space='nave'); b.n(0, 2, 'D4', 100); v = strings(s, -23, [(0,1),(.4,.5),(1.8,0)], sfx='_trem', parts='celli vlns', space='nave'); v['celli'].line('D3:.35 D#3:1.0', 0, 104, glide=False); v['vlns'].line('A4:.35 G#4:1.0', 0, 104, glide=False)
    n = int(.9*SR); x = np.sin(2*np.pi*np.cumsum(38+70*np.exp(-np.arange(n)/(.05*SR)))/SR)*np.exp(-np.arange(n)/(.28*SR)); s.bed(np.pad(np.stack([x, x])*.35, ((0,0),(0,pc.L-n))), -4); return pc
def sting_region():
    pc, s, r = new('sting_region', 6.8, 6.8, 'D aeolian', -18); orch(s, prog('D5:1.6 Bbmaj7:1.6 Dsus2:2.8'), 72, [(0,.15),(1.8,.7),(3.4,.95),(5.9,.03)], -22); h = s.track('horn', 'horn', lv=-20.5, sends=S1, expr=[(0,.4),(2.4,.8),(3.3,1.),(5.6,.05)], dyn=14); h.line('D4:1.2 C4:.4 A3:1.6 D4:2.2', .2, 78, glide=False, ov=.05)
    c = s.track('choir', lv=-24, sends=S1); c.choir('(D3,A3):1.5 (D3,A3,F4):1.6 (D3,A3,E4):2.3', 0, 'o', 74, vowel2='a', n=5, att=.5, rel=1.); d = s.track('drum', None, lv=-23, sends=S1); d.hit(BD2('mf1'), 0, -4); d.hit(BD2('f'), 3.2, 0); d.hit(CYM('cresc_2s'), .9, -9, -2); b = bell(s, lv=-24, shift=-12); b.n(0, 5, 'D3', 70); b.n(3.2, 5, 'D3', 86); return pc
if __name__ == '__main__':
    F = [f for n, f in list(globals().items()) if n.startswith('sting_') and (not sys.argv[2:] or n in sys.argv[2:])]; i = int(sys.argv[1]) if len(sys.argv) > 1 else 0; ONLY.clear()
    for f in F[i::3]:
        pc = f(); x = pc.stems[0].mix(); n = int(.35*SR); x[:, -n:] *= np.cos(np.linspace(0, np.pi/2, n))**2
        # peaks first: stingers are short, so loudness is momentary-gated
        y = master(x, pc.stems[0].target, False, .7, -1.6, eqs=(('peak',300,-1.2,.8),('high',5200,3,.6))); y[:, -200:] *= np.linspace(1, 0, 200); import ears
        sf.write('../wav/'+pc.name+'.wav', y.T, SR, subtype='FLOAT'); pc.midi('../midi/'+pc.name+'.mid'); json.dump(dict(bpm=None, key=pc.key, samples=pc.L, beats=None, loop=False, stems=[pc.name]), open('../wav/'+pc.name+'.json', 'w')); print(ears.stats(pc.name, y))
