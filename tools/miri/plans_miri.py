"""Miri's own places, by hand: the Malaysian post at Sungai Tujoh (ICQS), the toll plaza before the ASEAN Bridge and the two Emarts. Same words as tools/posts/plans.py; metres from the centre, x east, y south.
Outlines (of=...): the building of cand_miri.py that holds or is nearest to that point, from OpenStreetMap. Lanes, booths and the toll plaza stand where OpenStreetMap has them. Known: foreign cars pay the toll, Malaysian cars do not
(OpenStreetMap note; RM10 one way, Daily Express 18 May 2015, today's price not checked); Malaysian and foreign cars queue apart at the ICQS (UKAS Sarawak, 2026). Typical, not copied from photos: wording, wall colours, signs, booths, barriers."""
from math import pi
from plans import face, road, flags, lamps, BLUE, WHITE, CREAM, GREEN, YEL
MY, SW = dict(kind='my'), dict(kind='sw'); RED = '#b3261e'
def st(id, what, x, y, **k): return dict(t='st', id=id, what=what, at=(x, y), **k)
SITES = {
 'icqs': dict(name='Sungai Tujoh ICQS, Sarawak', at=[-26920., 2400.], r=165, pack='miri'),
 'mytoll': dict(name='Batang Baram toll plaza, Miri', at=[-27016., 3583.], r=80, pack='miri'),
 'emartr': dict(name='Emart Riam, Miri', at=[-35965., 28847.], r=205, pack='miri'),
 'emartt': dict(name='Emart Tudan, Miri', at=[-30744., 13933.], r=195, pack='miri')}
