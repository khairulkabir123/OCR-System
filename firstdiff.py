from pathlib import Path
import re
r=re.sub(r'^---.*?---\s*','',Path(r'C:\Users\jeem5\Downloads\arif physiology 1.md').read_text(encoding='utf-8'),flags=re.S).strip(); o=re.sub(r'^---.*?---\s*','',Path('final_markdown/arif physiology 1.md').read_text(encoding='utf-8'),flags=re.S).strip();
for i,(a,b) in enumerate(zip(r,o)):
 if a!=b: print(i,repr(r[i:i+120]),repr(o[i:i+120])); break
