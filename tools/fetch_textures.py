"""Download CC0 photo textures from Poly Haven into assets/tex for Bejaurr.

Runs on GitHub Actions (see .github/workflows/textures.yml). It picks the most
downloaded Poly Haven texture for each slot by category or tag, saves the 1k
colour, normal and roughness maps, and writes assets/tex/manifest.json.
"""
import json, os, urllib.request

UA = {"User-Agent": "bejaurr-texture-build/1.0"}
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "tex")
# Each slot takes the most downloaded texture whose own id contains one of its words.
SLOTS = {
    "road": ["asphalt"],
    "grass": ["grass"],
    "sand": ["sand"],
    "roof": ["roof"],
}
AVOID = {"road": ["snow", "wet", "track", "cracked"], "grass": ["snow", "dry", "dead", "rock", "wild", "path"], "sand": ["snow", "rock", "wet", "stone"], "roof": ["moss", "snow", "metal"]}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def pick(assets, slot):
    keys, avoid = SLOTS[slot], AVOID[slot]
    cands = []
    for aid, a in assets.items():
        toks = aid.lower().split("_")
        if any(k in toks for k in keys) and not any(v in toks for v in avoid):
            cands.append((a.get("download_count", 0), aid, a))
    cands.sort(reverse=True)
    print(slot, "candidates:", [c[1] for c in cands[:8]])
    return (cands[0][1], cands[0][2]) if cands else None


def main():
    os.makedirs(OUT, exist_ok=True)
    assets = json.loads(get("https://api.polyhaven.com/assets?t=textures"))
    man = {"credit": "Photo textures from Poly Haven (CC0): ", "slots": {}}
    names = []
    for slot in SLOTS:
        got = pick(assets, slot)
        if not got:
            print("no texture for", slot)
            continue
        aid, a = got
        files = json.loads(get(f"https://api.polyhaven.com/files/{aid}"))
        entry = {"id": aid, "name": a.get("name", aid)}
        for key, short in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")):
            try:
                url = files[key]["1k"]["jpg"]["url"]
            except KeyError:
                continue
            fn = f"{slot}_{short}.jpg"
            open(os.path.join(OUT, fn), "wb").write(get(url))
            entry[short] = fn
        if "diff" in entry:
            man["slots"][slot] = entry
            names.append(entry["name"])
            print(slot, "->", aid)
    man["credit"] += ", ".join(names) + "."
    json.dump(man, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
