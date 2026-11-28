#!/usr/bin/env python3
"""
lag_bakke.py  -  3D-printbar bakke for lyskrysset
Fjøsangerveien × Lungegårdskaien / Agnes Mowinckels gate, Bergen.

Lager:
  flis_<rad><kol>.stl   bakkeplater med vegbane, fortau/øyer i relief, oppmerking
                        som riller, hull til master, sensorer og ben-skruer
  ben.stl               ett ben (print så mange som oversikten sier)
  oversikt.png          kart sett ovenfra med fliser, hull og ben

Geometrien er den samme som i gen.py (koblingsnettet), hentet fra
OpenStreetMap 27. nov 2026. Kartdata © OpenStreetMap-bidragsytere (ODbL).

Krever:  pip install shapely manifold3d numpy matplotlib
Bruk:    python3 lag_bakke.py                 (standard: 1:350, P1S)
         python3 lag_bakke.py --skala 300 --mast 8 --benhoyde 60
         python3 lag_bakke.py --help
"""
import argparse, math, os, struct
import numpy as np
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union
from shapely import affinity
import manifold3d as m3

# ------------------------------------------------------------------ argumenter
ap = argparse.ArgumentParser(description='Lag 3D-bakke for lyskrysset')
ap.add_argument('--skala', type=float, default=350, help='målestokk 1:N (standard 350)')
ap.add_argument('--utsnitt', type=float, nargs=4, default=[-38, 112, -67, 73],
                metavar=('XMIN', 'XMAX', 'YMIN', 'YMAX'), help='utsnitt i meter (origo 60.3866 N 5.3335 Ø)')
