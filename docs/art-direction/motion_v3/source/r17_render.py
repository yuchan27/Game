"""Blender side: turns posed geometry into id/normal/depth passes for 32 facings per frame."""
import bpy, os, time, numpy as np, OpenEXR
from math import pi, sin, cos, atan2, radians
PITCH = radians(35); SP, CP = sin(PITCH), cos(PITCH)
def heading(i, n=32):
    th = 2 * pi * i / n
    return atan2(-sin(th) / SP, cos(th))          # world CCW yaw whose projection has clockwise screen angle th
RIGHT = np.array([1., 0, 0]); UPV = np.array([0, SP, CP]); BACK = np.array([0, -CP, SP])   # camera basis

class Stage:
    def __init__(s, tmp):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.tmp = tmp; s.sc = sc = bpy.context.scene
        c = bpy.data.cameras.new('cam'); c.type = 'ORTHO'; c.clip_end = 5000; s.cam = bpy.data.objects.new('cam', c); sc.collection.objects.link(s.cam); sc.camera = s.cam
        s.cam.rotation_euler = (pi / 2 - PITCH, 0, 0); s.cam.location = tuple(BACK * 1500)
        sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = 1; cy.use_denoising = False; cy.use_adaptive_sampling = False
        cy.pixel_filter_type = 'BOX'; cy.filter_width = .01; cy.max_bounces = 0
        sc.render.film_transparent = True; sc.view_settings.view_transform = 'Raw'; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('R17_THREADS', 4))
        vl = sc.view_layers[0]; vl.use_pass_normal = True; vl.use_pass_z = True
        im = sc.render.image_settings; im.file_format = 'OPEN_EXR_MULTILAYER'; im.exr_codec = 'NONE'; im.color_depth = '32'
        m = s.mat = bpy.data.materials.new('ids'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'ids'; em = nt.nodes.new('ShaderNodeEmission'); out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(at.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
        s.mesh = None; s.obs = []
    def load(s, V, F, mat, part, bias, sharp=38):
        for o in s.obs: bpy.data.objects.remove(o)
        if s.mesh: bpy.data.meshes.remove(s.mesh)
        me = s.mesh = bpy.data.meshes.new('knight'); me.from_pydata(V.tolist(), [], F); me.materials.append(s.mat)
        a = me.attributes.new('ids', 'FLOAT_COLOR', 'FACE'); q = np.ones((len(F), 4), 'f4'); q[:, 0] = mat; q[:, 1] = part; q[:, 2] = np.asarray(bias) + 4
        a.data.foreach_set('color', q.ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update()
        me.set_sharp_from_angle(angle=radians(sharp))
        s.obs = []
        for i in range(32):
            o = bpy.data.objects.new(f'f{i}', me); s.sc.collection.objects.link(o); s.obs.append(o)
    def shoot(s, V, facings=range(32), scale=1.0, ss=4, shift=None):
        """V posed verts -> list of dict(x0,y0, ids, n, z) per facing, x0,y0 = px of the crop relative to ground origin"""
        facings = list(facings); s.mesh.vertices.foreach_set('co', V.astype('f4').ravel()); s.mesh.update()
        boxes = []
        for i in facings:
            h = heading(i); x = V[:, 0] * cos(h) - V[:, 1] * sin(h); y = V[:, 0] * sin(h) + V[:, 1] * cos(h)
            sx, sy = x * scale, -(y * SP + V[:, 2] * CP) * scale
            boxes.append((int(np.floor(sx.min())) - 2, int(np.floor(sy.min())) - 2, int(np.ceil(sx.max())) + 2, int(np.ceil(sy.max())) + 2))
        cols = int(np.ceil(np.sqrt(len(facings) * 1.5))); rows = [list(range(k, min(k + cols, len(facings)))) for k in range(0, len(facings), cols)]
        pos = {}; yy = 0; W = 0
        for r in rows:
            xx = 0
            for k in r: b = boxes[k]; pos[k] = (xx, yy); xx += b[2] - b[0]
            W = max(W, xx); yy += max(boxes[k][3] - boxes[k][1] for k in r)
        H = yy; W += W % 2; H += H % 2
        for k, o in enumerate(s.obs):
            o.hide_render = k >= len(facings)
            if k >= len(facings): continue
            i = facings[k]; b = boxes[k]
            ox = pos[k][0] - b[0] - W / 2; oy = pos[k][1] - b[1] - H / 2            # sheet px of the ground origin, centred
            o.location = tuple(RIGHT * ox / scale - UPV * oy / scale); o.rotation_euler = (0, 0, heading(i)); o.scale = (1, 1, 1)
        r = s.sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W * ss, H * ss, 100
        s.cam.data.sensor_fit = 'HORIZONTAL'; s.cam.data.ortho_scale = W / scale
        r.filepath = s.tmp; bpy.ops.render.render(write_still=True)
        ch = OpenEXR.File(s.tmp).channels(); L = 'ViewLayer.'
        C, Z = ch[L + 'Combined'].pixels, ch[L + 'Depth.Z'].pixels; N = [ch[L + 'Normal.' + a].pixels for a in 'XYZ']
        res = []
        for k in range(len(facings)):
            b = boxes[k]; x, y = pos[k]; sl = (slice(y * ss, (y + b[3] - b[1]) * ss), slice(x * ss, (x + b[2] - b[0]) * ss))
            A = C[sl]; hit = A[..., 3] > .5
            n = np.stack([q[sl] for q in N], -1); nx, ny, nz = n @ RIGHT, n @ UPV, n @ BACK; fl = np.where(nz < 0, -1, 1)
            res.append(dict(x0=b[0], y0=b[1], mat=np.where(hit, np.rint(A[..., 0]), 0).astype('u1'), part=np.where(hit, np.rint(A[..., 1]), 0).astype('u1'),
                            bias=np.where(hit, A[..., 2] - 4, 0).astype('f4'), n=np.stack([nx * fl, ny * fl, nz * fl], -1).astype('f2'), back=(fl < 0) & hit,
                            z=np.where(hit, Z[sl], 1e5).astype('f4')))
        return res
