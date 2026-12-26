"""Builds the pop-up book in Blender: the bound book, and ten spreads of layered cut paper.
Run: python book.py OUTDIR   (needs: pip install bpy, and shr.ttf / rasa.ttf beside this file)

Page space used below: x = across the spread (0 is the gutter), y = up, z = towards the reader.
Every pop-up layer is cut at the gutter into two halves, so the page can fold them like a real V-fold."""
import bpy, bmesh, math, sys, os
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
OUT = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
SHR = bpy.data.fonts.load(HERE+'/shr.ttf'); RASA = bpy.data.fonts.load(HERE+'/rasa.ttf')
INK, WHITE, CREAM, RED, ORANGE, YEL, GREEN, LG, TEAL, BLUE, SKY, NAVY, PINK, LIL, BROWN, TAN, GREY, SKIN = (
 '#231f3a', '#ffffff', '#fff1d6', '#e5383b', '#f4792b', '#ffc629', '#1f8a55', '#7cc46b', '#0d6e6e', '#2563c9', '#8fd0f0', '#2b3578', '#f47ca0', '#8f7be0', '#8a4b2a', '#d9a066', '#c9c7d4', '#c68a5e')
def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return [(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c]
W3 = lambda x, y, z: (x, -z, y)
TH, GAP = .014, .024

class Sheet:
    """Collects coloured cut-outs. l is the glue level: higher levels sit nearer the reader."""
    def __init__(s): s.v, s.f, s.c = [], [], []
    def poly(s, pts, c, l=0, holes=()):
        col = lin(c); edge = [x*.6+.4 for x in col]; z0, z1 = l*GAP, l*GAP+TH
        loops = [[Vector((x, y, 0)) for x, y in p] for p in [pts, *holes]]; flat = [p for q in loops for p in q]; n = len(flat); b = len(s.v)
        s.v += [W3(p.x, p.y, z1) for p in flat]+[W3(p.x, p.y, z0) for p in flat]
        for t in tessellate_polygon(loops):
            p, q, r = (flat[i] for i in t)
            if (q-p).cross(r-p).z < 0: t = t[::-1]
            s.f.append([b+i for i in t]); s.c.append(col); s.f.append([b+n+i for i in t[::-1]]); s.c.append([.93, .9, .84])
        o = 0
        for q in loops:
            m = len(q)
            for i in range(m): j = (i+1) % m; s.f.append([b+o+i, b+o+j, b+n+o+j, b+n+o+i]); s.c.append(edge)
            o += m
    def rect(s, x, y, w, h, c, l=0, r=0):            # x is the centre, y the bottom
        if r: s.poly(rr(x, y, w, h, r), c, l)
        else: s.poly([(x-w/2, y), (x+w/2, y), (x+w/2, y+h), (x-w/2, y+h)], c, l)
    def circ(s, x, y, r, c, l=0, n=28, ry=None): s.poly([(x+r*math.cos(2*math.pi*i/n), y+(ry or r)*math.sin(2*math.pi*i/n)) for i in range(n)], c, l)
    def arch(s, x, y, w, h, c, l=0): s.poly(archp(x, y, w, h), c, l)
    def ring(s, x, y, r, r2, c, l=0, n=32): s.poly([(x+r*math.cos(2*math.pi*i/n), y+r*math.sin(2*math.pi*i/n)) for i in range(n)], c, l, [[(x+r2*math.cos(2*math.pi*i/n), y+r2*math.sin(2*math.pi*i/n)) for i in range(n)]])
    def star(s, x, y, r, c, l=0, k=5, q=.45): s.poly([(x+(r if i % 2 == 0 else r*q)*math.sin(math.pi*i/k), y+(r if i % 2 == 0 else r*q)*math.cos(math.pi*i/k)) for i in range(2*k)], c, l)
    def line(s, a, b, w, c, l=0):
        a, b = Vector(a), Vector(b); n = (b-a).normalized(); n = Vector((-n.y, n.x))*w/2; s.poly([a-n, b-n, b+n, a+n], c, l)
    def cloud(s, x, y, k, c, l=0):
        pts = []
        for cx, cy, r, a0, a1 in ((.42, .16, .16, -90, 60), (.12, .3, .24, 20, 130), (-.24, .22, .19, 60, 200), (-.42, .13, .13, 120, 270)):
            pts += [(x+k*(cx+r*math.cos(math.radians(a0+(a1-a0)*i/9))), y+k*(cy+r*math.sin(math.radians(a0+(a1-a0)*i/9)))) for i in range(10)]
        s.poly(pts, c, l)
    def hill(s, y0, amp, ph, c, l=0, fr=1.0, w=1.5):
        s.poly([(-w, 0), (w, 0)]+[(w-2*w*i/30, y0+amp*math.sin(ph+fr*3*i/30*math.pi/1.5)) for i in range(31)], c, l)
    def tree(s, x, y, k, c=GREEN, l=0):
        s.rect(x, y, .06*k, .3*k, BROWN, l); s.circ(x, y+.45*k, .2*k, c, l+1); s.circ(x-.12*k, y+.33*k, .14*k, c, l+1); s.circ(x+.12*k, y+.33*k, .14*k, c, l+1); s.circ(x-.05*k, y+.5*k, .08*k, LG, l+2)
    def text(s, t, x, y, size, c, l=0, font=None, align='CENTER'):
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = t; cu.font = font or SHR; cu.size = size; cu.align_x = align; cu.resolution_u = 3
        o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        b = len(s.v); z = l*GAP+TH; s.v += [W3(v.co.x+x, v.co.y+y, z) for v in me.vertices]; col = lin(c)
        for p in me.polygons:
            q = list(p.vertices)
            if p.normal.z < 0: q = q[::-1]
            s.f.append([b+i for i in q]); s.c.append(col)
        bpy.data.objects.remove(o)
    def person(s, x, y, k, shirt, hair=INK, l=0, skin=SKIN):
        s.poly([(x-.2*k, y), (x+.2*k, y), (x+.19*k, y+.2*k), (x+.1*k, y+.3*k), (x-.1*k, y+.3*k), (x-.19*k, y+.2*k)], shirt, l); s.rect(x, y+.26*k, .08*k, .1*k, skin, l+1); s.circ(x, y+.44*k, .12*k, skin, l+1)
        s.poly([(x+.13*k*math.cos(math.pi*i/12), y+.46*k+.12*k*math.sin(math.pi*i/12)) for i in range(13)], hair, l+2)
    def obj(s, name, keep=None):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.update(); a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); i = 0
        for p, c in zip(me.polygons, s.c):
            for _ in p.loop_indices: a.data[i].color = (*c, 1); i += 1
        if keep:
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, 0, 0), plane_no=(keep, 0, 0), clear_inner=True); bm.to_mesh(me); bm.free()
        me.materials.append(MAT); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def rr(x, y, w, h, r): return [(x+sx*(w/2-r)+r*math.cos(math.radians(a+d)), y+h/2+sy*(h/2-r)+r*math.sin(math.radians(a+d))) for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for d in range(0, 91, 15)]