ap.add_argument('--flis', type=float, default=240, help='største flisside i mm (P1S har 256)')
ap.add_argument('--plate', type=float, default=3.5, help='tykkelse på plata under vegbanen, mm')
ap.add_argument('--fortau', type=float, default=1.5, help='hvor mye fortau/øyer stikker opp over vegen, mm')
ap.add_argument('--rille', type=float, default=0.4, help='dybde på oppmerkingsriller, mm (0 = ingen)')
ap.add_argument('--mast', type=float, default=6.5, help='hull til mast, diameter mm')
ap.add_argument('--sensor', type=float, default=7.0, help='hull til sensor, diameter mm')
ap.add_argument('--utrykning', action='store_true', help='ta med hull til utrykningslampa (sør-armen)')
ap.add_argument('--benhoyde', type=float, default=50, help='høyde under plata (plass til elektronikk), mm')
ap.add_argument('--skrue', type=float, default=3.4, help='skruehull for ben (M3 = 3.4)')
ap.add_argument('--portal-l4', type=float, default=0, help='L4 henger i en portal: lengde på øverste bjelke mellom hjørneklossene, mm (0 = vanlig mast)')
ap.add_argument('--portal-kloss', type=float, default=15, help='bredde på hjørneklossene i portalen, mm (bena står midt under dem)')
ap.add_argument('--portal-ben', type=float, default=14, help='portalbenets tverrmål (kvadratisk), mm. Hullet blir 0,4 mm større')
ap.add_argument('--portal-roter', type=float, default=0, help='ekstra rotasjon (grader) rundt origo i *_portal_origo-filene, f.eks. 180 for å snu')
ap.add_argument('--portal-origo', choices=['midt', 'hoyre'], default='midt', help='origo i *_portal_origo-filene: midt i portalen, eller i benet på +X-siden (det andre benet havner på -X)')
ap.add_argument('--bare-fusion', action='store_true', help='lag bare STEP + DXF (ingen fliser, ben eller STL). Nyttig i stor målestokk')
ap.add_argument('--fusion', action='store_true', help='lag også STEP (solid) og DXF (2D-skisse) til Fusion 360. Krever cadquery og ezdxf')
ap.add_argument('--ut', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stl'), help='mappe for filene')
A = ap.parse_args()
if A.bare_fusion:
    A.fusion = True
    A.flis = 1e9          # ingen oppdeling: hele bakken er én flate

# ------------------------------------------------------------------ OSM-geometri (fra gen.py)
# meter, x mot øst, y mot nord. (antall felt, polylinje i kjøreretning)
OSM = {
    'sb_n':   (3, [(-25, 122), (-19, 112), (-14, 104), (-12, 99), (-5, 86)]),
    'sb_app': (4, [(-5, 86), (0, 74), (3, 65), (6, 57), (10, 46), (13, 34), (19, 14), (23, -1), (24, -6)]),
    'sb_s':   (3, [(24, -6), (27, -18), (28, -23), (33, -42), (37, -56), (43, -80), (49, -105)]),
    'nb_s':   (4, [(78, -134), (72, -124), (69, -116), (66, -108), (63, -98), (61, -88), (55, -63)]),
    'nb_app': (3, [(55, -63), (49, -45), (45, -29), (44, -26), (42, -16), (39, -5), (38, 2)]),
    'nb_n':   (3, [(38, 2), (36, 8), (34, 17), (28, 41), (25, 53), (21, 64), (17, 76), (13, 85), (6, 98), (0, 108)]),
    'nb_slip': (1, [(55, -63), (55, -45), (55, -39), (55, -36), (57, -31), (59, -24), (62, -18), (65, -13), (69, -9), (74, -5), (83, -1)]),
    'lk_in':  (3, [(132, 30), (126.4, 22), (118.8, 20.7), (112, 15.6), (108, 14), (100, 13), (64, 7)]),
    'lk_left': (2, [(64, 7), (56, 5), (52, 5), (38, 2), (23, -1)]),
    'lk_slip': (1, [(64, 7), (55, 8), (52, 8), (44, 9), (40, 11), (34, 17)]),
    'lk_out': (1, [(24, -6), (39, -5), (53, -4), (65, -3), (83, -1)]),
    'lk_out2': (2, [(83, -1), (95, 0.5), (107.5, 3.9), (112, 5.6), (115.9, 7.4), (119.4, 9.8), (123.7, 13.7), (130, 22)]),
    'am_in':  (1, [(-26, -12), (-23, -13), (-16, -15), (-10, -16), (-3, -15), (7, -13), (11, -11), (15, -10), (19, -8), (21, -7), (24, -6)]),
    'am_bus': (1, [(23, -1), (17, -2), (12, -3), (4, -6), (-4, -8), (-12, -9), (-16, -9), (-21, -10), (-26, -12)]),
    'am_w':   (2, [(-26, -12), (-31, -13), (-34, -14), (-53, -16), (-58, -18), (-62, -19), (-65, -21), (-69, -24), (-73, -28), (-75, -30)]),
}
MINOR = [
    [(-37.2, 64.3), (-34.6, 45.7), (-28.0, 0.3), (-27.6, -1.4), (-26.7, -6.9), (-26.1, -9.5), (-25.6, -11.7),
     (-25.1, -13.8), (-22.8, -23.9), (-22.1, -29.0), (-21.6, -33.2), (-18.4, -59.8), (-16, -100)],   # Vestre Strømkaien
    [(-22.8, -23.9), (-19.4, -20.9), (-16.1, -18.5), (-10.1, -15.9)],
    [(-1.1, -59.1), (1.9, -48.1), (5.0, -38.5), (8.5, -36.0), (13.2, -34.8), (17.7, -35.0), (21.2, -36.1), (33.2, -42.4)],
]
TRAM = [
    [(-73.9, -100), (-73.9, -54.0), (-74.3, -50.8), (-74.7, -45.8), (-74.6, -42.0), (-74.0, -37.6), (-73.3, -35.2), (-71.7, -31.5),
     (-70.2, -28.7), (-68.3, -26.6), (-66.1, -24.6), (-64.2, -23.0), (-61.1, -21.2), (-57.0, -19.5), (-52.1, -18.4),
     (-33.2, -15.6), (-30.3, -15.2), (-27.9, -14.7), (-25.1, -13.8), (-23.2, -13.0), (-21.8, -12.5), (-19.0, -11.0),
     (-16.0, -9.0), (-13.0, -6.4), (-10.9, -4.0), (-8.8, -1.0), (-6.9, 2.2), (-5.3, 5.4), (-4.4, 8.7), (-3.9, 11.7),
     (-3.6, 15.1), (-3.6, 19.2), (-4.1, 24.4), (-8.3, 51.9), (-15, 100)],
    [(-78, -100), (-76.8, -56.3), (-78.1, -48.1), (-78.4, -44.5), (-78.6, -41.2), (-78.5, -38.3), (-78.2, -36.3),
     (-77.8, -34.3), (-77.0, -32.1), (-75.1, -27.7), (-73.6, -25.6), (-71.7, -23.4), (-69.8, -21.5), (-66.5, -19.1),
     (-62.8, -17.1), (-58.1, -15.6), (-52.9, -14.6), (-34.0, -11.7), (-31.0, -11.1), (-28.8, -10.4), (-26.1, -9.5),
     (-23.1, -8.1), (-20.2, -6.3), (-17.4, -4.1), (-14.5, -1.1), (-12.4, 1.5), (-10.7, 4.1), (-9.4, 7.0), (-8.6, 9.6),
     (-7.9, 12.4), (-7.4, 15.5), (-7.4, 19.2), (-7.7, 24.2), (-10.1, 40.1), (-12.2, 53.8), (-19, 100)],
]
ZEBRA = [((28, -23), 'sb_s'), ((44, -26), 'nb_app'), ((62, -18), 'nb_slip'), ((52, 8), 'lk_slip'),
         ((52, 5), 'lk_left'), ((53, -4), 'lk_out'), ((-31, -13.5), 'am_w')]
# (vei, stopp-punkt, {klynge: felt-indeks fra venstre}, {klynge: lampeside})
APP = [
    ('sb_app', (19, 14), {2: 0, 1: 2}, {1: 'R', 2: 'L'}),
    ('nb_app', (45, -29), {4: 1}, {4: 'R'}),
    ('nb_slip', (59, -24), {3: 0}, {3: 'R'}),
    ('lk_left', (56, 5), {6: 0.5}, {6: 'L'}),
    ('lk_slip', (55, 8), {5: 0}, {5: 'R'}),
    ('am_in', (15, -10), {8: -0.25, 7: 0.25}, {7: 'R', 8: 'L'}),
]
KRYSSFLATE = [(17, 4), (37, 9), (44, -7), (40, -9), (21, -10)]
UTRYKNING = (60.5, -50)      # gjetning fra koblingsnettet, ikke bestemt
LW = 3.3                     # feltbredde, m


def _dir(pts, i):
    if i == 0:
        (x0, y0), (x1, y1) = pts[0], pts[1]
    elif i == len(pts) - 1:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
    else:
        (x0, y0), (x1, y1) = pts[i - 1], pts[i + 1]
    d = math.hypot(x1 - x0, y1 - y0)
    return (x1 - x0) / d, (y1 - y0) / d


def offset(pts, d):
    return [(x + _dir(pts, i)[1] * d, y - _dir(pts, i)[0] * d) for i, (x, y) in enumerate(pts)]


def at(pts, q, back=0.0):
    best = None
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        t = max(0, min(1, ((q[0] - x0) * dx + (q[1] - y0) * dy) / (L * L)))
        px, py = x0 + t * dx, y0 + t * dy
        dd = math.hypot(px - q[0], py - q[1])
        if best is None or dd < best[0]:
            best = (dd, px - dx / L * back, py - dy / L * back, dx / L, dy / L)
    return (best[1], best[2]), (best[3], best[4])


# ------------------------------------------------------------------ 2D i meter
X0, X1, Y0, Y1 = A.utsnitt
K = 1000.0 / A.skala                         # mm per meter
mmw = lambda w_m, minimum: max(w_m * K, minimum) / K   # bredde i m, men aldri tynnere enn minimum mm

veg = [LineString(p).buffer(n * LW / 2 + 0.3, cap_style=2, join_style=1) for n, p in OSM.values()]
# der vegbiter møtes: fyll skjøten med det konvekse skallet av endekantene, så overgangen blir jevn
ender = {}
for n, p in OSM.values():
    for idx in (0, len(p) - 1):
        (ux, uy), w = _dir(p, idx), n * LW / 2 + 0.3
        x, y = p[idx]
        ender.setdefault(p[idx], []).append(LineString([(x + uy * w, y - ux * w), (x - uy * w, y + ux * w)]))
veg += [unary_union(ls).convex_hull for ls in ender.values() if len(ls) > 1]
veg += [LineString(p).buffer(3.0, join_style=1) for p in MINOR]
veg += [LineString(p).buffer(1.6, join_style=1) for p in TRAM]        # sporvegen ligger i vegnivå
veg.append(Polygon(KRYSSFLATE))
VEG = unary_union(veg)

# oppmerking (riller i vegbanen)
rill = []
lw = mmw(0.15, 0.8)
for n, p in OSM.values():                    # stiplede feltlinjer, 3 m strek / 6 m mellomrom
    for i in range(1, n):
        L = LineString(offset(p, (-n / 2 + i) * LW))
        s = 0.0
        while s < L.length:
            from shapely.ops import substring
            rill.append(substring(L, s, min(s + 3, L.length)).buffer(lw / 2, cap_style=2))
            s += 9
STOPP, LAMPER, SENSORER = [], {}, {}
for k, q, lanes, side in APP:
    n, p = OSM[k]
    (x, y), (ux, uy) = at(p, q)
    w = n * LW / 2
    STOPP.append(LineString([(x + uy * w, y - ux * w), (x - uy * w, y + ux * w)]).buffer(mmw(0.5, 1.2) / 2, cap_style=2))
    for kl, li in lanes.items():
        off = -w + (li + 0.5) * LW if n > 1 else li * LW * 1.6
        (sx, sy), _ = at(p, q, back=6.5)
        SENSORER[kl] = (sx + uy * off, sy - ux * off)
    for kl, s in side.items():
        d = (w + 2.6) * (1 if s == 'R' else -1)
        (mx, my), _ = at(p, q, back=-0.5)
        LAMPER[kl] = (mx + uy * d, my - ux * d)
# feltlinjene stopper ved stopplinja: fjern striper inne i selve krysset
KRYSS = unary_union(STOPP).convex_hull.buffer(0.5)
rill = [r.difference(KRYSS) for r in rill]
rill += STOPP
# Østfra deler feltene seg bare 8 m før stopplinja, så S5 og S6 legges i de tre feltene
# på Lungegårdskaien før delingen: S5 i høyresvingfeltet, S6 midt mellom de to venstrefeltene.
n, p = OSM['lk_in']
(x, y), (ux, uy) = at(p, (68, 7.6))
for kl, li in ((5, 2), (6, 0.5)):
    off = -n * LW / 2 + (li + 0.5) * LW
    SENSORER[kl] = (x + uy * off, y - ux * off)
for q, k in ZEBRA:                           # gangfelt: striper på tvers av vegen
    n, p = OSM[k]
    (x, y), (ux, uy) = at(p, q)
    w = n * LW / 2
    sw = mmw(0.5, 1.2)
    t = -w + sw
    while t < w - sw / 2:
        c = (x + uy * t, y - ux * t)
        rill.append(LineString([(c[0] - ux * 1.5, c[1] - uy * 1.5), (c[0] + ux * 1.5, c[1] + uy * 1.5)]).buffer(sw / 2, cap_style=2))
        t += 2 * sw
for p in TRAM:                               # skinner
    for d in (-0.72, 0.72):
        rill.append(LineString(offset(p, d)).buffer(mmw(0.1, 0.8) / 2, cap_style=2))
RILLER = unary_union(rill).intersection(VEG)

# hull (meter -> radius i meter)
HULL = [('mast', f'L{k}', xy, A.mast / 2 / K) for k, xy in sorted(LAMPER.items())]
HULL += [('sensor', f'S{k}', xy, A.sensor / 2 / K) for k, xy in sorted(SENSORER.items())]
if A.utrykning:
    HULL.append(('mast', 'U', UTRYKNING, A.mast / 2 / K))

# L4-portal: to kvadratiske hull til bena, på tvers av Fjøsangerveien nordgående ved stopplinja.
# Portalen flyttes langs vegen til begge bena står på fortau/terreng, ikke i vegbanen.
PORTAL = None          # (senter x, y i meter, vinkel på bjelken i grader, [ben (x, y)], halv sidelengde hull i m)
if A.portal_l4 > 0:
    HULL = [h for h in HULL if h[1] != 'L4']
    halv = (A.portal_l4 / 2 + A.portal_kloss / 2) / K
    hs = (A.portal_ben + 0.4) / 2 / K
    n, p = OSM['nb_app']
    for back in [b * 0.5 for b in range(0, 40)] + [-b * 0.5 for b in range(1, 10)]:
        (cx, cy), (ux, uy) = at(p, (45, -29), back=-0.5 + back)
        ben = [(cx + uy * halv * sg, cy - ux * halv * sg) for sg in (1, -1)]
        fot = [affinity.rotate(box(bx - hs, by - hs, bx + hs, by + hs), math.degrees(math.atan2(-ux, uy)), origin=(bx, by)) for bx, by in ben]
        if all(not VEG.buffer(0.3).intersects(f) for f in fot):
            PORTAL = ((cx, cy), math.degrees(math.atan2(-ux, uy)), ben, hs, fot, back)
            break
    if PORTAL is None:
        raise SystemExit('Fant ingen plass der begge portalbena står utenfor vegen')
    print(f'L4-portal: {back:.1f} m før stopplinja, bena {2 * halv:.1f} m ({2 * halv * K:.0f} mm) fra hverandre')


# ------------------------------------------------------------------ til mm og fliser
def to_mm(g):
    return affinity.affine_transform(g, [K, 0, 0, K, -X0 * K, -Y0 * K])


W, H = (X1 - X0) * K, (Y1 - Y0) * K
NX, NY = math.ceil(W / A.flis), math.ceil(H / A.flis)
TW, TH = W / NX, H / NY
SKRUE_INN = 8.0                              # skruehull så langt inn fra fliskanten (mm)

veg_mm = to_mm(VEG).buffer(0.1).buffer(-0.1).simplify(0.02)
rill_mm = to_mm(RILLER).intersection(veg_mm.buffer(-0.4)).simplify(0.02)   # riller holder seg litt unna fortauskanten
hull_mm = [(t, n, (xy[0] - X0) * K, (xy[1] - Y0) * K, r * K) for t, n, xy, r in HULL]
skruer = []
for i in range(NX):
    for j in range(NY):
        for cx in (i * TW + SKRUE_INN, (i + 1) * TW - SKRUE_INN):
            for cy in (j * TH + SKRUE_INN, (j + 1) * TH - SKRUE_INN):
                skruer.append((cx, cy))
portal_mm = [to_mm(f) for f in PORTAL[4]] if PORTAL else []
if A.bare_fusion:
    skruer = []
alle_hull = unary_union([Point(x, y).buffer(r, 48) for _, _, x, y, r in hull_mm] + portal_mm)

# advarsel hvis et hull havner på en skjøt
for t, n, x, y, r in hull_mm:
    for sx in [i * TW for i in range(1, NX)]:
        if abs(x - sx) < r + 2:
            print(f'ADVARSEL: {n} ligger {abs(x - sx):.1f} mm fra en skjøt')
    for sy in [j * TH for j in range(1, NY)]:
        if abs(y - sy) < r + 2:
            print(f'ADVARSEL: {n} ligger {abs(y - sy):.1f} mm fra en skjøt')


def cs(geom):
    """shapely (Multi)Polygon -> manifold CrossSection"""
    if geom.is_empty:
        return None
    polys = [geom] if geom.geom_type == 'Polygon' else [g for g in getattr(geom, 'geoms', []) if g.geom_type == 'Polygon']
    contours = []
    for p in polys:
        if p.area < 1e-4:
            continue
        ext = np.array(p.exterior.coords[:-1])
        if Polygon(ext).exterior.is_ccw is False:
            ext = ext[::-1]
        contours.append(ext)
        for r in p.interiors:
            ri = np.array(r.coords[:-1])
            contours.append(ri if not Polygon(ri).exterior.is_ccw else ri[::-1])
    return m3.CrossSection(contours, m3.FillRule.EvenOdd) if contours else None


def ekstruder(geom, z0, h):
    c = cs(geom)
    if c is None or h <= 0:
        return None
    return m3.Manifold.extrude(c, h).translate((0, 0, z0))


def skriv_stl(man, fn):
    mesh = man.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    f = np.asarray(mesh.tri_verts)
    with open(fn, 'wb') as fh:
        fh.write(b'lyskryss bakke'.ljust(80, b' '))
        fh.write(struct.pack('<I', len(f)))
        for a, b, c in f:
            p0, p1, p2 = v[a], v[b], v[c]
            nrm = np.cross(p1 - p0, p2 - p0)
            ln = np.linalg.norm(nrm)
            nrm = nrm / ln if ln else nrm
            fh.write(struct.pack('<12fH', *nrm, *p0, *p1, *p2, 0))
    return len(f)


os.makedirs(A.ut, exist_ok=True)
T, R, G = A.plate, A.fortau, min(A.rille, A.plate - 1)
NAVN_R = 'ABCDEFGH'
filer = []
for i in ([] if A.bare_fusion else range(NX)):
    for j in range(NY):
        flis = box(i * TW, j * TH, (i + 1) * TW, (j + 1) * TH)
        lag = [
            ekstruder(flis.difference(alle_hull), 0, T - G),                                  # bunn
            ekstruder(flis.difference(alle_hull).difference(rill_mm), T - G, G),              # vegbane med riller
            ekstruder(flis.difference(veg_mm).difference(alle_hull), T, R),                   # fortau, øyer, terreng
        ]
        man = m3.Manifold.batch_boolean([l for l in lag if l is not None], m3.OpType.Add)
        # senk skruehodene (M3 senkskrue)
        for x, y in skruer:
            if flis.contains(Point(x, y)):
                top = T if veg_mm.contains(Point(x, y)) else T + R
                kon = m3.Manifold.cylinder(1.8, A.skrue / 2 - 0.01, A.skrue / 2 + 1.8, 32).translate((x, y, top - 1.8))
                gjennom = m3.Manifold.cylinder(top + 2, A.skrue / 2, A.skrue / 2, 32).translate((x, y, -1))
                man = man - gjennom - kon - m3.Manifold.cylinder(1, A.skrue / 2 + 1.8, A.skrue / 2 + 1.8, 32).translate((x, y, top - 0.001))
        man = man.simplify(0.005).translate((-i * TW, -j * TH, 0))   # hver flis starter i origo
        navn = f'flis_{NAVN_R[NY - 1 - j]}{i + 1}.stl'  # A = nordligste rad, 1 = vestligste kolonne
        n = skriv_stl(man, os.path.join(A.ut, navn))
        filer.append(navn)
        print(f'{navn}: {TW:.1f} × {TH:.1f} mm, {n} trekanter')

# ------------------------------------------------------------------ ben
# Kryssformet søyle med fot og topp-pute. Puta har 4 M3-hull i ±8 mm, slik at ett ben
# under en flisskjøt holder alle flisene som møtes der. Printes stående, uten support.
P_S, FOT, ARM = 2 * SKRUE_INN + 18, 40.0, 3.0
pute = m3.Manifold.cube((P_S, P_S, 4), True).translate((0, 0, A.benhoyde - 2))
fot = m3.Manifold.cube((FOT, FOT, 3), True).translate((0, 0, 1.5))
sh = A.benhoyde - 7
kryss = (m3.Manifold.cube((P_S - 2, ARM, sh), True) + m3.Manifold.cube((ARM, P_S - 2, sh), True)).translate((0, 0, 3 + sh / 2))
ben = pute + fot + kryss
for dx in (-SKRUE_INN, SKRUE_INN):
    for dy in (-SKRUE_INN, SKRUE_INN):
        ben = ben - m3.Manifold.cylinder(10, A.skrue / 2, A.skrue / 2, 32, True).translate((dx, dy, A.benhoyde - 2))
if not A.bare_fusion:
    skriv_stl(ben, os.path.join(A.ut, 'ben.stl'))
# hvor benene står: på hvert flishjørne-punkt, flyttet inn under plata langs ytterkanten
BEN = []
for i in range(NX + 1):
    for j in range(NY + 1):
        x = i * TW + (2 * SKRUE_INN if i == 0 else -2 * SKRUE_INN if i == NX else 0)
        y = j * TH + (2 * SKRUE_INN if j == 0 else -2 * SKRUE_INN if j == NY else 0)
        BEN.append((x, y))
if not A.bare_fusion:
    print(f'ben.stl: print {len(BEN)} stk, {A.benhoyde:.0f} mm høye')

# ------------------------------------------------------------------ Fusion 360: STEP + DXF
if A.fusion:
    import cadquery as cq, ezdxf

    def polys(g):
        return [g] if g.geom_type == 'Polygon' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']

    def solid(geom, z0, h):
        """shapely-flate -> liste med cadquery-solider, ekstrudert h mm fra z0"""
        out = []
        for p in polys(geom.simplify(0.05)):
            if p.area < 0.05:
                continue
            ytre = cq.Wire.makePolygon([cq.Vector(x, y, z0) for x, y in p.exterior.coords[:-1]], close=True)
            indre = [cq.Wire.makePolygon([cq.Vector(x, y, z0) for x, y in r.coords[:-1]], close=True) for r in p.interiors]
            out.append(cq.Solid.extrudeLinear(cq.Face.makeFromWires(ytre, indre), cq.Vector(0, 0, h)))
        return out

    def step_kropp(omr, skrue_pkt):
        deler = solid(omr, 0, T - G) + solid(omr.difference(rill_mm), T - G, G) + solid(omr.difference(veg_mm), T, R)
        kropp = deler[0].fuse(*deler[1:]).clean()
        kutt = []
        for t, n, x, y, r in hull_mm:
            if omr.buffer(r).contains(Point(x, y)):
                kutt.append(cq.Solid.makeCylinder(r, T + R + 2, cq.Vector(x, y, -1)))
        for x, y in skrue_pkt:
            top = T if veg_mm.contains(Point(x, y)) else T + R
            kutt.append(cq.Solid.makeCylinder(A.skrue / 2, top + 2, cq.Vector(x, y, -1)))
            kutt.append(cq.Solid.makeCone(A.skrue / 2, A.skrue / 2 + 1.8, 1.8, cq.Vector(x, y, top - 1.8)))
            kutt.append(cq.Solid.makeCylinder(A.skrue / 2 + 1.8, 1, cq.Vector(x, y, top - 0.001)))
        for f in portal_mm:
            if omr.intersects(f):
                kutt += solid(f, -1, T + R + 2)
        if kutt:
            kropp = kropp.cut(*kutt).clean()
        return kropp

    # hele bakken som én solid (uten skjøter), og hver flis for seg
    hel = step_kropp(box(0, 0, W, H), [])
    cq.exporters.export(cq.Workplane().add(hel), os.path.join(A.ut, 'bakke_hel.step'))
    print('bakke_hel.step skrevet')
    if PORTAL:
        pcx, pcy = to_mm(Point(PORTAL[0])).coords[0]
        dx = -(A.portal_l4 / 2 + A.portal_kloss / 2) if A.portal_origo == 'hoyre' else 0
        hp = (hel.translate(cq.Vector(-pcx, -pcy, 0)).rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), -PORTAL[1] + A.portal_roter)
              .translate(cq.Vector(dx, 0, 0)))
        cq.exporters.export(cq.Workplane().add(hp), os.path.join(A.ut, 'bakke_hel_portal_origo.step'))
        print('bakke_hel_portal_origo.step skrevet (origo midt i L4-portalen, bjelken langs X)')
    for i in ([] if A.bare_fusion else range(NX)):
        for j in range(NY):
            flis = box(i * TW, j * TH, (i + 1) * TW, (j + 1) * TH)
            k = step_kropp(flis, [s_ for s_ in skruer if flis.contains(Point(s_))]).translate(cq.Vector(-i * TW, -j * TH, 0))
            navn = f'flis_{NAVN_R[NY - 1 - j]}{i + 1}.step'
            cq.exporters.export(cq.Workplane().add(k), os.path.join(A.ut, navn))
            print(navn, 'skrevet')


    # benet som STEP også
    bs = None if A.bare_fusion else (cq.Workplane().box(FOT, FOT, 3, centered=(True, True, False))
          .union(cq.Workplane().box(P_S - 2, ARM, sh, centered=(True, True, False)).translate((0, 0, 3)))
          .union(cq.Workplane().box(ARM, P_S - 2, sh, centered=(True, True, False)).translate((0, 0, 3)))
          .union(cq.Workplane().box(P_S, P_S, 4, centered=(True, True, False)).translate((0, 0, A.benhoyde - 4)))
          .faces('>Z').workplane().pushPoints([(dx, dy) for dx in (-SKRUE_INN, SKRUE_INN) for dy in (-SKRUE_INN, SKRUE_INN)])
          .hole(A.skrue, 10))
    if bs is not None:
        cq.exporters.export(bs, os.path.join(A.ut, 'ben.step'))
        print('ben.step skrevet')

    # DXF: 2D-tegning i mm med lag, til å legge inn som skisse.
    # bakke_skisse.dxf har origo i sørvest-hjørnet. bakke_skisse_portal_origo.dxf har origo midt
    # i L4-portalen og bjelken langs X-aksen, så den legger seg rett under portalen i Fusion.
    def lag_dxf(fn, tf):
        doc = ezdxf.new('R2010', setup=True)
        doc.units = ezdxf.units.MM
        msp = doc.modelspace()
        for navn, farge in [('KANT', 7), ('FLISER', 1), ('VEG', 8), ('OPPMERKING', 2), ('MAST', 30), ('SENSOR', 5),
                            ('SKRUER', 3), ('PORTAL_L4', 6), ('TEKST', 7)]:
            doc.layers.add(navn, color=farge)

        def pl(g, lag):
            for p in polys(tf(g)):
                for ring in [p.exterior, *p.interiors]:
                    msp.add_lwpolyline(list(ring.coords), close=True, dxfattribs={'layer': lag})

        def pt(x, y):
            return tf(Point(x, y)).coords[0]

        pl(box(0, 0, W, H), 'KANT')
        for i in range(1, NX):
            msp.add_line(*tf(LineString([(i * TW, 0), (i * TW, H)])).coords, dxfattribs={'layer': 'FLISER'})
        for j in range(1, NY):
            msp.add_line(*tf(LineString([(0, j * TH), (W, j * TH)])).coords, dxfattribs={'layer': 'FLISER'})
        pl(veg_mm.intersection(box(0, 0, W, H)).simplify(0.05), 'VEG')
        pl(rill_mm.intersection(box(0, 0, W, H)).simplify(0.05), 'OPPMERKING')
        for t, n, x, y, r in hull_mm:
            cx, cy = pt(x, y)
            msp.add_circle((cx, cy), r, dxfattribs={'layer': 'MAST' if t == 'mast' else 'SENSOR'})
            msp.add_text(n, height=3, dxfattribs={'layer': 'TEKST'}).set_placement((cx + r + 1, cy + r))
        for x, y in skruer:
            msp.add_circle(pt(x, y), A.skrue / 2, dxfattribs={'layer': 'SKRUER'})
        if PORTAL:
            for f in portal_mm:
                pl(f, 'PORTAL_L4')
            b0, b1 = [to_mm(Point(b)).coords[0] for b in PORTAL[2]]
            msp.add_line(pt(*b0), pt(*b1), dxfattribs={'layer': 'PORTAL_L4'})
            cx, cy = pt(*to_mm(Point(PORTAL[0])).coords[0])
            msp.add_circle((cx, cy), 1, dxfattribs={'layer': 'PORTAL_L4'})
            msp.add_text('L4-portal', height=3, dxfattribs={'layer': 'TEKST'}).set_placement((cx + 2, cy + 2))
        doc.saveas(os.path.join(A.ut, fn))
        print(fn, 'skrevet')

    lag_dxf('bakke_skisse.dxf', lambda g: g)
    if PORTAL:
        pcx, pcy = to_mm(Point(PORTAL[0])).coords[0]
        lag_dxf('bakke_skisse_portal_origo.dxf',
                lambda g: affinity.translate(affinity.rotate(affinity.translate(g, -pcx, -pcy), -PORTAL[1] + A.portal_roter, origin=(0, 0)),
                                             -(A.portal_l4 / 2 + A.portal_kloss / 2) if A.portal_origo == 'hoyre' else 0, 0))

