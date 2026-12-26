"""The checkpoints themselves, by hand: roofs over the lanes, booths, barriers, signs, flags, yards. Metres from the post's centre (posts.json), x east, y south; angles in radians, from east towards south.
Where each measure comes from: roofs and offices at Ujong Jalan, Labu, Kuala Lurah and Sungai Tujoh are read off the 2023 height map (Google Open Buildings 2.5D) and OpenStreetMap; wording, flags, booths and barriers are typical of a Brunei post, not copied."""
from math import pi
BLUE, CREAM, WHITE, GREEN, YEL = '#1c4f8f', '#f1ead8', '#f5f4ef', '#0b5d3b', '#f3c613'
def face(x, y, a, w, s, y0, h=1.1, bg=CREAM, fg='#1f2a44', **k): return dict(t='sign', at=(x, y, a), size=(w, h), y=y0, s=s, bg=bg, fg=fg, **k)  # a board on a wall or a roof edge; a = the way its right-hand side points for someone reading it
def road(x, y, a, s, w=4.2, h=1.9, y0=2.3, **k): return dict(t='sign', at=(x, y, a), size=(w, h), y=y0, s=s, legs=2, **k)  # a road sign on two legs
def flags(*p, **k): return [dict(t='flag', at=q, **k) for q in p]
def lamps(*p): return [dict(t='lamp', at=q) for q in p]
JIPK = 'JABATAN IMIGRESEN DAN PENDAFTARAN KEBANGSAAN'
WELCOME = ['SELAMAT DATANG KE', 'NEGARA BRUNEI DARUSSALAM']
BYE = ['SELAMAT JALAN', 'NEGARA BRUNEI DARUSSALAM']