def archp(x, y, w, h): return [(x-w/2, y), (x+w/2, y)]+[(x+w/2*math.cos(math.pi*i/14), y+h-w/2+w/2*math.sin(math.pi*i/14)) for i in range(15)]
MAT = bpy.data.materials.new('paper'); MAT.use_nodes = True; nt = MAT.node_tree; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Color'; nt.links.new(vc.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
def layer(k, z, phi, g=1):
    """z: where the crease meets the gutter. phi: angle of the glue line. g=1 wings come forward, g=-1 wings go back."""
    s = Sheet(); LAYERS.append((k, z, phi, g, s)); return s
def rider(k, x, y, z):
    """A small piece carried by the pop-up, facing the reader."""
    s = Sheet(); RIDERS.append((k, x, y, z, s)); return s
LAYERS, RIDERS = [], []

# ---------------------------------------------------------------- 1 about: the study
s = layer(1, -.72, 80)
s.rect(0, 0, 2.9, 1.62, TEAL); s.rect(0, 1.58, 2.96, .08, CREAM, 1); s.rect(0, 0, 2.9, .12, CREAM, 1)
s.arch(0, .62, .86, .92, CREAM, 1); s.arch(0, .67, .74, .82, SKY, 2); s.circ(.16, 1.18, .12, YEL, 3); s.cloud(-.14, 1.0, .3, WHITE, 3); s.rect(0, .67, .03, .8, CREAM, 4); s.rect(0, 1.02, .74, .03, CREAM, 4)
s = layer(1, -.5, 78)
for sx in (-1, 1):
    s.rect(sx*.98, 0, .82, 1.5, BROWN); s.rect(sx*.98, .06, .72, 1.38, '#4a2519', 1)
    cols = [RED, YEL, BLUE, WHITE, ORANGE, LG, PINK, LIL]
    for r in range(3):
        y = .1+r*.46; s.rect(sx*.98, y-.04, .74, .05, TAN, 3); x = sx*.98-.31
        for i in range(8):
            w = .055+.02*((i*5+r*3) % 3); h = .26+.03*((i*7+r*2) % 4)
            if (i+r*2) % 7 == 5: x += .05; continue
            s.rect(x+w/2, y+.01, w, h, cols[(i*3+r+(sx > 0)) % 8], 2); s.rect(x+w/2, y+h*.7, w, .025, CREAM, 3); x += w+.012
