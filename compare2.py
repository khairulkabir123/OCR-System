from pathlib import Path
import re,hashlib
r=Path(r'C:\Users\jeem5\Downloads\arif physiology 1.md').read_text(encoding='utf-8'); o=Path('final_markdown/arif physiology 1.md').read_text(encoding='utf-8')
def b(s): return re.sub(r'^---.*?---\s*','',s,flags=re.S).strip()
a,bb=b(r),b(o)
print(len(r),len(o),len(a),len(bb),a==bb,hashlib.sha256(a.encode()).hexdigest(),hashlib.sha256(bb.encode()).hexdigest())
