import sys,json
from pathlib import Path
from checks import engine,check
f=Path(sys.argv[1])
with engine() as b:
    print(json.dumps(check(b,f.read_text('utf8'),f.parent,json.load(sys.stdin))))