s = layer(1, .12, 84, -1)                                            # desk
s.rect(0, 0, 2.3, .42, TAN); s.rect(0, .40, 2.5, .07, BROWN, 1); s.rect(-.75, .08, .5, .26, '#c08a50', 1); s.rect(.75, .08, .5, .26, '#c08a50', 1); s.circ(-.75, .21, .03, YEL, 2); s.circ(.75, .21, .03, YEL, 2)
s.rect(-.78, .47, .5, .07, RED, 1); s.rect(-.76, .54, .44, .06, YEL, 1); s.rect(-.8, .60, .4, .06, BLUE, 1); s.rect(-.98, .47, .03, .07, CREAM, 2)
# ---------------------------------------------------------------- 2 skills: the tree
s = layer(2, -.75, 80); s.rect(0, 0, 2.9, 1.0, '#ffe08a'); s.hill(.62, .1, .5, LG, 1, 1, 1.45); s.circ(-1.02, 1.12, .2, ORANGE, 0); s.cloud(.95, 1.05, .55, WHITE, 1)
s = layer(2, -.48, 82)
for x, y, r in ((0, 1.38, .46), (-.52, 1.18, .4), (.52, 1.18, .4), (-.88, .88, .3), (.88, .88, .3)): s.circ(x, y, r, '#146b43')
s.poly([(-.16, 0), (.16, 0), (.09, .5), (.1, 1.2), (-.1, 1.2), (-.09, .5)], BROWN, 1); s.line((0, .55), (-.62, 1.0), .08, BROWN, 1); s.line((0, .6), (.62, 1.0), .08, BROWN, 1)
def leaf(s, x, y, t, c, w, tc=INK, l=2):
    n = 14; s.poly([(x+w/2*math.cos(math.pi*i/n), y+.105*math.sin(math.pi*i/n)**.8) for i in range(n+1)]+[(x-w/2*math.cos(math.pi*i/n), y-.105*math.sin(math.pi*i/n)**.8) for i in range(1, n)], c, l); s.text(t, x, y-.035, .125, tc, l+1, RASA)
s = layer(2, -.2, 83)
for x, y, r in ((-.3, 1.26, .34), (.32, 1.26, .34), (-.74, 1.0, .3), (.74, 1.0, .3), (0, 1.02, .3)): s.circ(x, y, r, GREEN)
for x, y, t, c, w in ((-.36, 1.46, 'Python', YEL, .5), (.36, 1.46, 'React', CREAM, .48), (-.42, 1.19, 'C++', PINK, .4), (.42, 1.19, 'Next.js', YEL, .5), (-.86, 1.12, 'Java', CREAM, .4), (.88, 1.12, 'Prisma', PINK, .48), (-.82, .87, 'Laravel', LG, .5), (.84, .87, 'Figma', CREAM, .48), (-.3, .93, 'Git', CREAM, .34), (.32, .93, 'Supabase', LG, .58)): leaf(s, x, y, t, c, w)
s = layer(2, .3, 82, -1); s.hill(.2, .05, 1, '#2f9d5f', 0, 1, 1.35)
for i in range(9): x = -1.15+i*.285; s.rect(x, .15, .02, .2, GREEN, 1); s.circ(x, .37, .06, [RED, YEL, WHITE, PINK][i % 4], 1); s.circ(x, .37, .025, ORANGE if i % 4 != 1 else RED, 2)
# ---------------------------------------------------------------- 3 AiRA: the team app
s = layer(3, -.7, 80); s.rect(0, 0, 2.7, 1.62, BLUE, 0, .1); s.rect(0, .08, 2.54, 1.22, WHITE, 1, .06)
for i, c in enumerate((RED, YEL, LG)): s.circ(-1.18+i*.14, 1.46, .045, c, 1)
s.rect(.2, 1.40, 1.7, .12, '#7fa6f0', 1, .05)
s.rect(-.98, .5, .42, .72, SKY, 2, .04)
for i in range(4): s.rect(-.98, 1.05-i*.15, .3, .06, BLUE if i == 0 else WHITE, 3, .02)
for i, c in enumerate((YEL, PINK, LG)): s.rect(-.35+i*.62, .84, .5, .36, c, 2, .04); s.rect(-.43+i*.62, 1.08, .26, .05, WHITE, 3); s.rect(-.35+i*.62, .92, .4, .05, WHITE, 3)
s = layer(3, -.36, 82)
s.rect(-.72, .72, .74, .36, YEL, 0, .1); s.poly([(-.62, .74), (-.42, .74), (-.52, .56)], YEL, 0); s.rect(.68, .86, .8, .36, PINK, 0, .1); s.poly([(.5, .88), (.7, .88), (.56, .70)], PINK, 0)
for i in range(3): s.circ(-.9+i*.18, .9, .045, INK, 1)
s.rect(.62, 1.05, .5, .05, WHITE, 1); s.rect(.55, .95, .36, .05, WHITE, 1); s.rect(-.72, 0, .06, .74, CREAM, -1); s.rect(.68, 0, .06, .88, CREAM, -1)
s = layer(3, .0, 84); s.person(-.72, 0, 1.45, ORANGE, INK, 0, '#a86a42'); s.person(0, 0, 1.6, TEAL, '#4a2519', 0); s.person(.72, 0, 1.45, LIL, INK, 0, '#e0ab82')
s = layer(3, .34, 82, -1); s.rect(0, 0, 2.2, .24, INK, 0, .04); s.text('Team', -.6, .07, .16, WHITE, 1); s.rect(.55, .14, .62, .3, YEL, 1, .03); s.rect(.36, .40, .24, .09, YEL, 1, .02); s.rect(.55, .06, .66, .27, ORANGE, 2, .03)
# ---------------------------------------------------------------- 4 CodeVerse Campus
s = layer(4, -.74, 80); s.rect(0, 0, 2.8, .75, LIL); s.cloud(-.95, 1.0, .6, WHITE, 0); s.cloud(1.0, 1.15, .5, WHITE, 0); s.hill(.55, .07, 2, '#6b58c4', 1, 1.2, 1.4); s.rect(-.95, .6, .04, .45, WHITE, -1); s.rect(1.0, .6, .04, .6, WHITE, -1)
s = layer(4, -.48, 82)
s.rect(0, 0, 1.9, .86, CREAM); s.rect(0, .84, 2.0, .07, RED, 1); s.poly([(-.5, .9), (.5, .9), (0, 1.32)], RED, 1); s.circ(0, 1.05, .1, CREAM, 2); s.text('</>', 0, 1.02, .1, INK, 3, RASA)
s.rect(0, 1.25, .03, .42, INK, 0); s.poly([(.02, 1.67), (.42, 1.56), (.02, 1.45)], YEL, 1); s.arch(0, 0, .3, .48, BROWN, 2)
for sx in (-1, 1):
    for i in range(3):
        for r in range(2): s.arch(sx*(.36+i*.22), .12+r*.38, .13, .24, BLUE, 1)
