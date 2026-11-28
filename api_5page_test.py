import fitz, pathlib
import importlib.util; spec=importlib.util.spec_from_file_location('ocr_system',str(pathlib.Path(__file__).parent/'ocr_system.py')); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); process=mod.process
src=pathlib.Path('arif physiology 1.pdf'); out=pathlib.Path('api_5page_test'); out.mkdir(exist_ok=True)
d=fitz.open(src); ok=0
for i in range(min(5,len(d))):
 p=out/f'page_{i+1}.png'; d[i].get_pixmap(matrix=fitz.Matrix(1.2,1.2),alpha=False).save(p)
 try:
  target=process(p,out,['en'],True,'auto'); print('OK',i+1,target.name); ok+=1
 except Exception as e: print('FAIL',i+1,type(e).__name__,e)
print('SUMMARY',ok,'/5')

