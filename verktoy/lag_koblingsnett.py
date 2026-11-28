#!/usr/bin/env python3
# Genererer koblingsnett.html for lyskrysset
# Bruk: python3 verktoy/lag_koblingsnett.py docs/koblingsnett.html
# Veigeometrien er lest ut av kart/krysset.osm (OpenStreetMap, ODbL).
import sys
OUT = sys.argv[1]

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

# ---------------------------------------------------------------- figur 1: plata
# Geometrien er hentet fra OpenStreetMap (api.openstreetmap.org, 27. nov 2026).
# Koordinater i meter: x mot øst, y mot nord, origo i 60.3866 N, 5.3335 Ø.
import math

OSM = {
    # Fjøsangerveien sørgående (vestre kjørebane), nord -> sør
    'sb_n':   (3, [(-25, 122), (-19, 112), (-14, 104), (-12, 99), (-5, 86)]),
    'sb_app': (4, [(-5, 86), (0, 74), (3, 65), (6, 57), (10, 46), (13, 34), (19, 14), (23, -1), (24, -6)]),
    'sb_s':   (3, [(24, -6), (27, -18), (28, -23), (33, -42), (37, -56), (43, -80), (49, -105)]),
    # Fjøsangerveien nordgående (østre kjørebane), sør -> nord
    'nb_s':   (4, [(78, -134), (72, -124), (69, -116), (66, -108), (63, -98), (61, -88), (55, -63)]),
    'nb_app': (3, [(55, -63), (49, -45), (45, -29), (44, -26), (42, -16), (39, -5), (38, 2)]),
    'nb_n':   (3, [(38, 2), (36, 8), (34, 17), (28, 41), (25, 53), (21, 64), (17, 76), (13, 85), (6, 98), (0, 108)]),
    'nb_slip': (1, [(55, -63), (55, -45), (55, -39), (55, -36), (57, -31), (59, -24), (62, -18), (65, -13), (69, -9), (74, -5), (83, -1)]),
    # Lungegårdskaien vestgående (inn mot krysset)
    'lk_in':  (3, [(132, 30), (126.4, 22), (118.8, 20.7), (112, 15.6), (108, 14), (100, 13), (64, 7)]),
    'lk_left': (2, [(64, 7), (56, 5), (52, 5), (38, 2), (23, -1)]),
    'lk_slip': (1, [(64, 7), (55, 8), (52, 8), (44, 9), (40, 11), (34, 17)]),
    # Lungegårdskaien østgående (ut av krysset)
    'lk_out': (1, [(24, -6), (39, -5), (53, -4), (65, -3), (83, -1)]),
    'lk_out2': (2, [(83, -1), (95, 0.5), (107.5, 3.9), (112, 5.6), (115.9, 7.4), (119.4, 9.8), (123.7, 13.7), (130, 22)]),
    # Agnes Mowinckels gate
    'am_in':  (1, [(-26, -12), (-23, -13), (-16, -15), (-10, -16), (-3, -15), (7, -13), (11, -11), (15, -10), (19, -8), (21, -7), (24, -6)]),
    'am_bus': (1, [(23, -1), (17, -2), (12, -3), (4, -6), (-4, -8), (-12, -9), (-16, -9), (-21, -10), (-26, -12)]),
    'am_w':   (2, [(-26, -12), (-31, -13), (-34, -14), (-53, -16), (-58, -18), (-62, -19), (-65, -21), (-69, -24), (-73, -28), (-75, -30)]),
}
MINOR = [
    [(-37.2, 64.3), (-34.6, 45.7), (-28.0, 0.3), (-27.6, -1.4), (-26.7, -6.9), (-26.1, -9.5), (-25.6, -11.7),
     (-25.1, -13.8), (-22.8, -23.9), (-22.1, -29.0), (-21.6, -33.2), (-18.4, -59.8), (-16, -100)],   # Vestre Strømkaien
    [(-22.8, -23.9), (-19.4, -20.9), (-16.1, -18.5), (-10.1, -15.9)],
    [(-1.1, -59.1), (1.9, -48.1), (5.0, -38.5), (8.5, -36.0), (13.2, -34.8), (17.7, -35.0), (21.2, -36.1), (33.2, -42.4)],
    [(-64, -100), (-67.4, -79.2), (-70.3, -55.5), (-72.8, -37.5), (-73.3, -35.2), (-74.6, -29.9), (-75.1, -27.7),
     (-78.8, -14.4), (-86.8, 39.2), (-95, 100)],                                                       # Lars Hilles gate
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
# gangfelt (OSM-noder med crossing=traffic_signals) og hvilken vei de krysser
ZEBRA = [((28, -23), 'sb_s'), ((44, -26), 'nb_app'), ((62, -18), 'nb_slip'), ((52, 8), 'lk_slip'),
         ((52, 5), 'lk_left'), ((53, -4), 'lk_out'), ((-31, -13.5), 'am_w')]
LW = 3.3            # feltbredde i meter
XMIN, XMAX, YMIN, YMAX = -88, 125, -95, 96
SC = 960 / (XMAX - XMIN)


def P(x, y):
    return (20 + (x - XMIN) * SC, 20 + (YMAX - y) * SC)


def _dir(pts, i):
    (x0, y0), (x1, y1) = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
    if i == 0:
        (x0, y0), (x1, y1) = pts[0], pts[1]
    elif i == len(pts) - 1:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
    d = math.hypot(x1 - x0, y1 - y0)
    return (x1 - x0) / d, (y1 - y0) / d


def offset(pts, d):
    """Forskyv en polylinje d meter til høyre for kjøreretningen."""
    out = []
    for i, (x, y) in enumerate(pts):
        ux, uy = _dir(pts, i)
        out.append((x + uy * d, y - ux * d))
    return out


def at(pts, q, back=0.0):
    """Nærmeste punkt på polylinja til q, flyttet 'back' meter mot kjøreretningen. Gir (punkt, retning)."""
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


def path(pts):
    return 'M' + 'L'.join(f'{P(x, y)[0]:.1f} {P(x, y)[1]:.1f}' for x, y in pts)


def fig_plate():
    o = []
    a = o.append
    H = 20 + (YMAX - YMIN) * SC + 20
    a(f'<svg viewBox="0 0 1000 {H:.0f}" class="fig" role="img" aria-label="Plata sett ovenfra: det ekte krysset Fjøsangerveien × Lungegårdskaien / Agnes Mowinckels gate med master, sensorer og kabler">')
    a(f'<defs><clipPath id="pl"><rect x="20" y="20" width="960" height="{H-40:.0f}" rx="10"/></clipPath></defs>')
    a(f'<rect x="20" y="20" width="960" height="{H-40:.0f}" rx="10" class="plate"/>')
    a('<g clip-path="url(#pl)">')
    # småveier og bybanen
    for p in MINOR:
        a(f'<path d="{path(p)}" class="minor"/>')
    # kjørebaner
    for k, (n, p) in OSM.items():
        cls = 'roadp bus' if k == 'am_bus' else 'roadp'
        a(f'<path d="{path(p)}" class="{cls}" style="stroke-width:{n * LW * SC + 2:.1f}"/>')
    for p in TRAM:
        a(f'<path d="{path(p)}" class="rail"/>')
        a(f'<path d="{path(p)}" class="rail-s"/>')
    # felles kryssflate mellom kjørebanene
    a(f'<path d="{path([(17, 4), (37, 9), (44, -7), (40, -9), (21, -10)])}Z" class="roadf"/>')
    # feltlinjer og kantlinjer
    for k, (n, p) in OSM.items():
        for i in range(1, n):
            a(f'<path d="{path(offset(p, (-n / 2 + i) * LW))}" class="lane"/>')
    # gangfelt
    for q, k in ZEBRA:
        n, p = OSM[k]
        (x, y), (ux, uy) = at(p, q)
        w = n * LW / 2 + .3
        x0, y0 = P(x + uy * w, y - ux * w)
        x1, y1 = P(x - uy * w, y + ux * w)
        a(f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" class="zebra"/>')
    # stopplinjer (OSM-noder med highway=traffic_signals) og lysene
    # (vei, stopp-punkt, [(klynge, felt-indeks fra venstre)], lampeside per klynge)
    APP = [
        ('sb_app', (19, 14), {2: 0, 1: 2}, {1: 'R', 2: 'L'}),
        ('nb_app', (45, -29), {4: 1}, {4: 'R'}),
        ('nb_slip', (59, -24), {3: 0}, {3: 'R'}),
        ('lk_left', (56, 5), {6: 0.5}, {6: 'L'}),
        ('lk_slip', (55, 8), {5: 0}, {5: 'R'}),
        ('am_in', (15, -10), {8: -0.25, 7: 0.25}, {7: 'R', 8: 'L'}),
    ]
    lamps, sens = {}, {}
    for k, q, lanes, side in APP:
        n, p = OSM[k]
        (x, y), (ux, uy) = at(p, q)
        w = n * LW / 2
        x0, y0 = P(x + uy * w, y - ux * w)
        x1, y1 = P(x - uy * w, y + ux * w)
        a(f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" class="stop"/>')
        for kl, li in lanes.items():
            off = -w + (li + 0.5) * LW if n > 1 else li * LW * 1.6
            (sx, sy), _ = at(p, q, back=6.5)
            sens[kl] = P(sx + uy * off, sy - ux * off)
        for kl, s in side.items():
            d = (w + 2.6) * (1 if s == 'R' else -1)
            (mx, my), _ = at(p, q, back=-0.5)
            lamps[kl] = (P(mx + uy * d, my - ux * d), math.degrees(math.atan2(-uy, ux)))
    a('</g>')
    # veinavn
    def label(txt, x, y, ang, cls='road-t'):
        X, Y = P(x, y)
        a(f'<text x="{X:.0f}" y="{Y:.0f}" class="{cls}" transform="rotate({ang} {X:.0f} {Y:.0f})" text-anchor="middle">{txt}</text>')
    label('Fjøsangerveien', 18, 70, 71)
    label('Fjøsangerveien', 49, -82, -75)
    label('Lungegårdskaien', 96, 4.3, 7)
    label('Agnes Mowinckels gate', -48, -9.6, 7.5, 'road-t small dark')
    label('Bybanen', -2.8, 38, 81, 'road-t small rail-t2')
    label('Vestre Strømkaien', -38, 30, 82, 'road-t small dark')
    label('kun buss', -9, -6.6, 10, 'road-t tiny')
    # elektronikkboks (nordøst, mellom Fjøsangerveien og busstasjonen)
    bx, by = P(50, 90)
    bx, by = round(bx), round(by) + 6
    a(f'<rect x="{bx}" y="{by}" width="320" height="216" rx="8" class="ebox"/>')
    a(f'<text x="{bx+16}" y="{by+26}" class="h-t">Elektronikkboks</text>')
    a(f'<text x="{bx+16}" y="{by+47}" class="s-t">Hovedkort: Arduino + 3× 74HC595 + 24 drivere</text>')
    a(f'<text x="{bx+16}" y="{by+64}" class="s-t">Vakt-kort: 5 portbrikker, 74HC14, 555, 2 releer</text>')
    a(f'<text x="{bx+16}" y="{by+81}" class="s-t">Utrykningsknapp (A2) og reset-knapp på lokket</text>')
    a(f'<rect x="{bx+16}" y="{by+96}" width="136" height="104" rx="4" class="sub"/><text x="{bx+84}" y="{by+152}" class="c-t">Hovedkort</text>')
    a(f'<rect x="{bx+168}" y="{by+96}" width="136" height="104" rx="4" class="sub"/><text x="{bx+236}" y="{by+152}" class="c-t">Konfliktvakt</text>')
    a(f'<path d="M{bx+152} {by+148}H{bx+168}" class="flat"/>')
    # kabelbunter under plata: boks -> samlepunkt -> lamper/sensorer
    bunt = {'N': (1, 2), 'S': (3, 4), 'Ø': (5, 6), 'V': (7, 8)}
    J = {'N': P(1, 30), 'Ø': P(70, 14.5), 'S': P(51, -40), 'V': P(9, -21)}
    exitp = {'N': (bx, by + 150), 'Ø': (bx + 70, by + 216), 'S': (bx + 130, by + 216), 'V': (bx, by + 186)}
    for b, (jx, jy) in J.items():
        ex, ey = exitp[b]
        if b in ('N', 'V'):
            d = f'M{ex} {ey}H{jx:.0f}V{jy:.0f}' if b == 'N' else f'M{ex} {ey}H{jx - 0:.0f}V{jy:.0f}'
        else:
            d = f'M{ex} {ey}V{jy:.0f}H{jx:.0f}'
        a(f'<path d="{d}" class="trunk"/>')
    for b, ks in bunt.items():
        jx, jy = J[b]
        for k in ks:
            (lx, ly), _ = lamps[k]
            a(f'<path d="M{jx:.1f} {jy:.1f}L{lx:.1f} {ly:.1f}" class="branch"/>')
            sx, sy = sens[k]
            a(f'<path d="M{jx:.1f} {jy:.1f}L{sx:.1f} {sy:.1f}" class="sbranch"/>')
    for jx, jy in J.values():
        a(f'<circle cx="{jx:.1f}" cy="{jy:.1f}" r="4" class="jdot"/>')
    # utrykningslampe (plassering er gjetning)
    ux_, uy_ = P(60.5, -50)
    a(f'<path d="M{bx+300} {by+216}V{uy_:.0f}H{ux_:.0f}" class="ucab"/>')
    # sensorer
    for k, (x, y) in sens.items():
        a(f'<rect x="{x-8:.1f}" y="{y-8:.1f}" width="16" height="16" rx="3" class="sensor"/>'
          f'<text x="{x:.1f}" y="{y+3.5:.1f}" class="sen-t">S{k}</text>')
    # lamper
    lab = {1: ('L1 · k1 rett fram', -14, 4, 'end'), 2: ('L2 · k2 venstre', 14, -4, 'start'),
           3: ('L3 · k3 høyre', 14, 6, 'start'), 4: ('L4 · k4 rett fram', -14, 18, 'end'),
           5: ('L5 · k5 høyre', 0, -38, 'middle'), 6: ('L6 · k6 venstre', 10, 30, 'start'),
           7: ('L7 · k7 høyre', -12, 18, 'end'), 8: ('L8 · k8 rett fram + venstre', -4, -32, 'end')}
    for k, ((x, y), ang) in lamps.items():
        t, dx, dy, an = lab[k]
        a(f'<g transform="translate({x:.1f} {y:.1f})"><circle r="6.5" class="mast"/>'
          f'<g transform="rotate({ang - 90:.0f})"><rect x="-5" y="-27" width="10" height="24" rx="3" class="head"/>'
          f'<circle cy="-22" r="2.6" class="lr"/><circle cy="-15" r="2.6" class="ly"/><circle cy="-8" r="2.6" class="lg"/></g>'
          f'<text x="{dx}" y="{dy}" class="lamp-t" text-anchor="{an}">{t}</text></g>')
    a(f'<g transform="translate({ux_:.1f} {uy_:.1f})"><circle r="6.5" class="mast"/><rect x="-5" y="-19" width="10" height="14" rx="3" class="head"/>'
      '<circle cy="-12" r="3.5" class="lr"/><text x="12" y="10" class="lamp-t" text-anchor="start">U · utrykning (D12)</text></g>')
    # bunt-etiketter
    for b, (wx, wy), sub in [('N', (-66, 18), 'L1, L2, S1, S2'), ('Ø', (86, -14), 'L5, L6, S5, S6'),
                             ('S', (72, -72), 'L3, L4, S3, S4'), ('V', (-12, -34), 'L7, L8, S7, S8')]:
        X, Y = P(wx, wy)
        a(f'<text x="{X:.0f}" y="{Y:.0f}" class="bun-t">{b}-bunt</text><text x="{X:.0f}" y="{Y+14:.0f}" class="bun-s">{sub}</text>')
    # kompass, målestokk, kilde
    a(f'<g transform="translate(70 70)"><circle r="22" class="cmp"/><path d="M0 -16L6 4H-6Z" class="cmp-n"/><text y="18" class="cmp-t">N</text></g>')
    x0 = 110
    a(f'<path d="M{x0} 70h{20*SC:.1f}" class="scale"/><path d="M{x0} 65v10M{x0+20*SC:.1f} 65v10" class="scale"/>'
      f'<text x="{x0}" y="92" class="s-t">20 m på ekte</text>')
    a(f'<text x="970" y="{H-30:.0f}" class="s-t" text-anchor="end">Kartdata © OpenStreetMap-bidragsytere (ODbL)</text>')
    a('</svg>')
    return '\n'.join(o)

# ---------------------------------------------------------------- figur 2: hovedkort
COL = {'R': 'r', 'Y': 'y', 'G': 'g'}
CH = []  # (bit, chip, pin, klynge, farge)
for k in range(8):
    for j, f in enumerate('RYG'):
        b = 3 * k + j
        chip = b // 8 + 1
        q = b % 8
        pin = 15 if q == 0 else q
        CH.append((b, chip, pin, k + 1, f))

def fig_main():
    o = []
    a = o.append
    W, H = 1560, 870
    a(f'<svg viewBox="0 0 {W} {H}" class="fig" role="img" aria-label="Hovedkortet med Arduino, tre skiftregistre og 24 lyskanaler">')
    a(f'<rect x="4" y="4" width="{W-8}" height="{H-8}" rx="10" class="board"/>')
    # skinner
    a('<path d="M290 40H1460" class="v5 thick"/><text x="1466" y="44" class="rail-t v5t">5 V</text>')
    a('<path d="M300 56H1460" class="gnd thick"/><text x="1466" y="60" class="rail-t gndt">GND</text>')
    a('<path d="M310 72H1330" class="sig clk"/><text x="1336" y="76" class="rail-t">KLOKKE (D9)</text>')
    a('<path d="M320 86H1330" class="sig lat"/><text x="1336" y="90" class="rail-t">LATCH (D10)</text>')
    # Arduino
    ax, ay, aw, ah = 110, 380, 180, 330
    a(f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="8" class="ard"/>')
    a(f'<text x="{ax+aw/2}" y="{ay+30}" class="ard-t">Arduino Uno</text>')
    a(f'<rect x="{ax+60}" y="{ay+ah-40}" width="60" height="30" rx="3" class="usb"/><text x="{ax+90}" y="{ay+ah-20}" class="usb-t">USB</text>')
    right = [('5V', 400, 290, 40, 'v5'), ('GND', 420, 300, 56, 'gnd'), ('D9', 440, 310, 72, 'sig clk'),
             ('D10', 460, 320, 86, 'sig lat'), ('D8', 480, 330, 94, 'sig dat')]
    for name, y, xv, ybus, cls in right:
        a(f'<path d="M{ax+aw} {y}H{xv}V{ybus}" class="{cls}"/>')
        a(f'<circle cx="{ax+aw}" cy="{y}" r="3.5" class="pin"/><text x="{ax+aw-8}" y="{y+4}" class="apin" text-anchor="end">{name}</text>')
    a('<circle cx="290" cy="40" r="3" class="dot v5f"/><circle cx="300" cy="56" r="3" class="dot gndf"/>')
    # 470 uF
    a('<path d="M352 40V45M344 45H360M344 50H360M352 50V56" class="w"/><circle cx="352" cy="40" r="2.5" class="dot v5f"/><circle cx="352" cy="56" r="2.5" class="dot gndf"/>')
    a('<text x="352" y="30" class="mini" text-anchor="middle">470 µF</text>')
    # D11, D12, A2
    a(f'<circle cx="{ax+aw}" cy="520" r="3.5" class="pin"/><text x="{ax+aw-8}" y="524" class="apin" text-anchor="end">D11</text>')
    a(f'<path d="M{ax+aw} 520H350" class="feil"/><text x="300" y="514" class="lbl feilt">FEIL</text>')
    a(f'<circle cx="{ax+aw}" cy="560" r="3.5" class="pin"/><text x="{ax+aw-8}" y="564" class="apin" text-anchor="end">D12</text>')
    a(f'<path d="M{ax+aw} 560H330V740" class="w"/>')
    a('<rect x="324" y="740" width="12" height="30" rx="2" class="res"/><text x="342" y="760" class="mini">220 Ω</text>')
    a('<path d="M330 770V800" class="w"/>')
    a(f'<circle cx="{ax+aw}" cy="600" r="3.5" class="pin"/><text x="{ax+aw-8}" y="604" class="apin" text-anchor="end">A2</text>')
    a(f'<path d="M{ax+aw} 600H300V760" class="w"/>')
    a('<g transform="translate(300 760)"><path d="M0 0V6M0 24V30" class="w"/><circle cy="6" r="2" class="pin"/><circle cy="24" r="2" class="pin"/><path d="M-6 4L6 22" class="w"/><path d="M-10 14H-4" class="w"/></g>')
    a('<g transform="translate(300 790)"><path d="M-8 0H8M-5 4H5M-2 8H2" class="gnd"/></g>')
    a('<text x="250" y="780" class="mini" text-anchor="end">Utryknings-</text><text x="250" y="792" class="mini" text-anchor="end">knapp</text>')
    # J10
    a('<rect x="316" y="800" width="44" height="22" rx="3" class="plug"/><circle cx="330" cy="811" r="3" class="pin"/><circle cx="348" cy="811" r="3" class="pin"/>')
    a('<path d="M348 811V830" class="gnd"/><g transform="translate(348 830)"><path d="M-8 0H8M-5 4H5M-2 8H2" class="gnd"/></g>')
    a('<text x="338" y="856" class="plug-t">J10 → U</text>')
    # sensorer (venstre side)
    lefts = [('D2', 'S1'), ('D3', 'S2'), ('D4', 'S3'), ('D5', 'S4'), ('D6', 'S5'), ('D7', 'S6'), ('A0', 'S7'), ('A1', 'S8'), ('5V', '5V'), ('GND', 'GND')]
    a('<rect x="34" y="408" width="30" height="236" rx="3" class="plug"/>')
    for i, (p, s) in enumerate(lefts):
        y = 420 + i * 22
        cls = 'v5' if p == '5V' else ('gnd' if p == 'GND' else 'sen')
        a(f'<path d="M49 {y}H{ax}" class="{cls}"/>')
        a(f'<circle cx="49" cy="{y}" r="3" class="pin"/><circle cx="{ax}" cy="{y}" r="3.5" class="pin"/>')
        a(f'<text x="{ax+8}" y="{y+4}" class="apin">{p}</text><text x="72" y="{y-4}" class="mini">{s}</text>')
    a('<text x="49" y="666" class="plug-t">J9</text><text x="49" y="680" class="mini" text-anchor="middle">sensorer</text>')
    # skiftregistre
    X0 = {1: 446, 2: 798, 3: 1150}
    def tx(c, p):  # x for pinne p på brikke c
        x0 = X0[c]
        return x0 + 11 + (16 - p) * 22 if p >= 9 else x0 + 11 + (p - 1) * 22
    for c in (1, 2, 3):
        x0 = X0[c]
        a(f'<rect x="{x0}" y="110" width="176" height="50" rx="4" class="ic"/>')
        a(f'<path d="M{x0} 128A7 7 0 0 1 {x0} 142" class="notch"/>')
        a(f'<text x="{x0+88}" y="139" class="ic-t">74HC595 #{c}</text>')
        for p in range(1, 17):
            x = tx(c, p)
            if p >= 9:
                a(f'<path d="M{x} 104V110" class="w"/><text x="{x}" y="125" class="pn">{p}</text>')
            else:
                a(f'<path d="M{x} 160V166" class="w"/><text x="{x}" y="155" class="pn">{p}</text>')
        # kraft og styring
        a(f'<path d="M{tx(c,16)} 104V40" class="v5"/><circle cx="{tx(c,16)}" cy="40" r="3" class="dot v5f"/>')
        a(f'<path d="M{tx(c,10)} 104V40" class="v5"/><circle cx="{tx(c,10)}" cy="40" r="3" class="dot v5f"/>')
        a(f'<path d="M{tx(c,13)} 104V56" class="gnd"/><circle cx="{tx(c,13)}" cy="56" r="3" class="dot gndf"/>')
        a(f'<path d="M{tx(c,11)} 104V72" class="sig clk"/><circle cx="{tx(c,11)}" cy="72" r="3" class="dot clkf"/>')
        a(f'<path d="M{tx(c,12)} 104V86" class="sig lat"/><circle cx="{tx(c,12)}" cy="86" r="3" class="dot latf"/>')
        a(f'<path d="M{tx(c,8)} 166V172" class="gnd"/><g transform="translate({tx(c,8)} 172)"><path d="M-7 0H7M-4 4H4M-1 8H1" class="gnd"/></g>')
        # 100 nF
        cx = x0 - 22
        a(f'<path d="M{cx} 40V45M{cx-6} 45H{cx+6}M{cx-6} 50H{cx+6}M{cx} 50V56" class="w"/><circle cx="{cx}" cy="40" r="2.5" class="dot v5f"/><circle cx="{cx}" cy="56" r="2.5" class="dot gndf"/>')
        a(f'<text x="{cx}" y="32" class="mini" text-anchor="middle">100 nF</text>')
    # data-kjede
    a(f'<path d="M330 94H{tx(1,14)}V104" class="sig dat"/>')
    a(f'<path d="M{tx(1,9)} 104V96H{tx(2,14)}V104" class="sig dat"/>')
    a(f'<path d="M{tx(2,9)} 104V96H{tx(3,14)}V104" class="sig dat"/>')
    a(f'<text x="{tx(3,9)+6}" y="100" class="mini">Q7′ ubrukt</text>')
    a(f'<text x="340" y="106" class="mini">DATA (D8)</text>')
    # kanaler
    XIN = lambda i: 380 + i * 44
    gidx = 0
    green_y = {}
    for (b, c, p, k, f) in CH:
        if f == 'G':
            green_y[b] = 256 + gidx * 10
            gidx += 1
    for (b, c, p, k, f) in CH:
        xi = XIN(b)
        lvl = 180 + (b % 8) * 8
        cls = COL[f]
        px = tx(c, p)
        if p == 15:
            path = f'M{px} 104V99H{X0[c]-8}V{lvl}H{xi}'
        else:
            path = f'M{px} 166V{lvl}H{xi}'
        top_end = 390 if f == 'Y' else 446
        a(f'<path d="{path}V{top_end}" class="{cls} ch"/>')
        if f == 'G':
            gy = green_y[b]
            a(f'<circle cx="{xi}" cy="{gy}" r="3" class="dot gf"/><path d="M{xi} {gy}H1498" class="g tap"/>')
        if f == 'Y':
            # diode fra 595 (stripe mot motstanden)
            a(f'<path d="M{xi-6} 396H{xi+6}L{xi} 406Z" class="dio"/><path d="M{xi-6} 407H{xi+6}" class="w"/>')
            a(f'<path d="M{xi} 407V446" class="y ch"/>')
            # blink-diode
            a(f'<circle cx="{xi+16}" cy="418" r="2.5" class="dot blf"/><path d="M{xi+16} 418V424" class="blink"/>')
            a(f'<path d="M{xi+11} 424H{xi+21}L{xi+16} 432Z" class="dio"/><path d="M{xi+11} 433H{xi+21}" class="w"/>')
            a(f'<path d="M{xi+16} 433V440H{xi}" class="w"/><circle cx="{xi}" cy="440" r="2.5" class="dot"/>')
        # 1k
        a(f'<rect x="{xi-5}" y="446" width="10" height="38" rx="2" class="res"/>')
        a(f'<path d="M{xi} 484V520H{xi+10}" class="w"/>')
        # NPN
        a(f'<circle cx="{xi+15}" cy="520" r="12" class="npn"/><path d="M{xi+10} 511V529" class="w2"/>'
          f'<path d="M{xi+10} 515L{xi+20} 507V470H{xi+30}V640" class="w"/>'
          f'<path d="M{xi+10} 525L{xi+20} 533" class="w"/><path d="M{xi+20} 533L{xi+14} 532M{xi+20} 533L{xi+18} 527" class="w"/>')
        ey = 616 if f == 'Y' else 600
        a(f'<path d="M{xi+20} 533V{ey}" class="w"/><circle cx="{xi+20}" cy="{ey}" r="3" class="dot {"gndf" if f=="Y" else "ebf"}"/>')
        # 220
        a(f'<rect x="{xi+25}" y="640" width="10" height="34" rx="2" class="res"/><path d="M{xi+30} 674V734" class="w"/>')
        a(f'<text x="{xi}" y="700" class="chn">{b}</text>')
    # blink-buss
    a('<path d="M380 418H1498" class="blink"/>')
    # emitterbuss, GND bunn
    a('<path d="M370 600H1498" class="ebus thick"/><path d="M370 616H1498" class="gnd thick"/>')
    a('<text x="372" y="594" class="rail-t ebt">EMITTERBUSS (røde + grønne)</text><text x="372" y="630" class="rail-t gndt">GND (gule)</text>')
    a('<text x="388" y="412" class="rail-t blt">BLINK fra 555 pinne 3</text>')
    a('<path d="M290 776H1460" class="v5 thick"/><text x="1466" y="780" class="rail-t v5t">5 V</text>')
    # koblinger mellom skinner
    a('<path d="M1450 40V776" class="v5"/><circle cx="1450" cy="40" r="3" class="dot v5f"/><circle cx="1450" cy="776" r="3" class="dot v5f"/>')
    a('<path d="M1440 56V616" class="gnd"/><circle cx="1440" cy="56" r="3" class="dot gndf"/><circle cx="1440" cy="616" r="3" class="dot gndf"/>')
    # lus EBUS-GND
    a('<path d="M1470 600V616" class="jumper"/><circle cx="1470" cy="600" r="3" class="dot ebf"/><circle cx="1470" cy="616" r="3" class="dot gndf"/><text x="1470" y="640" class="mini" text-anchor="middle">lus*</text>')
    # plugger J1..J8
    for k in range(8):
        x_first = XIN(3 * k)
        x5 = x_first - 4
        x_last = XIN(3 * k + 2) + 30
        a(f'<rect x="{x5-10}" y="724" width="{x_last-x5+20}" height="22" rx="3" class="plug"/>')
        a(f'<path d="M{x5} 735V776" class="v5"/><circle cx="{x5}" cy="776" r="3" class="dot v5f"/><circle cx="{x5}" cy="735" r="3" class="pin"/>')
        for j in range(3):
            a(f'<circle cx="{XIN(3*k+j)+30}" cy="735" r="3" class="pin"/>')
        a(f'<text x="{(x5+x_last)/2}" y="800" class="plug-t">J{k+1} → L{k+1}</text>')
        a(f'<text x="{(x5+x_last)/2}" y="814" class="mini" text-anchor="middle">+  R  Gu  Gr</text>')
    # header til vakt
    a('<rect x="1488" y="244" width="20" height="384" rx="3" class="plug"/>')
    for g in range(8):
        y = 256 + g * 10
        a(f'<circle cx="1498" cy="{y}" r="2.5" class="pin"/><text x="1514" y="{y+3}" class="mini">G{g+1}</text>')
    for y, t in [(418, 'BLINK'), (600, 'EBUS'), (616, 'GND')]:
        a(f'<circle cx="1498" cy="{y}" r="3" class="pin"/><text x="1514" y="{y+4}" class="mini">{t}</text>')
    a('<text x="1498" y="236" class="plug-t">J11</text><text x="1498" y="224" class="mini" text-anchor="middle">til vakt</text>')
    a('<text x="1460" y="850" class="mini" text-anchor="end">* Lus EBUS–GND i steg 1–5, ta den av når rele 2 er koblet. Lik prikk = lodding/kobling. Linjer som krysser uten prikk har ingen kontakt.</text>')
    a('</svg>')
    return '\n'.join(o)

# ---------------------------------------------------------------- figur 3: konfliktvakt
def dip14(o, x0, y0, name, pins, sub=''):
    """pins: dict pin->(label, kind). DIP-14, hakk til venstre. bunn: 1..7, topp: 14..8"""
    a = o.append
    a(f'<rect x="{x0}" y="{y0}" width="154" height="50" rx="4" class="ic"/>')
    a(f'<path d="M{x0} {y0+18}A7 7 0 0 1 {x0} {y0+32}" class="notch"/>')
    a(f'<text x="{x0+77}" y="{y0+24}" class="ic-t">{name}</text>')
    if sub:
        a(f'<text x="{x0+77}" y="{y0+38}" class="ic-s">{sub}</text>')
    for p in range(1, 15):
        if p <= 7:
            x = x0 + 11 + (p - 1) * 22; top = False
        else:
            x = x0 + 11 + (14 - p) * 22; top = True
        lab, kind = pins.get(p, ('', 'nc'))
        if top:
            a(f'<path d="M{x} {y0-14}V{y0}" class="w"/><text x="{x}" y="{y0+12}" class="pn">{p}</text>')
            if lab:
                a(f'<g transform="translate({x} {y0-18}) rotate(-90)"><rect x="0" y="-7" width="{len(lab)*6.4+10}" height="14" rx="7" class="tag {kind}"/><text x="5" y="3.5" class="tag-t">{esc(lab)}</text></g>')
        else:
            a(f'<path d="M{x} {y0+50}V{y0+64}" class="w"/><text x="{x}" y="{y0+44}" class="pn">{p}</text>')
            if lab:
                a(f'<g transform="translate({x} {y0+68}) rotate(90)"><rect x="0" y="-7" width="{len(lab)*6.4+10}" height="14" rx="7" class="tag {kind}"/><text x="5" y="3.5" class="tag-t">{esc(lab)}</text></g>')

def gatepins(g):
    # g: list of 4 (inA, inB, out) med (label, kind)
    m = {}
    layout = [(1, 2, 3), (4, 5, 6), (9, 10, 8), (12, 13, 11)]
    for (pa, pb, py), gate in zip(layout, g):
        if gate is None:
            m[pa] = ('GND', 'gnd'); m[pb] = ('GND', 'gnd'); m[py] = ('ubrukt', 'nc')
        else:
            m[pa], m[pb], m[py] = gate
    m[14] = ('5V', 'v5'); m[7] = ('GND', 'gnd')
    return m

def G(n): return (f'G{n}', 'gn')
def I(s): return (s, 'mid')
def K(s): return (s, 'k')

def fig_vakt():
    o = []
    a = o.append
    a('<svg viewBox="0 0 1500 760" class="fig" role="img" aria-label="Konfliktvakt-kortet med portbrikker, filter, releer og 555">')
    a('<rect x="4" y="4" width="1492" height="752" rx="10" class="board"/>')
    a('<text x="24" y="34" class="h-t">Rad 1: logikken (venstre → høyre = signalet går denne veien)</text>')
    # header fra hovedkort
    a('<rect x="24" y="120" width="76" height="200" rx="4" class="plug"/>')
    a('<text x="62" y="110" class="plug-t">J11</text>')
    for i, t in enumerate(['G1', 'G2', 'G3', 'G4', 'G5', 'G6', 'G7', 'G8', 'BLINK', 'EBUS', 'GND']):
        y = 136 + i * 17
        a(f'<circle cx="40" cy="{y}" r="3" class="pin"/><text x="50" y="{y+4}" class="mini">{t}</text>')
    chips = [
        ('OR-A', '74HC32', [(G(1), G(2), I('a')), (G(3), G(4), I('b')), (G(5), G(6), I('c')), (I('a'), I('b'), I('d'))]),
        ('OR-B', '74HC32', [(I('d'), I('c'), I('e (1–6)')), (G(4), G(7), I('f')), (I('a'), I('f'), I('h (1,2,4,7)')), (K('K1'), K('K2'), I('m'))]),
        ('AND-A', '74HC08', [(G(8), I('e (1–6)'), K('K1')), (G(6), I('h (1,2,4,7)'), K('K2')), (G(1), G(7), K('K3')), (G(2), G(3), K('K4'))]),
        ('AND-B', '74HC08', [(G(2), G(4), K('K5')), (G(4), G(5), K('K6')), None, None]),
        ('OR-C', '74HC32', [(K('K3'), K('K4'), I('n')), (K('K5'), K('K6'), I('o')), (I('m'), I('n'), I('p')), (I('p'), I('o'), ('FEIL', 'feil'))]),
    ]
    for i, (nm, typ, g) in enumerate(chips):
        x0 = 150 + i * 268
        dip14(o, x0, 180, nm, gatepins(g), typ)
        a(f'<path d="M{x0-16} 172V246" class="w"/>')
        a(f'<path d="M{x0-22} 196H{x0-10}M{x0-22} 201H{x0-10}" class="w"/>')
        a(f'<text x="{x0-16}" y="262" class="mini" text-anchor="middle">100 nF</text>')
    a('<text x="24" y="400" class="h-t">Rad 2: filter, driver, releer og gult blink</text>')
    # 74HC14
    m14 = {1: ('X', 'mid'), 2: ('inv1', 'mid'), 3: ('inv1', 'mid'), 4: ('inv2', 'mid'), 5: ('KOLL', 'mid'), 6: ('BLINK-EN', 'feil'),
           9: ('GND', 'gnd'), 11: ('GND', 'gnd'), 13: ('GND', 'gnd'), 8: ('ubrukt', 'nc'), 10: ('ubrukt', 'nc'), 12: ('ubrukt', 'nc'),
           14: ('5V', 'v5'), 7: ('GND', 'gnd')}
    dip14(o, 340, 520, '74HC14', m14, 'Schmitt-inverter')
    # RC
    a('<g>')
    a('<text x="60" y="470" class="lbl feilt">FEIL</text><text x="60" y="484" class="mini">fra OR-C p11</text>')
    a('<path d="M100 492H130" class="feil"/><rect x="130" y="486" width="40" height="12" rx="2" class="res"/><text x="150" y="480" class="mini" text-anchor="middle">100 kΩ</text>')
    a('<path d="M170 492H220" class="w"/><circle cx="220" cy="492" r="3" class="dot"/><text x="226" y="486" class="lbl">X</text>')
    a('<path d="M220 492V560M210 560H230M210 566H230M220 566V590" class="w"/><text x="236" y="566" class="mini">2,2 µF</text>')
    a('<g transform="translate(220 590)"><path d="M-8 0H8M-5 4H5M-2 8H2" class="gnd"/></g>')
    a('<path d="M220 492H262" class="w"/><text x="266" y="496" class="mini">→ 74HC14 p1</text>')
    a('</g>')
    # driver
    dx = 640
    a(f'<text x="{dx-90}" y="560" class="lbl">inv2</text><text x="{dx-90}" y="574" class="mini">74HC14 p4</text>')
    a(f'<path d="M{dx-56} 580H{dx-40}" class="w"/><rect x="{dx-40}" y="574" width="34" height="12" rx="2" class="res"/><text x="{dx-23}" y="568" class="mini" text-anchor="middle">1 kΩ</text>')
    a(f'<path d="M{dx-6} 580H{dx+8}" class="w"/>')
    a(f'<circle cx="{dx+14}" cy="580" r="14" class="npn"/><path d="M{dx+8} 570V590" class="w2"/><path d="M{dx+8} 574L{dx+20} 564V520" class="w"/><path d="M{dx+8} 586L{dx+20} 596V630" class="w"/>')
    a(f'<text x="{dx+34}" y="604" class="mini">2N2222 driver</text>')
    a(f'<g transform="translate({dx+20} 630)"><path d="M-8 0H8M-5 4H5M-2 8H2" class="gnd"/></g>')
    a(f'<circle cx="{dx+20}" cy="520" r="3.5" class="dot"/><text x="{dx+28}" y="532" class="lbl">KOLL</text>')
    a(f'<path d="M{dx+20} 520H{dx+300}" class="w"/>')
    a(f'<path d="M{dx+20} 520V505H{dx-30}" class="w"/><text x="{dx-34}" y="500" class="mini" text-anchor="end">→ 74HC14 p5</text>')
    # releer
    for r, rx in [(1, dx + 120), (2, dx + 280)]:
        a(f'<rect x="{rx-50}" y="420" width="120" height="180" rx="6" class="relay"/>')
        a(f'<text x="{rx+10}" y="440" class="ic-t">Rele {r}</text><text x="{rx+10}" y="454" class="ic-s">5 V SPDT</text>')
        # spole
        a(f'<path d="M{rx-20} 520V500" class="w"/><rect x="{rx-30}" y="470" width="20" height="30" rx="2" class="coil"/><path d="M{rx-20} 470V400" class="v5"/>')
        a(f'<path d="M{rx-20} 520V520" class="w"/><circle cx="{rx-20}" cy="520" r="3" class="dot"/>')
        a(f'<path d="M{rx-20} 410H{rx-44}V430M{rx-20} 510H{rx-44}V500" class="w"/><path d="M{rx-50} 430H{rx-38}L{rx-44} 440Z" class="dio" transform="rotate(180 {rx-44} 435)"/>')
        a(f'<path d="M{rx-44} 440V500" class="w"/><text x="{rx-44}" y="414" class="mini" text-anchor="end"></text>')
        a(f'<circle cx="{rx-20}" cy="400" r="3" class="dot v5f"/>')
        # kontakter
        a(f'<circle cx="{rx+40}" cy="490" r="3" class="pin"/><text x="{rx+48}" y="494" class="mini">COM</text>')
        a(f'<circle cx="{rx+20}" cy="560" r="3" class="pin"/><text x="{rx+20}" y="578" class="mini" text-anchor="middle">NO</text>')
        a(f'<circle cx="{rx+56}" cy="560" r="3" class="pin"/><text x="{rx+56}" y="578" class="mini" text-anchor="middle">NC</text>')
        a(f'<path d="M{rx+40} 490L{rx+54} 554" class="w2"/>')
    a(f'<path d="M{dx-60} 400H{dx+420}" class="v5"/><text x="{dx+424}" y="404" class="rail-t v5t">5 V</text>')
    a(f'<text x="{dx+70}" y="618" class="mini">1N4007 over hver spole, stripe mot 5 V</text>')
    r1 = dx + 120
    a(f'<path d="M{r1+40} 490V470H{r1+90}V520" class="w"/>')
    a(f'<path d="M{r1+20} 560V650H{r1+60}" class="w"/>')
    a(f'<g transform="translate({r1+60} 650)"><circle cx="0" cy="0" r="2.5" class="pin"/><circle cx="30" cy="0" r="2.5" class="pin"/><path d="M-2 -6H32M15 -6V-14M8 -14H22" class="w"/></g>')
    a(f'<path d="M{r1+90} 650H{r1+110}" class="w"/><g transform="translate({r1+110} 650)"><path d="M0 0V6M-8 6H8M-5 10H5M-2 14H2" class="gnd"/></g>')
    a(f'<text x="{r1+75}" y="680" class="mini" text-anchor="middle">Reset-knapp (NC)</text>')
    r2 = dx + 280
    a(f'<path d="M{r2+40} 490V470H{r2+100}" class="w"/><g transform="translate({r2+100} 470)"><path d="M0 0V6M-8 6H8M-5 10H5M-2 14H2" class="gnd"/></g><text x="{r2+108}" y="466" class="mini">COM → GND</text>')
    a(f'<path d="M{r2+56} 560V650H{r2+120}" class="ebus thick"/><text x="{r2+124}" y="654" class="lbl ebt">EBUS → J11</text>')
    a(f'<text x="{r2+20}" y="594" class="mini" text-anchor="middle">ubrukt</text>')
    # 555 med etiketter
    sx = 1150
    a(f'<rect x="{sx}" y="470" width="110" height="56" rx="4" class="ic"/><path d="M{sx} 489A7 7 0 0 1 {sx} 503" class="notch"/><text x="{sx+55}" y="494" class="ic-t">NE555</text><text x="{sx+55}" y="508" class="ic-s">~1 Hz</text>')
    tags = {8: ('5V', 'v5'), 7: ('DIS', 'mid'), 6: ('TC', 'mid'), 5: ('CTRL', 'mid'), 1: ('GND', 'gnd'), 2: ('TC', 'mid'), 3: ('BLINK', 'blk'), 4: ('BLINK-EN', 'feil')}
    for p, (lab, kind) in tags.items():
        top = p >= 5
        x = sx + 14 + ((8 - p) if top else (p - 1)) * 27
        if top:
            a(f'<path d="M{x} 456V470" class="w"/><text x="{x}" y="482" class="pn">{p}</text>')
            a(f'<g transform="translate({x} 452) rotate(-90)"><rect x="0" y="-7" width="{len(lab)*6.4+10}" height="14" rx="7" class="tag {kind}"/><text x="5" y="3.5" class="tag-t">{lab}</text></g>')
        else:
            a(f'<path d="M{x} 526V540" class="w"/><text x="{x}" y="520" class="pn">{p}</text>')
            a(f'<g transform="translate({x} 544) rotate(90)"><rect x="0" y="-7" width="{len(lab)*6.4+10}" height="14" rx="7" class="tag {kind}"/><text x="5" y="3.5" class="tag-t">{lab}</text></g>')
    parts = [('10 kΩ', '5V – DIS'), ('68 kΩ', 'DIS – TC'), ('10 µF', 'TC – GND (minus mot GND)'), ('10 nF', 'CTRL – GND'), ('BLINK', '→ J11, 8× 1N4148 på hovedkortet'), ('BLINK-EN', '74HC14 p6, også til Arduino D11')]
    a(f'<rect x="1300" y="430" width="186" height="{len(parts)*30+34}" rx="6" class="relay"/><text x="1312" y="452" class="lbl">Rundt 555-en</text>')
    for i, (v, t) in enumerate(parts):
        y = 476 + i * 30
        a(f'<text x="1312" y="{y}" class="lbl">{v}</text><text x="1312" y="{y+13}" class="mini">{t}</text>')
    a('<text x="24" y="736" class="mini">Etikett med samme navn = samme ledning. Pinne 1 sitter nederst til venstre når hakket peker mot venstre.</text>')
    a('</svg>')
    return '\n'.join(o)

# ---------------------------------------------------------------- tabeller
def chan_table():
    rows = []
    vakt = {2: 'G1', 5: 'G2', 8: 'G3', 11: 'G4', 14: 'G5', 17: 'G6', 20: 'G7', 23: 'G8'}
    fn = {'R': 'Rød', 'Y': 'Gul', 'G': 'Grønn'}
    for (b, c, p, k, f) in CH:
        em = 'GND' if f == 'Y' else 'Emitterbuss'
        extra = '1N4148 fra 595 + 1N4148 fra BLINK' if f == 'Y' else (f'Avgrening {vakt[b]} → J11' if f == 'G' else '')
        rows.append(f'<tr class="c{f}"><td>{b}</td><td>#{c} pinne {p}</td><td>{k}</td><td><span class="sw {COL[f]}"></span>{fn[f]}</td><td>J{k}</td><td>{em}</td><td>{extra}</td></tr>')
    return '\n'.join(rows)

CSS = r"""
:root{
  --bg:#f3f5f2; --fg:#1d2621; --muted:#5d6b63; --panel:#ffffff; --hair:#d5ddd7;
  --board:#e9efe8; --plate:#dfe7d6; --road:#9aa39c; --roadline:#f7f7f2; --busl:#b98a7a; --minor:#c9d2c4; --railc:#7c5c9e;
  --wire:#3a4640; --v5:#c2410c; --gnd:#2563eb; --clk:#7c3aed; --lat:#0d9488; --dat:#be185d;
  --r:#dc2626; --y:#c99400; --g:#15803d; --eb:#475569; --blink:#d97706; --sen:#0e7490;
  --ic:#26302b; --ict:#f4f6f3; --accent:#0f766e; --feil:#b91c1c;
  --ff-h:"Space Grotesk",system-ui,sans-serif; --ff-b:"Inter",system-ui,sans-serif; --ff-m:"JetBrains Mono",ui-monospace,monospace;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#131815; --fg:#e4ebe6; --muted:#9aa9a0; --panel:#1b221e; --hair:#2d3832;
  --board:#18201c; --plate:#1f2a22; --road:#3f4943; --roadline:#c9cfc8; --busl:#6b4a40; --minor:#2b362e; --railc:#a78bdb;
  --wire:#b9c5be; --v5:#fb7a45; --gnd:#6b9cff; --clk:#a78bfa; --lat:#2dd4bf; --dat:#f472b6;
  --r:#f87171; --y:#facc15; --g:#4ade80; --eb:#94a3b8; --blink:#fbbf24; --sen:#22d3ee;
  --ic:#0b0f0d; --ict:#e4ebe6; --accent:#2dd4bf; --feil:#f87171; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#131815; --fg:#e4ebe6; --muted:#9aa9a0; --panel:#1b221e; --hair:#2d3832;
  --board:#18201c; --plate:#1f2a22; --road:#3f4943; --roadline:#c9cfc8; --busl:#6b4a40; --minor:#2b362e; --railc:#a78bdb;
  --wire:#b9c5be; --v5:#fb7a45; --gnd:#6b9cff; --clk:#a78bfa; --lat:#2dd4bf; --dat:#f472b6;
  --r:#f87171; --y:#facc15; --g:#4ade80; --eb:#94a3b8; --blink:#fbbf24; --sen:#22d3ee;
  --ic:#0b0f0d; --ict:#e4ebe6; --accent:#2dd4bf; --feil:#f87171; color-scheme:dark}
body{background:var(--bg);color:var(--fg);font-family:var(--ff-b);line-height:1.55;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:28px 64px}
.wrap{max-width:1180px;margin:0 auto;display:flex;flex-direction:column;gap:28px}
h1,h2,h3{font-family:var(--ff-h);text-wrap:balance;margin:0;line-height:1.15}
h1{font-size:2.1rem;letter-spacing:-.01em}
h2{font-size:1.35rem}
h3{font-size:1.02rem}
p{margin:0;max-width:68ch}
.eyebrow{font-family:var(--ff-m);font-size:.74rem;letter-spacing:.12em;text-transform:uppercase;color:var(--accent)}
header{display:flex;flex-direction:column;gap:10px}
.lede{color:var(--muted);font-size:1.02rem}
section{display:flex;flex-direction:column;gap:12px;min-width:0}
.figbox{background:var(--panel);border:1px solid var(--hair);border-radius:10px;overflow-x:auto;padding:10px}
.figbox svg{display:block;min-width:900px;width:100%;height:auto}
.legend{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:.82rem;color:var(--muted)}
.legend span{display:inline-flex;align-items:center;gap:6px}
.lg-line{width:22px;height:0;border-top:3px solid currentColor;display:inline-block}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}
.card{background:var(--panel);border:1px solid var(--hair);border-radius:10px;padding:16px;display:flex;flex-direction:column;gap:8px;min-width:0}
.card ul,.card ol{margin:0;padding-left:1.2em;display:flex;flex-direction:column;gap:6px}
.warn{border-left:4px solid var(--blink)}
.tbl{overflow-x:auto;background:var(--panel);border:1px solid var(--hair);border-radius:10px}
table{border-collapse:collapse;width:100%;font-size:.86rem;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:7px 12px;border-bottom:1px solid var(--hair);white-space:nowrap}
th{font-family:var(--ff-m);font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);font-weight:500}
tr:last-child td{border-bottom:0}
.sw{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:7px;vertical-align:-1px}
.sw.r{background:var(--r)} .sw.y{background:var(--y)} .sw.g{background:var(--g)}
code{font-family:var(--ff-m);font-size:.86em;background:var(--board);padding:1px 5px;border-radius:4px}
/* svg */
.fig text{font-family:var(--ff-b);fill:var(--fg)}
.board{fill:var(--board);stroke:var(--hair)}
.plate{fill:var(--plate);stroke:var(--hair)}
.roadp{stroke:var(--road);fill:none;stroke-linejoin:round}
.roadp.bus{stroke:var(--busl)}
.roadf{fill:var(--road)}
.minor{stroke:var(--minor);stroke-width:16;fill:none;stroke-linejoin:round;stroke-linecap:round}
.rail{stroke:var(--railc);stroke-width:5;fill:none}
.rail-s{stroke:var(--plate);stroke-width:1.6;fill:none;stroke-dasharray:1 4}
.zebra{stroke:var(--roadline);stroke-width:11;stroke-dasharray:3 3;fill:none}
.scale{stroke:var(--fg);stroke-width:2;fill:none}
.road-t.dark{fill:var(--muted)!important}
.road-t.tiny{font-size:10px}
.road-t.rail-t2{fill:var(--railc)!important}
.road{fill:var(--road)} .lane{stroke:var(--roadline);stroke-width:2;stroke-dasharray:14 10;fill:none}
.stop{stroke:var(--roadline);stroke-width:5;fill:none}
.road-t.small{font-size:12.5px}
.road-t{font-size:15px;font-family:var(--ff-h)!important;fill:var(--roadline)!important;font-weight:600;letter-spacing:.04em}
.cmp{fill:var(--panel);stroke:var(--hair)} .cmp-n{fill:var(--feil)} .cmp-t{font-size:10px;text-anchor:middle;font-weight:700}
.ebox{fill:var(--panel);stroke:var(--accent);stroke-width:2}
.sub{fill:var(--board);stroke:var(--hair)}
.h-t{font-family:var(--ff-h)!important;font-size:16px;font-weight:600}
.s-t{font-size:12px;fill:var(--muted)!important}
.c-t{font-size:13px;text-anchor:middle;font-weight:600}
.flat{stroke:var(--accent);stroke-width:5;fill:none}
.trunk{stroke:var(--accent);stroke-width:6;fill:none;stroke-dasharray:2 7;stroke-linecap:round}
.ucab{stroke:var(--r);stroke-width:2.5;fill:none;stroke-dasharray:6 5}
.branch{stroke:var(--accent);stroke-width:2;fill:none;stroke-dasharray:5 4}
.sbranch{stroke:var(--sen);stroke-width:1.5;fill:none;stroke-dasharray:2 3}
.jdot{fill:var(--accent)}
.sensor{fill:var(--panel);stroke:var(--sen);stroke-width:2}
.sen-t{font-size:9px;text-anchor:middle;font-weight:700;fill:var(--sen)!important}
.mast{fill:var(--panel);stroke:var(--fg);stroke-width:2}
.head{fill:var(--ic)}
.lr{fill:#ef4444}.ly{fill:#facc15}.lg{fill:#22c55e}
.lamp-t{font-size:11.5px;font-weight:600;paint-order:stroke;stroke:var(--plate);stroke-width:3px}
.bun-t{font-size:12px;font-weight:700;fill:var(--accent)!important}
.bun-s{font-size:11px;fill:var(--muted)!important}
.w{stroke:var(--wire);stroke-width:1.4;fill:none}
.w2{stroke:var(--wire);stroke-width:2.4;fill:none}
.thick{stroke-width:3.2!important}
.v5{stroke:var(--v5);stroke-width:1.6;fill:none} .gnd{stroke:var(--gnd);stroke-width:1.6;fill:none}
.sig{stroke-width:1.6;fill:none} .clk{stroke:var(--clk)} .lat{stroke:var(--lat)} .dat{stroke:var(--dat)}
.r{stroke:var(--r)} .y{stroke:var(--y)} .g{stroke:var(--g)}
.ch{stroke-width:1.5;fill:none}
.tap{stroke-width:1.1;fill:none;opacity:.85}
.sen{stroke:var(--sen);stroke-width:1.6;fill:none}
.ebus{stroke:var(--eb);stroke-width:1.6;fill:none}
.blink{stroke:var(--blink);stroke-width:1.6;fill:none;stroke-dasharray:6 3}
.feil{stroke:var(--feil);stroke-width:2;fill:none}
.jumper{stroke:var(--fg);stroke-width:3;fill:none;stroke-dasharray:3 2}
.dot{fill:var(--wire)} .v5f{fill:var(--v5)} .gndf{fill:var(--gnd)} .clkf{fill:var(--clk)} .latf{fill:var(--lat)}
.gf{fill:var(--g)} .ebf{fill:var(--eb)} .blf{fill:var(--blink)}
.pin{fill:var(--panel);stroke:var(--wire);stroke-width:1.4}
.ard{fill:#0e7490;stroke:#0a5566}
.ard-t{font-family:var(--ff-h)!important;font-size:17px;font-weight:600;text-anchor:middle;fill:#ecfeff!important}
.usb{fill:#cbd5e1}.usb-t{font-size:10px;text-anchor:middle;fill:#1e293b!important}
.apin{font-family:var(--ff-m)!important;font-size:10.5px;fill:#ecfeff!important}
.rail-t{font-family:var(--ff-m)!important;font-size:10.5px;font-weight:600}
.v5t{fill:var(--v5)!important}.gndt{fill:var(--gnd)!important}.ebt{fill:var(--eb)!important}.blt{fill:var(--blink)!important}.feilt{fill:var(--feil)!important}
.note-t,.mini{font-size:10px;fill:var(--muted)!important}
.lbl{font-family:var(--ff-m)!important;font-size:11px;font-weight:700}
.ic{fill:var(--ic)} .notch{fill:none;stroke:var(--ict);stroke-width:1.4}
.ic-t{fill:var(--ict)!important;font-family:var(--ff-m)!important;font-size:12px;text-anchor:middle;font-weight:600}
.ic-s{fill:var(--ict)!important;font-size:9.5px;text-anchor:middle;opacity:.7}
.pn{fill:var(--ict)!important;font-family:var(--ff-m)!important;font-size:8.5px;text-anchor:middle;opacity:.75}
.res{fill:var(--panel);stroke:var(--wire);stroke-width:1.3}
.dio{fill:var(--wire)}
.npn{fill:var(--panel);stroke:var(--wire);stroke-width:1.2}
.chn{font-family:var(--ff-m)!important;font-size:9px;fill:var(--muted)!important;text-anchor:middle}
.plug{fill:var(--panel);stroke:var(--accent);stroke-width:1.6}
.plug-t{font-family:var(--ff-m)!important;font-size:10.5px;font-weight:700;text-anchor:middle;fill:var(--accent)!important}
.tag{stroke:none} .tag.gn{fill:var(--g)} .tag.k{fill:var(--r)} .tag.mid{fill:var(--eb)} .tag.v5{fill:var(--v5)} .tag.gnd{fill:var(--gnd)} .tag.nc{fill:var(--hair)} .tag.feil{fill:var(--feil)} .tag.blk{fill:var(--blink)}
.tag-t{font-family:var(--ff-m)!important;font-size:9.5px;font-weight:700;fill:#fff!important}
.relay{fill:var(--panel);stroke:var(--fg);stroke-width:1.4}
.relay + text,.relay ~ .ic-t{fill:var(--fg)!important}
.coil{fill:var(--board);stroke:var(--wire)}

.figbox{position:relative}
.zbar{position:sticky;left:0;top:0;z-index:3;display:flex;gap:6px;justify-content:flex-end;margin-bottom:6px}
.zbar button{font:600 .85rem var(--ff-b);min-width:36px;height:34px;padding:0 10px;border-radius:8px;border:1px solid var(--hair);background:var(--board);color:var(--fg);cursor:pointer}
.zbar button:hover{border-color:var(--accent)}
.zbar .zl{font:500 .78rem var(--ff-m);color:var(--muted);align-self:center;margin-right:auto}
.figbox svg.zoomed{cursor:grab;touch-action:none}
.figbox svg.drag{cursor:grabbing}
.figbox.fs{position:fixed;inset:0;z-index:50;border-radius:0;margin:0;display:flex;flex-direction:column;overflow:hidden;padding:10px max(10px,env(safe-area-inset-right)) 10px max(10px,env(safe-area-inset-left))}
.figbox.fs svg{min-width:0;flex:1;width:100%;height:100%;touch-action:none}
body.nofs-scroll{overflow:hidden}
@media (max-width:600px){h1{font-size:1.6rem}}
"""

JS_ZOOM = r'''<script>
(function(){
  document.querySelectorAll('.figbox').forEach(function(box){
    var svg=box.querySelector('svg'); if(!svg) return;
    var vb0=svg.getAttribute('viewBox').split(/\s+/).map(Number);
    var vb=vb0.slice(), MAXZ=8;
    var bar=document.createElement('div'); bar.className='zbar';
    bar.innerHTML='<span class="zl">100 %</span><button data-z="out" aria-label="Zoom ut">−</button><button data-z="in" aria-label="Zoom inn">+</button><button data-z="reset">Tilpass</button><button data-z="fs">Fullskjerm</button>';
    box.insertBefore(bar,svg);
    var lbl=bar.querySelector('.zl'), fsb=bar.querySelector('[data-z=fs]');
    function apply(){
      var z=vb0[2]/vb[2];
      vb[2]=Math.min(vb0[2],Math.max(vb0[2]/MAXZ,vb[2])); vb[3]=vb[2]*vb0[3]/vb0[2];
      vb[0]=Math.min(vb0[0]+vb0[2]-vb[2],Math.max(vb0[0],vb[0]));
      vb[1]=Math.min(vb0[1]+vb0[3]-vb[3],Math.max(vb0[1],vb[1]));
      svg.setAttribute('viewBox',vb.join(' '));
      z=vb0[2]/vb[2]; lbl.textContent=Math.round(z*100)+' %';
      svg.classList.toggle('zoomed',z>1.01);
    }
    function toSvg(cx,cy){
      var r=svg.getBoundingClientRect();
      // preserveAspectRatio xMidYMid meet
      var s=Math.min(r.width/vb[2],r.height/vb[3]);
      var ox=r.left+(r.width-vb[2]*s)/2, oy=r.top+(r.height-vb[3]*s)/2;
      return {x:vb[0]+(cx-ox)/s, y:vb[1]+(cy-oy)/s, s:s};
    }
    function zoomAt(f,cx,cy){
      var p=cx==null?{x:vb[0]+vb[2]/2,y:vb[1]+vb[3]/2}:toSvg(cx,cy);
      var nw=Math.min(vb0[2],Math.max(vb0[2]/MAXZ,vb[2]/f)), k=nw/vb[2];
      vb[0]=p.x-(p.x-vb[0])*k; vb[1]=p.y-(p.y-vb[1])*k; vb[2]=nw; vb[3]=nw*vb0[3]/vb0[2];
      apply();
    }
    bar.addEventListener('click',function(e){
      var b=e.target.closest('button'); if(!b) return;
      var z=b.dataset.z;
      if(z==='in') zoomAt(1.5); else if(z==='out') zoomAt(1/1.5);
      else if(z==='reset'){vb=vb0.slice();apply();}
      else if(z==='fs'){var on=!box.classList.contains('fs');box.classList.toggle('fs',on);document.body.classList.toggle('nofs-scroll',on);fsb.textContent=on?'Lukk':'Fullskjerm';}
    });
    document.addEventListener('keydown',function(e){if(e.key==='Escape'&&box.classList.contains('fs')){fsb.click();}});
    // hjul: i fullskjerm alltid, ellers med Ctrl/Cmd (så siden fortsatt kan rulles)
    svg.addEventListener('wheel',function(e){
      if(!(box.classList.contains('fs')||e.ctrlKey||e.metaKey)) return;
      e.preventDefault(); zoomAt(Math.exp(-e.deltaY*0.002),e.clientX,e.clientY);
    },{passive:false});
    svg.addEventListener('dblclick',function(e){e.preventDefault();zoomAt(2,e.clientX,e.clientY);});
    // dra for å panorere, to fingre for å zoome
    var pts=new Map(), last=null, pinch=null;
    svg.addEventListener('pointerdown',function(e){
      if(!svg.classList.contains('zoomed')&&!box.classList.contains('fs')&&e.pointerType!=='mouse') return;
      pts.set(e.pointerId,{x:e.clientX,y:e.clientY}); svg.setPointerCapture(e.pointerId);
      if(pts.size===2){var a=Array.from(pts.values());pinch={d:Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y)};}
      last={x:e.clientX,y:e.clientY}; svg.classList.add('drag');
    });
    svg.addEventListener('pointermove',function(e){
      if(!pts.has(e.pointerId)) return;
      pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
      if(pts.size===2&&pinch){
        var a=Array.from(pts.values()), d=Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y);
        zoomAt(d/pinch.d,(a[0].x+a[1].x)/2,(a[0].y+a[1].y)/2); pinch.d=d; return;
      }
      if(pts.size===1&&last&&svg.classList.contains('zoomed')){
        var s=toSvg(0,0).s; vb[0]-=(e.clientX-last.x)/s; vb[1]-=(e.clientY-last.y)/s; apply();
      }
      last={x:e.clientX,y:e.clientY};
    });
    function up(e){pts.delete(e.pointerId); if(pts.size<2) pinch=null; if(!pts.size){last=null;svg.classList.remove('drag');} else {var v=Array.from(pts.values())[0];last={x:v.x,y:v.y};}}
    svg.addEventListener('pointerup',up); svg.addEventListener('pointercancel',up);
    apply();
  });
})();
</script>
'''

def build():
    rel_fix = ''
    html = f'''<title>Lyskryss koblingsnett</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&family=Space+Grotesk:wght@500;600;700&display=swap">
<style>{CSS}</style>
<div class="wrap">
<header>
  <div class="eyebrow">Fjøsangerveien × Lungegårdskaien · versjon 3 · 27. nov 2026 · plata etter det ekte krysset</div>
  <h1>Koblingsnett for lyskrysset</h1>
  <p class="lede">Alle ledningene i hele krysset, tegnet omtrent der delene står. Tre tegninger: plata sett ovenfra, hovedkortet og konfliktvakt-kortet. Pinner og porter følger Koblingsguiden i Notion. Det som er gjetning står i den gule boksen nederst. Zoom på tegningene med + og −, Ctrl + musehjul, dobbeltklikk eller to fingre i fullskjerm. Dra for å flytte rundt når du har zoomet.</p>
</header>

<section>
  <h2>1. Plata sett ovenfra</h2>
  <p>Nå er det det ekte krysset, ikke et lærebok-pluss. Veiene, feltene, gangfeltene og Bybanen er tegnet rett fra OpenStreetMap, i riktig målestokk og med nord opp. Fjøsangerveien er to adskilte kjørebaner med midtrabatt, og både sørfra og østfra har høyresvingen sitt eget svingefelt med trafikkøy. Stopplinjene står der OSM har lyssignal-nodene, og hver klynge fikk sitt eget: k1/k2 på nord-armen, k4 i hovedbanen og k3 i svingefeltet sørfra, k6 i venstresvingfeltene og k5 i svingefeltet østfra, k7/k8 fra Agnes Mowinckels gate. Hver lampe står ved stopplinja, til høyre for feltet sitt, bortsett fra venstresvingene (L2, L6) og L8, som står på venstre side. Sensorene ligger i feltet rett før stopplinja. Alle kabler går under plata og kommer opp i et hull ved masta.</p>
  <div class="figbox">{fig_plate()}</div>
  <div class="legend">
    <span style="color:var(--accent)"><i class="lg-line" style="border-top-style:dotted;border-top-width:5px"></i>kabelbunt under plata</span>
    <span style="color:var(--accent)"><i class="lg-line" style="border-top-style:dashed"></i>lampekabel, 4 ledere (+5 V, R, Gu, Gr)</span>
    <span style="color:var(--sen)"><i class="lg-line" style="border-top-style:dotted"></i>sensorkabel, 3 ledere (5 V, GND, signal)</span>
    <span style="color:var(--r)"><i class="lg-line" style="border-top-style:dashed"></i>utrykningslampe, 2 ledere</span>
  </div>
</section>

<section class="grid2">
  <div class="card">
    <h3>Ting kartet avslørte</h3>
    <ul>
      <li><b>Hvorfor ingenting går mot vest:</b> feltet fra krysset inn i Agnes Mowinckels gate er bussfelt (rødt på tegningen). Bussen er utelatt, så ingen klynge.</li>
      <li><b>Nord-armen har fire felt:</b> ett venstresvingfelt (k2, også U-sving på ekte) og tre rett fram (k1).</li>
      <li><b>Østfra er det tre felt</b> som deler seg: to venstresvingfelt (k6) og ett høyresvingfelt (k5) som går rundt en trafikkøy.</li>
      <li><b>Sørfra:</b> tre felt rett fram (k4) og et eget svingefelt mot Lungegårdskaien (k3) bak en trafikkøy.</li>
    </ul>
  </div>
  <div class="card">
    <h3>Ikke med i modellen (ennå)</h3>
    <ul>
      <li><b>Bybanen</b> krysser Agnes Mowinckels gate ca. 50 m vest for krysset, med egne signaler. Tegnet som pynt.</li>
      <li><b>Gangfeltene</b> (stripene): seks signalregulerte rundt krysset, alle på sør- og østsiden. Krever en fjerde 595.</li>
      <li><b>Vestre Strømkaien</b> og utkjøringen sør for krysset har egne lys som ikke hører til våre 8 klynger.</li>
    </ul>
  </div>
</section>

<section>
  <h2>2. Hovedkortet</h2>
  <p>Arduinoen til venstre, de tre 74HC595-ene øverst, og under hver brikke sine åtte lyskanaler. Hver kanal er 1 kΩ inn på basen, NPN, og 220 Ω fra kollektoren ut til pluggen. Lampene har felles anode, så pluggens første pinne er +5 V og de tre andre går til kollektorene. Grønne kanaler sender en avgrening til vakta (G1–G8). Gule kanaler har to 1N4148, en fra 595 og en fra BLINK-bussen.</p>
  <div class="figbox">{fig_main()}</div>
  <div class="legend">
    <span style="color:var(--v5)"><i class="lg-line"></i>5 V</span>
    <span style="color:var(--gnd)"><i class="lg-line"></i>GND</span>
    <span style="color:var(--dat)"><i class="lg-line"></i>DATA</span>
    <span style="color:var(--clk)"><i class="lg-line"></i>KLOKKE</span>
    <span style="color:var(--lat)"><i class="lg-line"></i>LATCH</span>
    <span style="color:var(--r)"><i class="lg-line"></i>rød kanal</span>
    <span style="color:var(--y)"><i class="lg-line"></i>gul kanal</span>
    <span style="color:var(--g)"><i class="lg-line"></i>grønn kanal / G-avgrening</span>
    <span style="color:var(--eb)"><i class="lg-line"></i>emitterbuss</span>
    <span style="color:var(--blink)"><i class="lg-line" style="border-top-style:dashed"></i>BLINK</span>
    <span style="color:var(--sen)"><i class="lg-line"></i>sensor</span>
  </div>
  <p class="lede" style="font-size:.9rem">Arduino-pinnene er samlet på to sider av tegningen for å slippe kryssende ledninger. På en ekte Uno sitter D0–D13 langs øverste kant, og A0–A5, 5V og GND langs nederste. I Tinkercad får du ikke plass til alt på ett brett: bruk to fulle koblingsbrett for hovedkortet (brikke #1–#2 på det ene, #3 på det andre), og et tredje for vakta.</p>
</section>

<section>
  <h2>3. Konfliktvakt-kortet</h2>
  <p>Logikken leser G1–G8 og gir FEIL høy hvis to klynger som krysser har grønt samtidig. Her er ledningene merket med navn i stedet for tegnet, ellers blir det spagetti: <b>like navn er samme ledning</b>. Grønne merker er G-signaler, røde er alarmene K1–K6, grå er mellomledd.</p>
  <div class="figbox">{fig_vakt()}</div>
</section>

<section>
  <h2>4. Pluggene</h2>
  <div class="tbl"><table>
  <thead><tr><th>Plugg</th><th>Går til</th><th>Pinner</th><th>Kabel</th></tr></thead>
  <tbody>
  <tr><td>J1–J8</td><td>Lampe L1–L8 (klynge 1–8)</td><td>+5 V · R · Gu · Gr</td><td>4 ledere regnbuekabel</td></tr>
  <tr><td>J9</td><td>Sensorer S1–S8</td><td>S1 D2 · S2 D3 · S3 D4 · S4 D5 · S5 D6 · S6 D7 · S7 A0 · S8 A1 · 5V · GND</td><td>3 ledere per sensor (knapp bruker bare signal + GND)</td></tr>
  <tr><td>J10</td><td>Utrykningslampe U</td><td>D12 via 220 Ω · GND</td><td>2 ledere</td></tr>
  <tr><td>J11</td><td>Hovedkort ↔ vakt-kort</td><td>G1–G8 · BLINK · EBUS · GND</td><td>11 ledere flatkabel på kortet</td></tr>
  <tr><td>D11</td><td>FEIL-signal til Arduino</td><td>74HC14 pinne 6, høy = feil</td><td>1 leder</td></tr>
  </tbody></table></div>
</section>

<section>
  <h2>5. Alle 24 lyskanalene</h2>
  <div class="tbl"><table>
  <thead><tr><th>Bit</th><th>595-pinne</th><th>Klynge</th><th>Farge</th><th>Plugg</th><th>Emitter til</th><th>Ekstra</th></tr></thead>
  <tbody>{chan_table()}</tbody></table></div>
</section>

<section class="grid2">
  <div class="card warn">
    <h3>Antakelser jeg har gjort (si fra hvis noe er feil)</h3>
    <ul>
      <li><b>Felles anode på lampene</b>, som Koblingsguiden. Da må 220 Ω sitte mellom kollektoren og pluggen i stedet for på anodesiden. Samme strøm, bare flyttet. Velger du felles katode, må hele kanalen tegnes om.</li>
      <li><b>De 8 blink-diodene sitter på hovedkortet</b>, ved hver gule kanal, matet av én BLINK-ledning fra 555 pinne 3. Elektrisk det samme som i guiden, men 1 ledning over i stedet for 8.</li>
      <li><b>FEIL til Arduino på D11</b>, men <code>test_konfliktvakt.ino</code> leser A3. En av dem må endres.</li>
      <li><b>Elektronikkboksen i nordøst-hjørnet</b>, der busstasjonen er på ekte. Det er det største tomme feltet på plata. Utrykningsknapp og reset-knapp på lokket.</li>
      <li><b>Utrykningslampa (D12) på sør-armen</b>, før S4, slik du sa. Den står på østsiden, utenfor svingefeltet til k3. Selve avstanden er anslått.</li>
      <li><b>Mastene står der jeg tror de står.</b> OSM har stopplinjene, ikke selve mastene. Sjekk fra Bybanen neste gang du kjører forbi.</li><li><b>S7 og S8 deler ett felt.</b> På ekte er det bare ett felt inn fra Agnes Mowinckels gate, for både høyre (k7) og rett fram/venstre (k8). Ekte kryss kan ikke vite hvor bilen skal før den svinger. I modellen ligger S7 i høyre halvdel og S8 i venstre, så du må sette lekebilen på riktig side. Alternativ: slå k7 og k8 sammen til én sensor.</li><li><b>S1 ligger i midterste rett fram-felt</b>, S4 også. Det er tre felt rett fram begge veier, men én sensor per klynge holder.</li>
    </ul>
  </div>
  <div class="card">
    <h3>Ting som er lett å rote til</h3>
    <ul>
      <li>Ubrukte innganger til jord: AND-B pinne 9, 10, 12, 13 og 74HC14 pinne 9, 11, 13. OR-brikkene bruker alle 12 porter.</li>
      <li>Lusa mellom EBUS og GND må på i steg 1–5, ellers lyser verken rødt eller grønt. Ta den av når rele 2 er koblet.</li>
      <li>1N4007 over relespolene med stripa mot 5 V. Feil vei = kortslutning når releet slår inn.</li>
      <li>2N2222 og BC547 har forskjellig benrekkefølge. Hold musa over benet i Tinkercad.</li>
      <li>Fysisk: lys og releer på ekstern 5 V, Arduino på USB, <b>felles jord, ikke felles pluss</b>.</li>
      <li>100 nF ved hver IC (10 stk.) og 470 µF over skinna.</li>
    </ul>
  </div>
</section>
</div>
'''
    html += JS_ZOOM
    open(OUT, 'w').write(html)

build()
