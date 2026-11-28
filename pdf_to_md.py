import fitz, pathlib, re
src=pathlib.Path('arif physiology 1.pdf'); out=pathlib.Path('output'); out.mkdir(exist_ok=True)
d=fitz.open(src); parts=[]
for i,p in enumerate(d):
 t=p.get_text().strip()
 if t: parts.append(f'## Page {i+1}\n\n{t}')
md='---\nsource: '+src.name+'\nengine: pymupdf-text\npages: '+str(len(d))+'\n---\n\n# OCR Transcription\n\n'+'\n\n'.join(parts)+'\n'
(out/'arif_physiology_1.md').write_text(md,encoding='utf-8')
print('pages',len(d),'characters',len(md),'output',out/'arif_physiology_1.md')