PLANS = {
 'kl': dict(yard=[[(-28, -40), (-3, -40), (-6, 34), (-28, 34)], [(14, -30), (23, -30), (23, 36), (13, 36)], [(-6, -26), (16, -26), (14, 17), (-6, 17)]], items=[
  dict(t='bld', n='west office', r=(-17.6, -.5, 15, 27, .02), h=3.9, f=1, k='office', wall=CREAM, roof='#a9502f', roofType='flat'),
  dict(t='bld', n='east office', r=(19.2, .4, 6, 26, .02), h=3.9, f=1, k='office', wall=CREAM, roof='#c9c6bd', roofType='flat'),
  dict(t='can', r=(-1.4, -.5, 48, 30.5, .03), h=5.2, th=1.1, roof='#e3e0da', fas=WHITE, band='#7c2f35', step=6.5),
  dict(t='can', r=(-8.2, -40, 4, 19, .05), h=2.7, th=.25, roof='#b9bcbd', step=5, inset=.4, col=.2), dict(t='can', r=(-6.2, -59, 4, 15, .13), h=2.7, th=.25, roof='#b9bcbd', step=5, inset=.4, col=.2),
  dict(t='can', r=(-13, 23, 9, 8, .03), h=2.8, th=.3, roof='#b9bcbd', step=5, inset=.4, col=.25),
  dict(t='lane', at=(-7, -4), fwd=-1), dict(t='lane', at=(-7, 7), fwd=-1), dict(t='lane', at=(15, 4), fwd=1), dict(t='lane', at=(15, -7), fwd=1),
  face(-1.9, 14.88, .03, 30, WELCOME, 5.75, 1.05, bg='#7c2f35', fg='#ffffff'), face(-.9, -15.9, pi + .03, 30, ['POS KAWALAN IMIGRESEN KUALA LURAH'], 5.75, 1., bg='#7c2f35', fg='#ffffff'),
  face(-1.9, 15.1, .03, 7, ['MASUK / ENTRY'], 4.6, .8, bg=GREEN, fg='#fff'), face(9.6, -15.8, pi + .03, 7, ['KELUAR / EXIT'], 4.6, .8, bg=GREEN, fg='#fff'),
  road(-4.6, 46, .1, ['PERLAHAN', 'IMIGRESEN DI HADAPAN'], bg=YEL, fg='#111'), road(-2, -100, .3, ['BANDAR SERI BEGAWAN'], 4.2, 1.1, bg=GREEN), road(28.5, -70, pi + .25, ['SEMPADAN 200 m', 'SEDIAKAN PASPORT'], bg=BLUE),
  dict(t='word', at=(8.5, -30), s='PERLAHAN'), dict(t='word', at=(1, 24), s='PERLAHAN'),
  *flags((-24, -20), (-24, -24), (-24, -28)), *lamps((-10, -26, 0), (17.5, -24, pi), (-9.5, 32, 0), (16, 38, pi)), dict(t='tree', at=[(-27, 34), (-30, 24), (-31, 10), (-31, -4), (-31, -18), (27, 20), (28, 8), (28, -6), (27, -20)])]),

 'labu': dict(yard=[[(-32, -10), (-12, -40), (12, -36), (36, -12), (30, 26), (12, 34), (-28, 12)]], drop=[], items=[
  dict(t='bld', n='middle office', r=(9.6, .4, 18, 4.2, .575), h=4.2, f=1, k='office', wall=CREAM, roof='#c9c6bd', roofType='flat'),
  dict(t='bld', n='south office', r=(-5.8, 14.8, 14, 7, .57), h=4.2, f=1, k='office', wall=CREAM, roof='#c9c6bd', roofType='flat'),
  dict(t='bld', n='north office', r=(13.6, -18.2, 13, 6, .57), h=4.2, f=1, k='office', wall=CREAM, roof='#c9c6bd', roofType='flat'),
  dict(t='can', r=(4.2, -.6, 37.5, 36, .44), h=7.6, th=.9, roof='#d6d8d6', fas=WHITE, band=BLUE, hip=3.0, step=8, col=.7),
  dict(t='lane', at=(-10, 6), fwd=1), dict(t='lane', at=(20, -10), fwd=1),
  face(21.3, 7.45, .44 - pi / 2, 24, WELCOME, 7.95, .85, bg=BLUE, fg='#ffffff'), face(-12.9, -8.6, .44 + pi / 2, 24, ['POS KAWALAN IMIGRESEN LABU'], 7.95, .85, bg=BLUE, fg='#ffffff'),
  road(41.6, 51.6, -.7, ['PERLAHAN', 'IMIGRESEN DI HADAPAN'], bg=YEL, fg='#111'), road(-62, -43.5, pi / 2, ['SEMPADAN 200 m', 'SEDIAKAN PASPORT'], bg=BLUE),
  dict(t='word', at=(-33, -31), s='PERLAHAN'), dict(t='word', at=(40, 37), s='PERLAHAN', rev=0),
  *flags((-14, -34), (-10, -35.5), (-6, -37)), *lamps((-22, 4, 0), (33, -4, pi), (-24, -35, 1.5), (27, 34, -1.5)), dict(t='tree', at=[(-34, 10), (-28, 20), (-16, 26), (-2, 30), (26, -26), (36, -16), (46, 0), (54, 14)])]),

 'ujong': dict(yard=[[(-52, -14), (100, -15), (96, 18), (-46, 27)], [(-20, -44), (64, -54), (64, -36), (-20, -36)], [(-24, 38), (48, 28), (48, 40), (-24, 52)]], drop=[(12, -28), (20, 30)], items=[
  dict(t='bld', n='main building', p=[(-2, -8.4), (40.5, -13.2), (43, 7), (3, 13.5), (-1.5, 11)], h=9.4, f=2, k='office', wall=WHITE, roof='#5f6f9c', roofType='hip', band=BLUE),
  dict(t='bld', n='porch', r=(-5.6, 4.5, 6.5, 8, -.087), h=5.2, f=1, k='office', wall=WHITE, roof='#5f6f9c', roofType='flat'),
  dict(t='bld', n='north-west block', r=(-7, -46.6, 14, 13, -.12), h=7.2, f=2, k='office', wall=CREAM, roof='#8fa6c9'), dict(t='bld', n='north-east block', r=(52, -45.6, 21, 9, -.1), h=5.2, f=1, k='office', wall=CREAM, roof='#7c86a8'), dict(t='bld', n='south-west block', r=(-11, 46.4, 21, 8.6, -.1), h=5.2, f=1, k='office', wall=CREAM, roof='#7c86a8'),
  dict(t='can', r=(12, -31.4, 52, 20, -.156), h=5.4, th=1.1, roof='#6f7ba3', fas=WHITE, band=BLUE, hip=2.0, step=7.5, col=.6), dict(t='can', r=(20, 26.4, 54, 17, -.148), h=5.4, th=1.1, roof='#6f7ba3', fas=WHITE, band=BLUE, hip=1.8, step=7.5, col=.6),
  dict(t='lane', at=(4, -20), fwd=1), dict(t='lane', at=(20, -22), fwd=1), dict(t='lane', at=(12, -45), fwd=1), dict(t='lane', at=(30, 34), fwd=1), dict(t='lane', at=(12, 36), fwd=1), dict(t='lane', at=(20, 14), fwd=1),
  face(-13.8, -27.35, -.156 + pi / 2, 18, WELCOME, 5.95, 1.05, bg=BLUE, fg='#fff'), face(37.8, -35.45, -.156 - pi / 2, 18, ['IMIGRESEN  KASTAM'], 5.95, .9, bg=BLUE, fg='#fff'),
  face(46.85, 22.4, -.148 - pi / 2, 15.5, ['IMIGRESEN  KASTAM'], 5.95, .9, bg=BLUE, fg='#fff'), face(-6.85, 30.4, -.148 + pi / 2, 15.5, ['UJONG JALAN'], 5.95, .9, bg=BLUE, fg='#fff'),
  face(20, -11.05, pi - .112, 30, ['KOMPLEKS KAWALAN DAN PEMERIKSAAN', 'UJONG JALAN'], 7.9, 1.6, bg=WHITE), face(23, 10.4, -.162, 30, ['KOMPLEKS KAWALAN DAN PEMERIKSAAN', 'UJONG JALAN'], 7.9, 1.6, bg=WHITE),
  road(-55, -34, pi / 2 - .1, WELCOME, 5, 2., bg=GREEN), road(76, 25.5, -pi / 2 - .1, ['SEMPADAN 400 m', 'SEDIAKAN PASPORT'], bg=BLUE),
  dict(t='word', at=(-34, -25), s='PERLAHAN'), dict(t='word', at=(58, 31), s='PERLAHAN'),
  *flags((-12, -8), (-12, -4), (-12, 0)), *lamps((-30, -13, -1.6), (60, -13, -1.6), (84, -13, -1.6), (-34, 23, 1.6), (60, 18, 1.6), (84, 22, 1.6)), dict(t='tree', at=[(-46, -8), (-46, 4), (-46, 16), (-26, 0), (-26, 10), (52, 0), (92, -8), (92, 6), (72, -44), (84, -46), (56, 44), (70, 46), (-34, 58), (-46, 60)])]),

 'tujoh': dict(yard=[[(-100, -40), (-8, -42), (6, -20), (20, -34), (60, -76), (134, -72), (150, -40), (140, 14), (80, 16), (10, 12), (-20, 30), (-100, 20)], [(0, 30), (100, 32), (90, 56), (-10, 56)], [(50, -150), (128, -150), (120, -92), (60, -92)]], drop=[(-66, -26), (-36, -26), (30, 18), (64, 22), (85, -110)], items=[
  dict(t='can', p=[(-88, -14), (-74, -9), (-41, -39), (-55, -44)], h=5.2, th=.9, roof='#c9a9a0', fas=WHITE, band='#8a3b32', step=7, col=.5), dict(t='can', p=[(-52, -12), (-45, -8), (-13, -35), (-20, -39.5)], h=5.2, th=.9, roof='#c9a9a0', fas=WHITE, band='#8a3b32', step=7, col=.5),
  dict(t='can', p=[(10, 30), (21, 34), (54, 3), (42, .5)], h=5.2, th=.9, roof='#c9a9a0', fas=WHITE, band='#8a3b32', step=7, col=.5), dict(t='can', p=[(45, 31), (52, 36), (82, 8), (74, 3.5)], h=5.2, th=.9, roof='#c9a9a0', fas=WHITE, band='#8a3b32', step=7, col=.5),
  dict(t='can', r=(-65, -46.4, 28, 9, .066), h=4.4, th=.6, roof='#b9bcbd', fas=WHITE, step=7),
  dict(t='can', p=[(94, -148), (114, -146), (101, -118), (94, -104), (97, -90), (109, -73), (96, -69), (84, -78), (75, -95), (76, -108), (86, -128)], h=8.2, th=1.6, roof='#f3f3f0', fas=WHITE, band=YEL, step=9, col=1.),
  dict(t='lane', at=(-70, -12), fwd=1), dict(t='lane', at=(-40, -11), fwd=1), dict(t='lane', at=(-62, -36), fwd=1), dict(t='lane', at=(30, 10), fwd=1), dict(t='lane', at=(62, 14), fwd=1), dict(t='lane', at=(40, 32), fwd=1), dict(t='lane', at=(76, -92), fwd=1),
  face(-71.6, -29.1, pi - .74, 22, WELCOME, 5.65, .85, bg='#8a3b32', fg='#fff'), face(67.1, 22.1, -.75, 24, ['POS KAWALAN IMIGRESEN SUNGAI TUJOH'], 5.65, .85, bg='#8a3b32', fg='#fff'),
  road(-98, -14, pi / 2, WELCOME, 5, 2., bg=GREEN), road(112, 37, -pi / 2, ['SEMPADAN 200 m', 'SEDIAKAN PASPORT'], bg=BLUE),
  dict(t='word', at=(-92, -24), s='PERLAHAN'), dict(t='word', at=(92, 25), s='PERLAHAN'),
  *flags((12, -14), (15, -17), (18, -20)), *lamps((-96, -10, -1.5), (-24, -12, -1.5), (24, -34, -2.2), (0, 12, 1.5), (90, 12, 1.5), (120, 14, 1.5)), dict(t='tree', at=[(-96, 24), (-80, 30), (-64, 36), (-48, 30), (-34, 20), (36, -12), (60, -12), (84, -12), (108, -14), (124, -30), (124, -52), (44, -56)])]),

 'sub': dict(yard=[[(-20, 2), (-3, 6), (8, 10), (0, 40), (-16, 38), (-22, 28)]], drop=[(-13, 17), (-4, 23)], items=[
  dict(t='bld', n='post', r=(-13.6, 14.4, 11.5, 4.6, 1.942), h=3.2, f=1, k='office', wall=CREAM, roof='#7f95b8', roofType='hip', band='#1c4f8f'),
  dict(t='can', r=(-2.4, 28.6, 13, 3, 1.942), h=2.7, th=.25, roof='#b9bcbd', step=4.5, inset=.4, col=.2),
  dict(t='fence', p=[(-20.5, 27.4), (-6.8, 32.7)], h=1.1, c='#c33'), dict(t='fence', p=[(-20.5, 27.4), (-23.5, 18)], h=2.1),
  face(-11.2, 15.3, 1.942 + pi, 9.5, ['SUB POS KAWALAN IMIGRESEN KUALA LURAH'], 2.75, .55, bg=BLUE, fg='#fff'),
  road(-13.4, 30.6, .37 + pi, ['BERHENTI / STOP', 'PEJALAN KAKI SAHAJA'], 3.6, 1.5, 1.6, bg='#b3261e'), road(8, 8, 2 + pi / 2 + .0, ['SEMPADAN DI HADAPAN'], 3.2, .9, 2.2, bg=YEL, fg='#111'),
  *flags((-9.6, 6.4)), *lamps((2.6, 16, 2.6)), dict(t='cones', a=(-9, 24.5), b=(-13.5, 23), n=4), dict(t='tree', at=[(-22, 8), (-24, 2), (10, 26), (10, 34)])]),

 'putat': dict(yard=[[(3, 24), (14, 26), (20, 40), (12, 46), (4, 36)]], drop=[(15, 50)], items=[
  dict(t='bld', n='post', r=(12.6, 34.4, 3.4, 3.0, .5), h=2.7, f=1, k='plain', wall=WHITE, roof='#3d6fae', roofType='hip'), dict(t='can', r=(15.6, 39.4, 6, 4.4, .5), h=2.6, th=.25, roof='#3d6fae', step=4, inset=.4, col=.18),
  dict(t='deck', v=dict(p=[(13.5, 42.5), (17.6, 40), (27, 55), (23, 57.6)], y=1.1)), dict(t='deck', v=dict(p=[(18, 60.5), (30.5, 53), (33, 57), (20.5, 64.5)], y=1.0)),
  dict(t='boat', v=[35, 60, -.54, '#e8e6df', '#1c4f8f']), dict(t='boat', v=[24, 66.5, -.54, '#d9e4ea', '#a33']),
  face(11.05, 33.55, .5 + pi / 2, 2.8, ['IMIGRESEN PUTAT'], 2.3, .45, bg=BLUE, fg='#fff'), road(6.4, 35.4, .5 + pi / 2, ['POS KAWALAN PUTAT', 'IMIGRESEN DAN KASTAM'], 3.4, 1.2, 1.6, bg=BLUE), *flags((9.4, 37.6), h=7), *lamps((17.4, 34.6, 2.4))]),

 'wharf': dict(yard=[], looks=[dict(near=(6, 8), k=4, w=CREAM, band=BLUE, sign=[dict(t='PELABUHAN KUALA BELAIT', at=[24, -14], w=20, h=1.3, y=4.4, bg='#f5f4ef', fg='#1c4f8f')]), dict(near=(-22, -19), k=4, w=CREAM, sign=[dict(t='IMIGRESEN  KASTAM', at=[-6, -36], w=10, h=1.0, y=2.7, bg='#1c4f8f', fg='#ffffff')])], items=[
  dict(t='booth', at=(29, -8, .6)), *flags((14, -12), (17, -10)), *lamps((2, -8, .9), (34, 14, 2.4)), dict(t='boat', v=[-20, 16, .66, '#e8e6df', '#1c4f8f']), dict(t='tree', at=[(-4, -34), (42, 0), (48, 8)])]),

 'muara': dict(yard=[[(20, -10), (32, -16), (40, 6), (28, 16)]], looks=[dict(near=(3, 3), k=4, w=CREAM, band=BLUE, sign=[dict(t='IMIGRESEN  KASTAM  PELABUHAN MUARA', at=[26.4, -13.3], w=10, h=.9, y=5.4, bg='#1c4f8f', fg='#ffffff')])], items=[
  dict(t='can', r=(25.4, 3.4, 9, 16, -.59), h=5.2, th=.9, roof='#e9e9e6', fas=WHITE, band=BLUE, step=6, inset=.7), dict(t='booth', at=(23.2, 5.2, .98)), dict(t='booth', at=(29.2, .8, .98)), dict(t='cones', a=(31, 14), b=(36, 22), n=4),
  face(20.4, -3.4 - .7, pi - .59, 8, ['PELABUHAN MUARA'], 5.7, .8, bg=BLUE, fg='#fff'), *flags((12, 18), (15, 21)), *lamps((16, 14, -.6), (38, 8, 2.6))]),

 'serasa': dict(yard=[[(-64, -52), (-34, -52), (-34, 14), (-64, 14)]], drop=[(-48.7, -17.8), (-31, -25)], looks=[dict(near=(20, 35), k=3, w=WHITE, band=BLUE, sign=[dict(t='TERMINAL FERI PENUMPANG SERASA', at=[-60, 35], w=17, h=1.6, y=6., bg='#f5f4ef', fg='#1c4f8f')])], items=[
  dict(t='can', r=(-48.7, -17.8, 20, 57, .01), h=5.2, th=1., roof='#dfe6ee', fas=WHITE, band=BLUE, step=7, inset=.9), dict(t='bld', n='counters', r=(-48.7, -23, 11, 24, .01), h=3.9, f=1, k='office', wall=CREAM, roof='#c9c6bd', roofType='flat'),
  dict(t='booth', at=(-49, -38.4, 0)), dict(t='booth', at=(-49, -7.4, 0)), face(-58.9, -17.8, pi / 2 + .01, 26, ['TERMINAL FERI KENDERAAN SERASA', 'IMIGRESEN DAN KASTAM'], 5.4, .95 + .0, bg=BLUE, fg='#fff'), face(-38.5, -17.8, -pi / 2 + .01, 26, WELCOME, 5.4, .95, bg=BLUE, fg='#fff'),
  dict(t='deck', v=dict(p=[(62, -39), (96, -39), (96, -29), (62, -29)], y=1.4)), *flags((-68, 24), (-68, 27), (-68, 30)), *lamps((-66, -10, -.0), (-30, -8, pi), (-66, -52, 0), (-20, 26, 1.5)), dict(t='tree', at=[(-74, 34), (-84, 34), (-94, 34), (-104, 34), (-74, 6), (-84, 2)])]),

 'anduki': dict(yard=[], looks=[dict(near=(-1, -1), k=4, w=WHITE, band='#c8102e', sign=[dict(t='LAPANGAN TERBANG ANDUKI', at=[14, 60], w=22, h=1.8, y=9.4, bg='#f5f4ef', fg='#1f2a44'), dict(t='KETIBAAN  PERLEPASAN  IMIGRESEN', at=[10, 58], w=20, h=1.0, y=4.3, bg='#1c4f8f', fg='#ffffff')])], items=[
  *flags((-12, 41), (-15, 42), (-18, 43)), dict(t='sock', v=[-58, -60]), dict(t='heli', v=[52, -92, -.3, '#c8102e']), dict(t='heli', v=[78, -112, -.3, '#1c4f8f']), *lamps((-30, 26, 1.3), (-60, 30, 1.3), (30, 26, 1.3)), dict(t='tree', at=[(-20, 48), (-34, 53), (-48, 58), (-62, 62), (34, 32), (24, 35)])]),

 'airport_t': dict(yard=[], looks=[dict(near=(97, 98), dome={'r': 7}), dict(near=(120, 0), k=3, w=WHITE, band='#c9a227', sign=[dict(t='BRUNEI INTERNATIONAL AIRPORT', at=[208, 20], w=46, h=3.2, y=12.5, bg='#f5f4ef', fg='#1f2a44'), dict(t='KETIBAAN / ARRIVALS   IMIGRESEN / IMMIGRATION', at=[208, 20], w=34, h=1.3, y=5.2, bg='#1c4f8f', fg='#ffffff')])], items=[*flags((186, 70), (189, 65), (192, 60))]),
}