s = layer(4, -.05, 83)
for x, h, c, t in ((-.52, .6, GREY, '2'), (0, .74, YEL, '1'), (.52, .5, ORANGE, '3')): s.rect(x, 0, .5, h, c, 0); s.rect(x, h-.05, .54, .06, WHITE, 1); s.text(t, x, h-.3, .24, INK, 1)
s.poly([(-.17, 1.19), (.17, 1.19), (.13, .99), (.04, .91), (-.04, .91), (-.13, .99)], '#ffb000', 1); s.ring(-.17, 1.09, .08, .05, '#ffb000', 0); s.ring(.17, 1.09, .08, .05, '#ffb000', 0); s.rect(0, .81, .05, .12, '#ffb000', 1); s.rect(0, .75, .2, .07, BROWN, 1); s.star(0, 1.07, .08, WHITE, 2)
s = layer(4, .34, 82, -1)
for x, k in ((-1.12, .95), (1.12, .95)): s.tree(x, 0, k, GREEN)
s.hill(.08, .02, 0, LG, 1, 1, 1.35)
for i in range(7): x = -.6+i*.2; s.poly([(x-.05, .03), (x+.05, .03), (x+.055, .1), (x, .22), (x-.055, .1)], ORANGE, 2); s.poly([(x-.025, .04), (x+.025, .04), (x+.02, .09), (x, .14), (x-.02, .09)], YEL, 3)
# ---------------------------------------------------------------- 5 Sparsh: the craft shop
s = layer(5, -.72, 80); s.rect(0, 0, 2.7, .95, '#ffd0d8'); s.rect(-1.0, 0, .66, 1.2, ORANGE, 1); s.rect(1.0, 0, .66, 1.3, SKY, 1)
for sx in (-1, 1): s.arch(sx*1.0, .72, .24, .36, CREAM, 2); s.arch(sx*1.0, .2, .24, .36, CREAM, 2)
s.poly([(-1.4, 1.2), (-.6, 1.2), (-1.0, 1.5)], RED, 1); s.poly([(1.4, 1.3), (.6, 1.3), (1.0, 1.58)], NAVY, 1)
s = layer(5, -.42, 82)
s.rect(0, 0, 1.36, 1.36, RED); s.rect(0, 1.16, 1.26, .3, INK, 1, .04); s.text('Sparsh', 0, 1.235, .25, YEL, 2); s.rect(-.36, .16, .52, .62, YEL, 1); s.rect(.36, .0, .42, .8, BROWN, 1); s.rect(.36, .3, .3, .42, YEL, 2); s.circ(.2, .22, .025, YEL, 3)
for r in range(2):
    s.rect(-.36, .34+r*.24, .52, .025, BROWN, 2)
    for i in range(3): s.rect(-.52+i*.16, .365+r*.24, .07, .1, [PINK, WHITE, LIL][(i+r) % 3], 3); s.circ(-.52+i*.16, .49+r*.24, .018, ORANGE, 3, 10)
s = layer(5, -.22, 82)
for i in range(8):
    x = -.77+i*.22; c = WHITE if i % 2 else PINK; s.poly([(x-.11, .84), (x+.11, .84), (x*.9+.1, 1.12), (x*.9-.1, 1.12)], c, 0); s.poly([(x+.11*math.cos(math.pi+math.pi*j/8), .845+.08*math.sin(math.pi+math.pi*j/8)) for j in range(9)], c, 0)
