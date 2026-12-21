"""Rebuild calculation and update the HTML's embedded JSON snapshot."""
import re,json
from pathlib import Path
from model import build
root=Path(__file__).parent
results=build()
p=root/'index.html'
pattern=r'(<script id="result-data" type="application/json">).*?(</script>)'
payload=json.dumps(results,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
s,n=re.subn(pattern,lambda m:m[1]+payload+m[2],p.read_text(),flags=re.S)
assert n==1
p.write_text(s)
