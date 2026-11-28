from pathlib import Path
import difflib, re
ref=Path(r'C:\Users\jeem5\Downloads\arif physiology 1.md').read_text(encoding='utf-8')
out=Path('final_markdown/arif physiology 1.md').read_text(encoding='utf-8')
def body(s):
 return re.sub(r'^---.*?---\s*','',s,flags=re.S).strip()
a,b=body(ref),body(out)
sm=difflib.SequenceMatcher(None,a,b)
print('ref_chars',len(ref),'out_chars',len(out),'body_similarity_pct',round(sm.ratio()*100,4))
print('ref_lines',len(ref.splitlines()),'out_lines',len(out.splitlines()))
print('exact_body',a==b)
print('ref_head',repr(ref[:180])); print('out_head',repr(out[:180]))
