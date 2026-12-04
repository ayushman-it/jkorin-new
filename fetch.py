import json, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from bs4 import BeautifulSoup
paths=json.loads(Path("routes.json").read_text(encoding="utf-8-sig"))
cache=Path(".source")
cache.mkdir(exist_ok=True)
def fetch(row):
 i,path=row
 file=cache/f"{i}.html"
 if not file.exists():
  subprocess.run([shutil.which("curl.exe") or shutil.which("curl") or "curl","-fLsS","--max-time","18","--retry","1","https://www.jkorin.com/"+path,"-o",str(file)],check=False)
 if file.exists():
  soup=BeautifulSoup(file.read_bytes(),"html.parser")
  h=soup.h1
  print(i,path,[(x.name,x.get("id"),x.get("class")) for x in list(h.parents)[:5]] if h else "NO H1",flush=True)
with ThreadPoolExecutor(max_workers=12) as pool: list(pool.map(fetch,enumerate(paths)))