s.rect(-.84, 0, .04, .9, CREAM, -1); s.rect(.84, 0, .04, .9, CREAM, -1)
s = layer(5, .28, 82, -1)
for x, w, h, c in ((-.92, .24, .44, LIL), (-.62, .2, .3, PINK), (.62, .22, .36, WHITE), (.92, .26, .52, ORANGE)):
    s.rect(x, 0, w, h, c, 0, .02); s.rect(x, h*.3, w, .04, YEL, 1); s.line((x, h), (x, h+.07), .015, INK, 0); s.poly([(x-.05, h+.12), (x, h+.06), (x+.05, h+.12), (x, h+.27)], ORANGE, 1); s.poly([(x-.025, h+.11), (x, h+.075), (x+.025, h+.11), (x, h+.19)], YEL, 2)
s.rect(0, 0, .5, .26, TEAL, 0); s.rect(0, 0, .08, .26, YEL, 1); s.circ(-.08, .3, .07, YEL, 1); s.circ(.08, .3, .07, YEL, 1)
# ---------------------------------------------------------------- 6 BudgetBuddy
s = layer(6, -.72, 80); s.rect(0, 0, 2.7, 1.4, CREAM, 0, .08)
for i in range(4): s.rect(0, .3+i*.28, 2.5, .012, GREY, 1)
for i, h in enumerate((.35, .55, .45, .75, .68, .95, 1.12)): s.rect(-1.08+i*.36, .06, .24, h, [SKY, LG][i % 2], 2, .03)
pt = [(-1.08+i*.36, .16+h) for i, h in enumerate((.35, .55, .45, .75, .68, .95, 1.12))]
for a, b in zip(pt, pt[1:]): s.line(a, b, .035, RED, 3)
for p in pt: s.circ(*p, .045, RED, 4, 14)
def coin(s, x, y, r, l=0):
    s.circ(x, y, r, '#e09a00', l); s.circ(x, y, r*.82, YEL, l+1); k = r*.5
    for dy in (.7, .25): s.line((x-k*.8, y+k*dy), (x+k*.8, y+k*dy), k*.2, INK, l+2)
    s.line((x-k*.5, y-k*.2), (x+k*.45, y-k), k*.24, INK, l+2); s.line((x-k*.6, y-k*.2), (x+k*.1, y-k*.2), k*.2, INK, l+2); s.ring(x+k*.05, y+k*.25, k*.48, k*.28, INK, l+2, 18)
s = layer(6, -.12, 84)                                               # piggy bank
for x in (-.3, .3): s.rect(x, 0, .15, .3, '#d95c84', 0, .03)
for x in (-.14, .44): s.rect(x, 0, .15, .3, PINK, 2, .03)
s.circ(0, .52, .52, PINK, 1, 36, .4); s.circ(-.46, .56, .17, '#ff9dba', 2, 24, .13); s.circ(-.5, .56, .025, INK, 3, 10); s.circ(-.42, .56, .025, INK, 3, 10); s.circ(-.28, .7, .035, INK, 3, 14)
s.poly([(-.2, .84), (.02, .9), (-.13, 1.06)], '#d95c84', 2); s.rect(.1, .87, .26, .035, INK, 2); s.ring(.55, .6, .1, .06, '#d95c84', 0)
s = layer(6, .3, 82, -1)
for x, n in ((-1.0, 5), (-.72, 3), (.72, 4), (1.0, 7)):
    for i in range(n): s.rect(x, i*.07, .26, .055, YEL if i % 2 else '#e8a712', 0, .02)