# ------------------------------------------------------------------ oversikt.png
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Rectangle, Circle


def tegn(ax, g, **kw):
    for p in ([g] if g.geom_type == 'Polygon' else getattr(g, 'geoms', [])):
        if p.geom_type != 'Polygon':
            continue
        ax.add_patch(MP(np.array(p.exterior.coords), closed=True, **kw))
        for r in p.interiors:
            ax.add_patch(MP(np.array(r.coords), closed=True, fc='#d9d4c7', ec='none'))


fig, ax = plt.subplots(figsize=(11, 11 * H / W + 0.6), dpi=130)
ax.add_patch(Rectangle((0, 0), W, H, fc='#d9d4c7', ec='none'))
tegn(ax, veg_mm.intersection(box(0, 0, W, H)), fc='#55585e', ec='none')
tegn(ax, rill_mm.intersection(box(0, 0, W, H)), fc='#f2f2f2', ec='none')
for x, y in BEN:
    ax.add_patch(Rectangle((x - P_S / 2, y - P_S / 2), P_S, P_S, fc='none', ec='#2f7d4f', lw=1.4, ls='--'))
for x, y in skruer:
    ax.add_patch(Circle((x, y), A.skrue / 2, fc='white', ec='black', lw=.6))
for t, n, x, y, r in hull_mm:
    ax.add_patch(Circle((x, y), r, fc='#e0a200' if t == 'mast' else '#2a7fd4', ec='black', lw=.8))
    ax.text(x + r + 1.2, y + r + 0.5, n, fontsize=8, weight='bold')
