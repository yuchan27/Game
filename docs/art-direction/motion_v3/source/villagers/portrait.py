"""Portrait renderer: same models at hi detail, Cycles light passes -> limited-palette pixel art at 1:1."""
from human import *
from enemies_lib import _quiet, _blk, _sh
SSP = 4
class Studio:
    def __init__(s, W=192, H=192, k=4.3, pitch=5.0, yaw=-122.0):
        s.W, s.H, s.k, s.yaw = W, H, k, yaw; a = rad(pitch); s.R = V(1, 0, 0); s.F = V(0, math.cos(a), -math.sin(a)); s.U = np.cross(s.R, s.F)
    def posed(s, c, p):
        p.done(); out = []
        for v, w in zip(c.V, c.W):
            h = np.c_[v, np.ones(len(v))]; t = sum(np.broadcast_to(x, len(v)) for x in w.values()); o = 0
            for b, x in w.items(): o = o + (h @ p.D[b].T)[:, :3] * (np.broadcast_to(x, len(v)) / t)[:, None]
            out.append(o)
        return np.vstack(out) @ rot(rz=s.yaw).T
    def shoot(s, c, p, focus):
        """focus: world point (rest frame) that lands on the picture centre"""
        X = s.posed(c, p); f = (p.D['chest'] @ np.append(np.array(focus, float), 1))[:3] @ rot(rz=s.yaw).T; X = X - f
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = s.W * SSP, s.H * SSP; r.film_transparent = True; cy = sc.cycles; cy.device = 'CPU'; cy.use_adaptive_sampling = False; cy.use_denoising = False; cy.max_bounces = 0; cy.pixel_filter_type = 'BOX'; cy.filter_width = .01
        im = r.image_settings; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; im.exr_codec = 'NONE'; vl = sc.view_layers[0]; vl.use_pass_normal = True; vl.use_pass_z = True; vl.use_pass_diffuse_direct = True; vl.use_pass_ambient_occlusion = True
        w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = 9.0
        for a in ('ida', 'rest'): q = vl.aovs.add(); q.name = a; q.type = 'COLOR'
        cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(s.W, s.H) / s.k; cam.clip_end = 2000; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; co.matrix_world = Matrix(m4(np.stack([s.R, s.U, -s.F], 1), -s.F * 500).tolist())
        Fc = np.vstack(c.F).astype(np.int32); A = np.vstack(c.A).astype(np.float32); me = bpy.data.meshes.new('m'); me.vertices.add(len(X)); me.vertices.foreach_set('co', X.astype('f4').ravel()); me.loops.add(Fc.size); me.loops.foreach_set('vertex_index', Fc.ravel()); me.polygons.add(len(Fc)); me.polygons.foreach_set('loop_start', np.arange(0, Fc.size, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(Fc), bool)); me.update(calc_edges=True)
        for nm, d in (('ida', A), ('rest', np.vstack(c.V).astype(np.float32))): at = me.attributes.new(nm, 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', d.ravel())
        m = bpy.data.materials.new('d'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(b.outputs[0], o.inputs[0])
        for nm in ('ida', 'rest'): at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = nm; ao = nt.nodes.new('ShaderNodeOutputAOV'); ao.aov_name = nm; nt.links.new(at.outputs['Vector'], ao.inputs[0])
        me.materials.append(m); ob = bpy.data.objects.new('m', me); sc.collection.objects.link(ob)
        def light(d, dist, size, e):
            l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = e * dist * dist * math.pi * math.pi; lo = bpy.data.objects.new('l', l); sc.collection.objects.link(lo); z = unit(d); x = unit(np.cross(V(0, 0, 1), z)); lo.matrix_world = Matrix(m4(np.stack([x, np.cross(z, x), z], 1), z * dist).tolist()); return lo
        s.key = unit(-.62 * s.R + .56 * s.U - .68 * s.F); s.rim = unit(.86 * s.R + .30 * s.U + .50 * s.F); k = light(s.key, 120, 22, 1.0); q = light(s.rim, 160, 16, 1.0); import OpenEXR
        def go(sp, kon, ron):
            cy.samples = sp; k.hide_render = not kon; q.hide_render = not ron; fn = f'{TMP}/p_{os.getpid()}.exr'; r.filepath = fn
            with _quiet(): bpy.ops.render.render(write_still=True)
            ch = OpenEXR.File(fn, separate_channels=True).channels(); os.remove(fn); return lambda *z: next(ch[n].pixels for y in z for n in ch if n.endswith(y))
        g = go(1, True, False); al = g('Combined.A') > .5; T = dict(a=al, id=np.stack([g('ida.R', 'ida.X'), g('ida.G', 'ida.Y'), g('ida.B', 'ida.Z')], -1), rest=np.stack([g('rest.R', 'rest.X'), g('rest.G', 'rest.Y'), g('rest.B', 'rest.Z')], -1), n=np.stack([g('Normal.' + a) for a in 'XYZ'], -1), z=g('Depth.Z', 'Depth.V'))
        g = go(48, True, False); T['key'] = g('DiffDir.R'); T['ao'] = g('AO.R'); g = go(16, False, True); T['rim'] = g('DiffDir.R'); return T

RIM = '1f4244 3c7674 74aea4'
class PPix:
    def __init__(s, c, look=None): s.c = c; s.names = list(c.mats); s.mats = [c.mats[n] for n in s.names]; s.look = look or {}
    def develop(s, T, st):
        a = T['a']; INF = 1e6; z = np.where(a, T['z'], INF); mid = np.where(a, np.rint(T['id'][..., 0]), 0).astype(int); pid = np.where(a, np.rint(T['id'][..., 1]), 0).astype(int)
        cr = np.array([9.] + [m.crease * .55 for m in s.mats])[mid]; line = np.zeros(a.shape, bool); lit = line.copy()
        for dy, dx in ((0, 3), (0, -3), (3, 0), (-3, 0)):
            zn, pn = _sh(z, dy, dx, INF), _sh(pid, dy, dx, 0); dz = z - zn; line |= a & (((pn != pid) & (dz > cr)) | (dz > 2.2))
            if (dy, dx) in ((-3, 0), (0, -3)): lit |= a & (pn != pid) & (dz < -.5)
        assert SSP == SS; B = {q: _blk(v) for q, v in dict(a=a, mid=mid, line=line, lit=lit, key=T['key'], ao=T['ao'], rim=T['rim'], tone=T['id'][..., 2], z=np.where(a, z, 0)).items()}; Nn, Rr = _blk(T['n']), _blk(T['rest']); cov = B['a'].mean(2) >= .45
        H, W = cov.shape; vt = np.zeros((H, W, len(s.mats) + 1), np.float32)
        for i, m in enumerate(s.mats): vt[..., i + 1] = (B['mid'] == i + 1).sum(2) * m.prio
        M = vt.argmax(2); M[~cov] = 0; w = ((B['mid'] == M[..., None]) & B['a']).astype(np.float32); ws = np.maximum(w.sum(2), 1e-6); av = lambda x: (x * w).sum(2) / ws
        N = (Nn * w[..., None]).sum(2); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-6; N = np.where((N @ st.F > 0)[..., None], -N, N); R = (Rr * w[..., None]).sum(2) / ws[..., None]
        key, ao, rim, tone, ln, le = (av(B[q]) for q in ('key', 'ao', 'rim', 'tone', 'line', 'lit')); hv = unit(st.key - st.F); sp = np.clip(N @ hv, 0, 1); up = N @ st.U
        s.pal = [(0, 0, 0)]; look = {}
        def reg(h):
            if h not in look: look[h] = len(s.pal); s.pal.append(hexrgb(h))
            return look[h]
        o0, o1 = reg('0a0607'), reg('1c100d'); rr = [reg(h) for h in RIM.split()]; out = np.zeros((H, W), int); key = np.clip(key, 0, 1.15); LV = np.zeros((H, W)); s.dbg = dict(key=key, ao=ao, rim=rim, M=M)
        for i, m in enumerate(s.mats):
            q = M == i + 1
            if not q.any(): continue
            rp = np.array([reg(h) for h in m.ramp]); n = len(rp)
            if m.glow: v = .35 + .65 * np.clip(-(N[q] @ st.F), 0, 1) + tone[q]
            else:
                v = .05 + (.13 + .07 * up[q]) * ao[q] + .67 * np.clip(key[q], 0, 1) ** .85 * (.45 + .55 * ao[q]) + tone[q] * 1.1 + m.bias * .6 + 1.4 * m.spec * sp[q] ** 22 * (key[q] > .25) + .10 * le[q]
                if m.noise: v = v + (vnoise(R[q], m.noise[0] * .55, 1) - .5) * 1.3 * m.noise[1]
            LV[q] = np.clip(v, 0, .999) * n; lv = np.floor(LV[q]).astype(int)
            if not m.glow and m.lines: lv = np.where(ln[q] > .5, np.maximum(lv - 3, 0), np.where(ln[q] > .25, np.maximum(lv - 1, 0), lv))
            c = rp[lv]
            if m.alt: pat = vnoise(R[q], m.alt[1], 2) * .65 + vnoise(R[q], m.alt[1] * .5, 3) * .35; al_ = np.array([reg(h) for h in m.alt[0]]); c = np.where(pat > m.alt[2], al_[np.clip(lv, 0, len(al_) - 1)], c)
            if not m.glow:                                      # teal rim replaces the shadow side only
                rv = rim[q] * smooth(1 - np.abs(N[q] @ st.F), .30, .72) * (1 - np.clip(key[q] * 1.6, 0, 1)) * (.6 + .4 * lv / max(n - 1, 1)); c = np.where(rv > .62, rr[2], np.where(rv > .40, rr[1], np.where(rv > .24, rr[0], c)))
            out[q] = c
        nb = [_sh(out, dy, dx, 0) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))]; lone = (out > 0) & np.all([k != out for k in nb], 0) & ~np.isin(M, [i + 1 for i, m in enumerate(s.mats) if m.prio > 1.4 or m.glow]); S = np.stack(nb); same = np.zeros(out.shape, int); best = out.copy()
        for i in range(4): cc = (S == S[i]).sum(0) * (S[i] > 0); u = cc > same; best = np.where(u, S[i], best); same = np.maximum(same, cc)
        out = np.where(lone & (same >= 2), best, out); e = out == 0; nz = lambda dy, dx: _sh(out, dy, dx, 0) > 0; res = out.copy(); res[e & (nz(1, 0) | nz(0, 1))] = o1; res[e & (nz(-1, 0) | nz(0, -1))] = o0
        P = np.zeros((len(s.pal), 4), np.uint8); P[1:, 3] = 255; P[1:, :3] = np.array(s.pal[1:]); return P[res]