for x, y in ((-1.0, .47), (1.0, .61)): coin(s, x, y, .12, 1)
s.hill(.05, .01, 0, GREEN, 2, 1, 1.25)
# ---------------------------------------------------------------- 7 CodeSprint Labs: the launch
s = layer(7, -.74, 80); s.poly([(1.45*math.cos(math.pi*i/30), 1.66*math.sin(math.pi*i/30)) for i in range(31)], NAVY)
for i in range(22): x = -1.2+(i*.617) % 2.4; y = .5+(i*.37) % 1.0; (s.star(x, y, .035 if i % 3 else .07, YEL if i % 4 == 0 else WHITE, 1, 4, .35) if x*x/2.0+y*y/2.6 < .95 else None)
s.circ(-.72, 1.02, .2, ORANGE, 1); s.poly([(-.72+.34*math.cos(2*math.pi*i/28), 1.02+.07*math.sin(2*math.pi*i/28)+.1*math.cos(2*math.pi*i/28)) for i in range(28)], YEL, 2, [[(-.72+.25*math.cos(2*math.pi*i/28), 1.02+.035*math.sin(2*math.pi*i/28)+.075*math.cos(2*math.pi*i/28)) for i in range(28)]])
s = layer(7, -.44, 82); s.rect(.72, 0, .34, 1.16, RED); s.rect(.72, .04, .24, 1.06, NAVY, 1)
for i in range(6): s.line((.61, .06+i*.18), (.83, .22+i*.18), .035, RED, 2); s.line((.83, .06+i*.18), (.61, .22+i*.18), .035, RED, 2)
s.rect(.45, .92, .3, .05, RED, 1); s.rect(-.76, 0, .62, .5, GREY); s.rect(-.76, .47, .7, .06, WHITE, 1); s.rect(-.76, .14, .46, .2, SKY, 1); s.circ(-.76, .68, .17, WHITE, 0); s.rect(-.76, .5, .03, .15, INK, -1)
s = layer(7, .0, 84)                                                 # rocket
s.poly([(-.24, .32), (-.44, .16), (-.44, .46), (-.2, .68)], RED, 0); s.poly([(.24, .32), (.44, .16), (.44, .46), (.2, .68)], RED, 0)
s.poly([(-.2, .28), (.2, .28), (.27, .6), (.24, .95), (.13, 1.25), (0, 1.45), (-.13, 1.25), (-.24, .95), (-.27, .6)], WHITE, 1); s.poly([(-.165, 1.17), (.165, 1.17), (.1, 1.31), (0, 1.45), (-.1, 1.31)], RED, 2)
s.circ(0, .9, .13, INK, 2); s.circ(0, .9, .095, SKY, 3); s.rect(0, .42, .4, .06, BLUE, 2)
s.poly([(-.16, .29), (.16, .29), (.1, .1), (.05, .16), (0, .0), (-.05, .16), (-.1, .1)], ORANGE, 1); s.poly([(-.08, .29), (.08, .29), (0, .1)], YEL, 2)
s = layer(7, .3, 82, -1)
for x, y, k in ((-.85, .0, .95), (.85, .0, .95), (-.35, -.03, .8), (.35, -.03, .8)): s.cloud(x, y+.03, k, WHITE if abs(x) > .5 else '#dfe6ff', 0 if abs(x) > .5 else 1)
# ---------------------------------------------------------------- 8 SmartAgri
s = layer(8, -.74, 80); s.star(0, .95, .78, YEL, 0, 16, .72); s.circ(0, .95, .46, ORANGE, 1); s.rect(0, 0, 2.7, .5, SKY, 0); s.hill(.55, .08, .4, '#4fa35a', 1, 1, 1.4)
s = layer(8, -.42, 82); s.hill(.34, .06, 2.2, LG, 0, 1, 1.35)
s.rect(-.72, .3, .56, .42, RED, 1); s.poly([(-1.08, .7), (-.36, .7), (-.5, .98), (-.94, .98)], INK, 2); s.rect(-.72, .3, .24, .28, WHITE, 2); s.line((-.83, .31), (-.61, .57), .025, RED, 3); s.line((-.61, .31), (-.83, .57), .025, RED, 3); s.rect(-.27, .3, .22, .64, GREY, 1); s.circ(-.27, .94, .11, WHITE, 0)
s.rect(.8, .3, .05, .72, BROWN, 1)
for a in range(4): b = math.radians(20+a*90); s.poly([(.8, 1.02), (.8+.3*math.cos(b-.2), 1.02+.3*math.sin(b-.2)), (.8+.3*math.cos(b+.2), 1.02+.3*math.sin(b+.2))], WHITE, 2)
s.circ(.8, 1.02, .04, RED, 3)
s = layer(8, -.02, 84)                                               # tractor
s.hill(.12, .02, 0, '#9a5b34', 0, 1, 1.3); s.rect(.08, .3, .72, .26, GREEN, 1, .03); s.rect(-.2, .5, .36, .42, GREEN, 1); s.rect(-.2, .58, .26, .24, SKY, 2); s.rect(-.2, .9, .46, .05, YEL, 2); s.rect(.32, .56, .045, .24, INK, 1)
for x, r in ((-.2, .25), (.36, .16)): s.circ(x, r+.04, r, INK, 2); s.circ(x, r+.04, r*.55, YEL, 3); s.circ(x, r+.04, r*.2, INK, 4)
s = layer(8, .32, 82, -1); s.hill(.07, .01, 0, BROWN, 2, 1, 1.25)
for i in range(13):
    x = -1.14+i*.19; h = .2+.3*abs(x)+.04*(i % 3); s.rect(x, 0, .018, h, '#c98a00', 0)
    for j in range(4): s.circ(x-.03, h-.02-j*.06, .035, YEL, 1, 10, .022); s.circ(x+.03, h-.02-j*.06, .035, YEL, 1, 10, .022)
    s.circ(x, h+.03, .022, YEL, 1, 10, .04)
# ---------------------------------------------------------------- 9 education: the college steps
s = layer(9, -.74, 80); s.rect(0, 0, 2.8, .5, LG); s.cloud(-1.0, 1.15, .55, WHITE); s.cloud(1.02, 1.0, .6, WHITE)
s.rect(-1.0, .4, .04, .8, WHITE, -1); s.rect(1.02, .4, .04, .7, WHITE, -1)
for x in (-1.15, 1.15): s.tree(x, .2, 1.1, GREEN, 0)
s = layer(9, -.46, 82)
s.rect(0, 0, 1.9, .9, ORANGE); s.rect(0, .12, 1.0, .82, CREAM, 1); s.poly([(-.6, .92), (.6, .92), (0, 1.26)], CREAM, 1); s.poly([(-.42, .96), (.42, .96), (0, 1.18)], RED, 2); s.text('LJ', 0, .98, .15, WHITE, 3)
for i in range(4): x = -.42+i*.28; s.rect(x, .12, .1, .74, WHITE, 3); s.rect(x, .84, .15, .05, GREY, 4); s.rect(x, .12, .15, .05, GREY, 4)
s.arch(0, .12, .2, .48, BROWN, 2); s.rect(0, .08, 1.96, .06, GREY, 2)
for sx in (-1, 1):
    for i in range(2):
        for r in range(2): s.arch(sx*(.62+i*.2), .18+r*.36, .12, .24, TEAL, 1)
