"""portraits.py <id>[:soft] ...   writes portrait_<id>.png / portrait_<id>_soft.png (192x192 RGBA)"""
import sys, time; from cast import *; from portrait import *; from PIL import Image
OUT = os.environ.get('OUT', '.')
def shoot(name, soft):
    t = time.time(); P = globals()[name].PORT; X = {**P['X'], **(P['soft'] if soft else {})}; m = make(name, True, X); q = dict(m.B); [q.pop(k, 0) for k in ('sp', 'bp')]; q.update(P['softpose'] if soft else P['pose']); p = solve(m.C, q); p.fk('ground'); face_(p); m.C.S and None
    st = Studio(k=P['k'] / m.C.S, yaw=P.get('yaw', -122)); T = st.shoot(m.C, p, np.array(P['focus'], float) * m.C.S); px = PPix(m.C); im = Image.fromarray(px.develop(T, st)); im.save(f'{OUT}/portrait_{name}{"_soft" if soft else ""}.png', optimize=True); print(name, soft, 'colours', len(np.unique(np.array(im).reshape(-1, 4), axis=0)) - 1, '%.1fs' % (time.time() - t), 'tris', sum(len(f) for f in m.C.F))
if __name__ == '__main__':
    for a in sys.argv[1:]: n, _, v = a.partition(':'); shoot(n, v == 'soft')
