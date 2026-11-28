import fitz, pathlib, re, json
root=pathlib.Path('.'); out=root/'final_markdown'; out.mkdir(exist_ok=True)
for src in root.glob('*.pdf'):
 d=fitz.open(src); sections=[]; non=0
 for i,p in enumerate(d):
  t=re.sub(r'\n{3,}','\n\n',p.get_text().strip())
  if t:
   non+=1; sections.append(f'## Page {i+1}\n\n{t}')
 md='---\n'+f'title: "{src.stem.replace(chr(34),chr(39))}"\nsource_file: "{src.name}"\npage_count: {len(d)}\ntext_pages: {non}\nextraction: "PDF text layer (UTF-8)"\n---\n\n# {src.stem}\n\n'+'\n\n'.join(sections)+'\n'
 target=out/(src.stem+'.md'); target.write_text(md,encoding='utf-8'); print(src.name,'pages=',len(d),'text_pages=',non,'chars=',len(md),'output=',target)