s.arch(0, 1.2, .34, .34, TEAL, 0); s.rect(0, 1.5, .02, .2, INK, 0)
s = layer(9, .06, 83)                                                # ranks: higher step, better rank
for x, h, c, t in ((-.78, .6, PINK, '5'), (-.26, .72, YEL, '4'), (.26, .72, SKY, '4'), (.78, .4, LIL, '8')):
    s.rect(x, 0, .48, h, c, 0); s.rect(x, h-.045, .52, .06, WHITE, 1); s.text(t, x-.045, h/2-.1, .27, INK, 1); s.text('th', x+.1, h/2, .11, INK, 1, RASA)
s = layer(9, .4, 82, -1); s.hill(.07, .015, 0, GREEN, 0, 1, 1.3)
for i in range(9): x = -1.16+i*.29; s.circ(x, .1, .04, [WHITE, PINK, YEL][i % 3], 1, 14)
s = rider(9, 0, .86, .1); s.poly([(-.3, .1), (0, .0), (.3, .1), (0, .2)], INK, 1); s.poly([(-.16, .06), (0, .0), (.16, .06), (.16, -.06), (0, -.1), (-.16, -.06)], NAVY, 0); s.line((.24, .1), (.25, -.06), .015, YEL, 2); s.circ(.25, -.08, .03, YEL, 2, 10)
# ---------------------------------------------------------------- 10 contact: the letterbox
s = layer(10, -.74, 80); s.circ(.62, 1.22, .3, YEL, 0); s.circ(.72, 1.28, .24, '#ffdf7a', 1); s.rect(.62, .3, .04, .7, WHITE, -1); s.rect(0, 0, 2.7, .55, '#3f4aa0', 0); s.hill(.62, .1, 1, '#5563c4', 1, 1, 1.4)
for i in range(7): x = -1.2+i*.4; s.star(x, .42+.1*(i % 2), .04, WHITE, 2, 4, .35)
s = layer(10, -.44, 82)
for x, w, h, c in ((-1.0, .5, .62, ORANGE), (-.5, .42, .82, TEAL), (.5, .44, .7, PINK), (1.0, .5, .9, BLUE)):
    s.rect(x, 0, w, h, c); s.poly([(x-w/2-.05, h), (x+w/2+.05, h), (x, h+.24)], INK if c != BLUE else RED, 1)
    for i in range(2):
        for r in range(2): s.rect(x-w*.22+i*w*.44, .12+r*.3, .11, .15, YEL if (i+r) % 2 == 0 else CREAM, 1)
s = layer(10, .0, 84)                                                # pillar box
s.rect(0, 0, .62, .1, INK, 0, .02); s.rect(0, .08, .52, .86, RED, 1); s.rect(0, .9, .62, .09, '#b3202a', 2, .02); s.poly([(.29*math.cos(math.pi*i/16), .98+.2*math.sin(math.pi*i/16)) for i in range(17)], RED, 1)
s.rect(0, .72, .36, .06, INK, 2, .02); s.rect(0, .32, .32, .28, WHITE, 2, .02); s.text('POST', 0, .41, .12, RED, 3, RASA); s.rect(0, .16, .54, .05, '#b3202a', 2)
s = layer(10, .34, 82, -1); s.hill(.1, .02, 0, GREEN, 0, 1, 1.3)
for i in range(8): x = -1.1+i*.31; s.circ(x, .16, .1, '#2f9d5f', 1)
def envelope(s, k, c): s.rect(0, -.13*k, .4*k, .26*k, WHITE, 0, .01); s.poly([(-.2*k, .13*k), (.2*k, .13*k), (0, -.02*k)], c, 1); s.circ(0, .0, .03*k, YEL, 2, 12)
for x, y, z, k, c in ((-.62, 1.25, .1, .95, PINK), (.12, 1.55, .0, .8, SKY), (.72, .95, .3, .85, ORANGE), (-.2, .9, .35, .6, LG)): envelope(rider(10, x, y, z), k, c)
# floating extras
coin(rider(6, .1, 1.18, .0), 0, 0, .17); coin(rider(6, -.5, 1.35, .05), 0, 0, .12); coin(rider(6, .62, 1.3, .1), 0, 0, .13)
for x, y, c in ((-.95, 1.05, ORANGE), (.95, 1.2, YEL)): rider(4, x, y, .15).star(0, 0, .13, c)