if PORTAL:
    for f in portal_mm:
        ax.add_patch(MP(np.array(f.exterior.coords), closed=True, fc='#b04fc0', ec='black', lw=.8))
    (x0_, y0_), (x1_, y1_) = [to_mm(Point(b)).coords[0] for b in PORTAL[2]]
    ax.plot([x0_, x1_], [y0_, y1_], color='#b04fc0', lw=2.5, alpha=.6)
    ax.text((x0_ + x1_) / 2 + 3, (y0_ + y1_) / 2 + 4, 'L4-portal', fontsize=8, weight='bold', color='#7a2a88')
for i in range(1, NX):
    ax.plot([i * TW] * 2, [0, H], color='#c0392b', lw=1.5)
for j in range(1, NY):
    ax.plot([0, W], [j * TH] * 2, color='#c0392b', lw=1.5)
for i in range(NX):
    for j in range(NY):
        ax.text(i * TW + 6, (j + 1) * TH - 14, f'{NAVN_R[NY - 1 - j]}{i + 1}', fontsize=16, color='#c0392b', weight='bold')
# elektronikkboksen (nordøst), bare som omriss
ax.add_patch(Rectangle((TW + 25, H - 160), 170, 120, fc='none', ec='#7a3fb0', lw=1.4, ls=':'))
ax.text(TW + 110, H - 100, 'elektronikk\n(under plata)', ha='center', va='center', color='#7a3fb0', fontsize=9)
ax.annotate('N', xy=(W - 15, 40), xytext=(W - 15, 12), ha='center', fontsize=12, weight='bold',
            arrowprops=dict(arrowstyle='->', lw=1.5))
ax.set_xlim(-5, W + 5); ax.set_ylim(-5, H + 5); ax.set_aspect('equal')
ax.set_title(f'Bakke 1:{A.skala:.0f}  ·  {W:.0f} × {H:.0f} mm  ·  {NX * NY} fliser à {TW:.0f} × {TH:.0f} mm  ·  '
             f'{len(BEN)} ben à {A.benhoyde:.0f} mm\ngult = mast ({A.mast} mm), blått = sensor ({A.sensor} mm), '
             f'hvitt = M3-skrue til ben, stiplet grønt = ben', fontsize=10)
ax.set_xlabel('mm  ·  Kartdata © OpenStreetMap-bidragsytere (ODbL)')
fig.tight_layout()
fig.savefig(os.path.join(A.ut, 'oversikt.png'))
print('oversikt.png skrevet')
