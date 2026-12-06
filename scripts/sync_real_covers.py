#!/usr/bin/env python3
"""Download verified real in-game FBNeo screenshots into covers/ and tag manifest.
Sources: https://github.com/libretro-thumbnails/FBNeo_-_Arcade_Games/tree/master/Named_Snaps
Each mapping is ROM-specific (including release/revision when available).
Never substitute generic artwork, or treat BIOS as a game.
"""
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import quote
import json,struct,hashlib,time

ROOT=Path(__file__).resolve().parent.parent
MANIFEST=ROOT/"manifest.json"
DEST=ROOT/"covers"
SNAPS="https://raw.githubusercontent.com/libretro-thumbnails/FBNeo_-_Arcade_Games/master/Named_Snaps/"
MATCH={
  "outrun.zip":"Out Run (sitdown_upright, Rev B).png",
  "1943.zip":"1943_ The Battle of Midway (Euro).png",
  "gtmrb.zip":"1000 Miglia_ Great 1000 Miles Rally (94_05_26).png",
  "pacnpal.zip":"Pac _ Pal.png",
  "25pacmano.zip":"Pac-Man - 25th Anniversary Edition (Rev 2.00).png",
  "tehkanwc.zip":"Tehkan World Cup (set 1).png",
  "outrunehb.zip":"Out Run (sitdown_upright, Rev B) (Enhanced Edition v2.0.2).png",
  "f1gpstr2.zip":"F-1 Grand Prix Star II.png",
  "footchmp.zip":"Football Champ _ Euro Football Champ (World).png",
  "flipjack.zip":"Flipper Jack.png",
  "hangon.zip":"Hang-On (Rev A).png",
  "galspnbl.zip":"Gals Pinball.png",
  "sf2ce.zip":"Street Fighter II' - Champion Edition (street fighter 2' 920513 World).png",
  "term2.zip":"Terminator 2 - Judgment Day (rev LA4 08_03_92).png",
  "spbactn.zip":"Super Pinball Action (US).png",
  "swcourt.zip":"Super World Court (World).png",
  "kof2002.zip":"The King of Fighters 2002 (NGM-2650 ~ NGH-2650).png",
  "kf2k4pls.zip":"The King of Fighters Special Edition 2004 (The King of Fighters 2002 bootleg).png",
}
MAX=2_000_000
def get(url):
    err=None
    for n in range(3):
        try:
            req=Request(url,headers={"User-Agent":"MOAI-GAMER-FBNeo-Covers/1.0"})
            with urlopen(req,timeout=25) as r:
                if r.status!=200:raise ValueError("HTTP "+str(r.status))
                content=r.read(MAX+1)
                if len(content)>MAX:raise ValueError("oversized image")
                return content
        except Exception as e:
            err=e;time.sleep(n+1)
    raise RuntimeError(f"{url}: {err}")
manifest=json.loads(MANIFEST.read_text(encoding="utf-8-sig"))
games=manifest["games"]
files={game["filename"] for game in games}
assert set(MATCH).issubset(files),set(MATCH)-files
DEST.mkdir(exist_ok=True)
for g in games:
    filename=g["filename"]
    if filename not in MATCH:
        g.pop("image",None)
        continue
    name=MATCH[filename]
    url=SNAPS+quote(name,safe="")
    raw=get(url)
    if not raw.startswith(b"\x89PNG\r\n\x1a\n"):raise ValueError("not PNG "+name)
    width,height=struct.unpack(">II",raw[16:24])
    if not (100<=width<=2048 and 100<=height<=2048):raise ValueError("image dimensions "+name)
    out=DEST/(Path(filename).stem+".png")
    out.write_bytes(raw)
    g["image"]="covers/"+out.name
    g["imageSource"]=url
    print(filename,"=>",name, f"{width}x{height}",hashlib.sha256(raw).hexdigest()[:12])
MANIFEST.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("Real captures available:",len(MATCH),"of",len(games),"entries")
