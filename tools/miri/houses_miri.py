"""Miri, steps 2 to 4: heights, roof colours and houses/miri.bin, with the tools of Brunei's houses (tools/houses) unchanged but for the map zone (Miri lies in zone 49) and the file name.
   python3 houses_miri.py heights|roofs|build <repo>   (in the folder where cand_miri.py ran; data/m32650.json is the 2023 list 33_EPSG_32649 of Google's open-buildings-temporal-data)"""
import sys, re, numpy as np
what, repo = sys.argv[1:3]; T = repo + '/tools/houses/'
def run(f, *subs, out=None):
    s = open(T + f).read()
    for a, b in subs:
        assert a in s, a
        s = s.replace(a, b)
    sys.argv = [f, repo]; exec(compile(s, f, 'exec'), {'__name__': '__main__'})
if what == 'heights': run('heights.py', ('from_crs(4326, 32650', 'from_crs(4326, 32649'))
if what == 'roofs':
    for sq in ('HF', 'HE'): run('roofs.py', ("((49, 'HF', lon < 114.30), (50, 'KL', lon >= 114.30))", f"((49, '{sq}', lon < 114.30),)"), ("'data/roof.npy'", f"'data/roof{sq}.npy'"))
    a, b = np.load('data/roofHF.npy'), np.load('data/roofHE.npy'); np.save('data/roof.npy', np.where(np.isfinite(a), a, b))
if what == 'build': run('build_houses.py', ("def area(x, y): return ", "def area(x, y): return 'miri' if x < -26000 else "))
