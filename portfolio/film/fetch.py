# fetch.py hdri|model name... : public-domain assets from Poly Haven
import json,os,sys,urllib.request as u
def get(url): return u.urlopen(u.Request(url,headers={"User-Agent":"asset-fetch"}),timeout=60).read()
kind,*names=sys.argv[1:]
for n in names:
    f=json.loads(get(f"https://api.polyhaven.com/files/{n}"))
    if kind=="hdri":
        p=f"assets/hdri/{n}.hdr"
        if not os.path.exists(p): open(p,"wb").write(get(f["hdri"]["4k"]["hdr"]["url"]))
    elif kind=="tex":
        d=f"assets/tex/{n}"; os.makedirs(d,exist_ok=True)
        for m,o in (("Diffuse","col"),("Rough","rough"),("nor_gl","nor"),("Displacement","disp")):
            if m in f:
                v=f[m]["2k"].get("jpg") or f[m]["2k"].get("png"); open(f"{d}/{o}{os.path.splitext(v['url'])[1]}","wb").write(get(v["url"]))
    else:
        b=f["blend"]["2k" if "2k" in f["blend"] else "1k"]["blend"]; d=f"assets/{n}"; os.makedirs(d,exist_ok=True)
        open(f"{d}/{n}.blend","wb").write(get(b["url"]))
        for q,v in b.get("include",{}).items():
            assert ".." not in q and not q.startswith("/"); os.makedirs(os.path.dirname(f"{d}/{q}"),exist_ok=True); open(f"{d}/{q}","wb").write(get(v["url"]))
    print("ok",n)