import json
meta = {'layers': [], 'riders': []}
for i, (k, z, phi, g, s) in enumerate(LAYERS):
    s.obj(f'L{i}', -1); s.obj(f'R{i}', 1); meta['layers'].append([k, z, phi, g])
for i, (k, x, y, z, s) in enumerate(RIDERS): s.obj(f'P{i}'); meta['riders'].append([k, x, y, z])
json.dump(meta, open(OUT+'/spreads.json', 'w'))

# ---------------------------------------------------------------- the bound book. Each half: x from the spine, y outwards from the page
PW, PD, H = 1.7, 2.1, .17
def mat(name, col, rough, metal=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(col), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; return m
CLOTH, GOLD, EDGE, RIB = mat('cloth', '#b3202a', .8), mat('gold', '#ffcf5a', .28, 1), mat('edge', '#f3e6cc', .9), mat('ribbon', '#ffc629', .6)
def solid(name, pts, y0, y1, m, sg, bevel=.0):
    """Prism over an x-z outline, between heights y0 and y1."""
    n = len(pts); v = [W3(x, sg*y, z) for y in (y0, y1) for x, z in pts]; me = bpy.data.meshes.new(name); me.from_pydata(v, [], [tuple(range(n)), tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)])
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', profile=.5)
    bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def join(name, obs):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = o.data.name = name; return o
def foil(body, x, z, size, sg, font=SHR, flip=False):
    cu = bpy.data.curves.new('f', 'FONT'); cu.body = body; cu.font = font; cu.size = size; cu.align_x = 'CENTER'; cu.extrude = .006; cu.bevel_depth = .003; cu.resolution_u = 4; o = bpy.data.objects.new('f', cu); bpy.context.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    for v in me.vertices:
        a, b, h = v.co; v.co = W3(x+(-a if flip else a), sg*(H+.05+h), z-b)
    me.materials.clear(); me.materials.append(GOLD); o = bpy.data.objects.new('f', me); bpy.context.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return o
def bar(x0, z0, x1, z1, sg): return solid('b', [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], H+.045, H+.056, GOLD, sg)
def half(name, sg):
    cx = PW/2+.03; hw, hd = PW/2+.07, PD/2+.07
    obs = [solid('board', [(cx+a, b) for a, b in rr(0, -hd, 2*hw, 2*hd, .05)], H, H+.05, CLOTH, sg, .008)]
    sp = [(-.05-.05*math.sin(math.pi/2*i/8), (H+.05)*math.cos(math.pi/2*i/8)) for i in range(9)]      # half of the rounded spine
    v = [W3(x, sg*y, z) for z in (-hd, hd) for x, y in [(.0, H+.05)]+sp+[(-.06, 0), (.0, 0)]]; n = len(v)//2; me = bpy.data.meshes.new('sp'); me.from_pydata(v, [], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n)), tuple(range(n, 2*n))]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(CLOTH); o = bpy.data.objects.new('sp', me); bpy.context.collection.objects.link(o); obs.append(o)
    for i in range(9): y0 = .003+i*(H-.004)/9; obs.append(solid('pg', [(0, -PD/2+.004*(i % 2)), (PW-.006*(i % 3), -PD/2+.004*(i % 2)), (PW-.006*(i % 3), PD/2-.004*(i % 2)), (0, PD/2-.004*(i % 2))], y0, y0+(H-.004)/9*.82, EDGE, sg))
    x0, x1, z0, z1 = .14, PW-.02, -PD/2+.1, PD/2-.1
    for e, w in ((0, .022), (.05, .008)): obs += [bar(x0+e, z0+e, x1-e, z0+e+w, sg), bar(x0+e, z1-e-w, x1-e, z1-e, sg), bar(x0+e, z0+e, x0+e+w, z1-e, sg), bar(x1-e-w, z0+e, x1-e, z1-e, sg)]
    m = (x0+x1)/2
    if sg > 0:
        obs += [foil('Meet', m-.02, -.17, .52, sg), foil('Dave', m+.02, .27, .52, sg), foil('A pop-up portfolio', m, .62, .15, sg, RASA)]
        for i in range(-2, 3): st = [(m+i*.2+(.055 if j % 2 == 0 else .022)*math.sin(math.pi*j/4), -.72+(.055 if j % 2 == 0 else .022)*math.cos(math.pi*j/4)) for j in range(8)]; obs.append(solid('st', st, H+.045, H+.058, GOLD, sg))
    else: obs += [foil('The end', m, .1, .36, sg, SHR, True)]
    return join(name, obs)
half('FrontHalf', 1); half('BackHalf', -1)
rb = [(-.06+PW*.42, PD/2-.1), (.0+PW*.42, PD/2-.1), (.03+PW*.42, PD/2+.34), (-.0+PW*.42, PD/2+.29), (-.03+PW*.42, PD/2+.35)]
solid('Ribbon', rb, .001, .006, RIB, -1)
bpy.ops.export_scene.gltf(filepath=OUT+'/book.glb', export_format='GLB', export_yup=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/book.blend', compress=True)