FOREIGN = ['KENDERAAN ASING', 'FOREIGN VEHICLES']; LOCAL = ['KENDERAAN MALAYSIA', 'MALAYSIAN VEHICLES']
PLANS = {
 'icqs': dict(yard=[[(-50, -61), (56, -58), (52, 43), (-50, 40)], [(-60, 40), (30, 43), (30, 75), (-45, 72)]], items=[
  dict(t='can', of=(40, -8), h=6., th=1.4, roof='#dfe5ea', fas=WHITE, band=BLUE, step=9, col=.6), dict(t='can', of=(-36, -11), h=6., th=1.4, roof='#dfe5ea', fas=WHITE, band=BLUE, step=9, col=.6),
  dict(t='bld', n='middle hall', of=(3, -9), h=8.2, f=2, k='office', wall=WHITE, roof='#a3adb6', band=BLUE), dict(t='bld', n='departure hall', of=(-60, -14), h=7.4, f=2, k='office', wall=WHITE, roof='#a4abb3', band=BLUE), dict(t='bld', n='arrival hall', of=(64, -6), h=7.4, f=2, k='office', wall=WHITE, roof='#a1aab4', band=BLUE),
  st('my1', 'in', 33.6, 0, size=(2.6, 1.6)), st('my2', 'in', 41.8, 0, size=(2.6, 1.1), gap=.48), st('my3', 'in', 50.7, 0, size=(2.6, 1.5)),
  st('mo1', 'out', -25.3, 0, size=(2.6, 1.6)), st('mo2', 'out', -34.5, 0, size=(2.6, 1.6)), st('mo3', 'out', -42.9, 0, size=(2.6, 1.1), gap=.5),
  face(42.7, -58.45, pi + .04, 22, ['SELAMAT DATANG KE SARAWAK', 'WELCOME TO SARAWAK, MALAYSIA'], 5.95, 1.5, bg=BLUE, fg='#fff'), face(-37.4, 39.5, .03, 22, ['KOMPLEKS ICQS SUNGAI TUJOH'], 5.95, 1.5, bg=BLUE, fg='#fff'),
  face(33.9, -14, pi + .04, 4.4, FOREIGN, 4.5, 1.05, bg=GREEN), face(42.4, -14, pi + .04, 5.6, FOREIGN, 4.5, 1.05, bg=GREEN), face(51.2, -14, pi + .04, 4.4, LOCAL, 4.5, 1.05, bg='#1c3f94'),
  face(-25, 13, .03, 5.6, LOCAL, 4.5, 1.05, bg='#1c3f94'), face(-34, 13, .03, 4.4, FOREIGN, 4.5, 1.05, bg=GREEN), face(-42.6, 13, .03, 5.6, FOREIGN, 4.5, 1.05, bg=GREEN),
  road(22, -92, pi + .1, ['IMIGRESEN MALAYSIA', 'SEDIAKAN PASPORT'], 4.6, 2., bg=BLUE), road(-24, -84, 0, ['SELAMAT JALAN', 'JUMPA LAGI DI SARAWAK'], 4.6, 2., bg=GREEN), road(-52, 60, .5, ['BRUNEI', 'SEMPADAN DI HADAPAN'], 4.6, 2., bg=BLUE),
  dict(t='flag', at=(12, -48), h=10, **MY), dict(t='flag', at=(16, -48), h=10, **SW), dict(t='flag', at=(0, 28), h=10, **MY), dict(t='flag', at=(4, 28), h=10, **SW),
  *lamps((28, -64, 0), (20, -58, 2.4), (-22, -66, 3.1), (-20, 46, 3.1), (28, 48, 0), (-6, 72, 1.5), (-70, 78, 1.2)), dict(t='tree', at=[(-60, 30), (-64, 40), (-56, -58), (-60, -72), (0, -62), (10, -68), (62, 40), (70, 52), (62, -52), (74, -60), (0, 50), (60, 66), (-20, 62), (-70, 60)])]),
 'mytoll': dict(yard=[[(-31, -24), (32, -17), (28, 24), (-34, 17)]], items=[
  dict(t='can', of=(0, 0), h=5.6, th=1.5, roof='#c98a5a', fas=WHITE, band='#c0392b', step=8, col=.6),
  st('ts', 'toll', 7.2, 0, size=(3.2, 1.5), gap=.8), st('tn', 'toll', -6.6, 0, size=(3.2, 1.5), gap=.8),
  face(1, -10.75, pi + .111, 26, ['PLAZA TOL BATANG BARAM'], 5.65, 1.25, bg='#1d6b3a', fg='#fff'), face(-1.4, 11.1, .111, 26, ['PLAZA TOL BATANG BARAM'], 5.65, 1.25, bg='#1d6b3a', fg='#fff'),
  road(17.5, -40, pi + .1, ['TOL / TOLL', 'KENDERAAN ASING RM10', 'KENDERAAN MALAYSIA PERCUMA'], 4.8, 2.4, bg='#1d6b3a'), road(-18.5, 44, .1, ['TOL / TOLL', 'KENDERAAN ASING RM10', 'KENDERAAN MALAYSIA PERCUMA'], 4.8, 2.4, bg='#1d6b3a'),
  dict(t='flag', at=(0, -18), h=9, **MY), *lamps((20, -30, 3.2), (-16, -30, 0), (13, 32, 3.2), (-20, 32, 0))]),
 'emartr': dict(yard=[[(-66, 100), (-30, 156), (-12, 174), (8, 172), (62, 132), (112, 92), (84, 76), (44, 18), (44, -26), (78, -34), (106, -92), (100, -110), (70, -120), (16, -124), (-46, -72), (-62, 8)]],
  bays=[(53.3, 119, 2.437, 22, 5), (62.9, 129.8, 2.437, 24, 5), (43.3, 109, 2.428, 24, 5), (49.9, 116.8, 2.428, 26, 5), (33.3, 99, 2.464, 22, 5), (39.9, 106.8, 2.464, 24, 5)], items=[
  dict(t='bld', n='Emart Riam', of=(0, 0), minus=[(41, -71)], h=13.4, f=2, k='mall', wall='#f3efe4', roof='#b9bcbd', band=RED), dict(t='bld', n='Emart Hotel', of=(41, -71), h=26, f=8, k='flats', wall='#efe6d2', roof='#a9adb0', band=RED),
  dict(t='can', of=(5, 109), h=5.4, th=1.1, roof='#cfd3d6', fas=RED, step=8), dict(t='can', of=(-53, 48), h=5.4, th=.8, roof='#cfd3d6', fas=WHITE, band=RED, step=8),
  face(.35, 103.2, -.641, 26, ['EMART'], 7.4, 5., bg=RED, fg='#fff'), face(-62.5, 60, pi / 2 + .15, 9, ['EMART RIAM'], 5.42, .75, bg=RED, fg='#fff'), face(53.4, -85.2, -2.147, 20, ['EMART HOTEL'], 21.5, 2.6, bg='#f7f3ea', fg=RED),
  face(24.75, 19.3, -1.434, 18, ['EMART'], 8, 3.6, bg=RED, fg='#fff'), *lamps((20, 128, -2.2), (52, 112, 2.3), (-8, 150, -1), (-36, 124, 1))]),
 'emartt': dict(yard=[[(-88, -126), (146, -126), (146, 34), (126, 40), (126, 120), (-82, 122)]], bays=[(99, -98, pi / 2, 66, 5), (117, -124, pi / 2, 84, 5), (128, -96, pi / 2, 48, 5), (136, -90, pi / 2, 42, 5)], items=[
  dict(t='bld', n='Emart Tudan', of=(-3, -2), h=11.1, f=2, k='mall', wall='#f3efe4', roof='#b9bcbd', band=RED), dict(t='can', of=(30, -99), h=3., th=.35, roof='#b9bcbd', step=6, inset=.5, col=.25), dict(t='can', of=(-49, -99), h=3., th=.35, roof='#b9bcbd', step=6, inset=.5, col=.25),
  face(69.3, -2, -pi / 2, 28, ['EMART'], 5.4, 4.8, bg=RED, fg='#fff'), face(-4, 81.6, 0, 26, ['EMART TUDAN'], 6, 3.6, bg=RED, fg='#fff'), *lamps((105, -60, 0), (105, 0, 0), (105, 50, 0), (146, -40, 3.1))])}
