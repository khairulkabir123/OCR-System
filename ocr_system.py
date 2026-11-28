"""Professional OCR pipeline: local engines first, optional vision API fallback."""
from __future__ import annotations
import argparse, base64, json, os, re, sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent/'.env')
except ImportError:
    pass

IMAGE_EXTS = {'.png','.jpg','.jpeg','.webp','.bmp','.tif','.tiff'}

def _clean(text: str) -> str:
    lines = [re.sub(r'[ \t]+', ' ', x).strip() for x in text.splitlines()]
    out=[]
    for line in lines:
        if line or (out and out[-1]): out.append(line)
    return '\n'.join(out).strip()

def local_ocr(path: Path, languages: list[str], preferred: str='auto') -> tuple[str,str]:
    """Prefer PaddleOCR for printed documents, then EasyOCR, then Tesseract."""
    if preferred in ('auto','paddleocr'):
      try:
        from paddleocr import PaddleOCR
        lang = 'en' if languages == ['en'] else ('ch' if languages == ['ch'] else 'en')
        ocr = PaddleOCR(lang=lang, use_doc_orientation_classify=False, use_doc_unwarping=False, use_textline_orientation=False)
        result = ocr.predict(str(path))
        texts=[]
        for page in result:
            data = page.json if hasattr(page, 'json') else page
            if isinstance(data, str): data=json.loads(data)
            texts += data.get('res',{}).get('rec_texts',[]) if isinstance(data,dict) else []
        if texts: return _clean('\n'.join(texts)), 'paddleocr'
      except (ImportError, Exception):
        if preferred == 'paddleocr': raise
    if preferred in ('auto','easyocr'):
      try:
        import easyocr
        model_dir=str(Path(__file__).parent/'models')
        reader = easyocr.Reader(languages, gpu=False, verbose=False, model_storage_directory=model_dir, user_network_directory=model_dir)
        rows = reader.readtext(str(path), detail=1, paragraph=False)
        rows.sort(key=lambda r: (round(float(r[0][0][1])/15), float(r[0][0][0])))
        return _clean('\n'.join(str(r[1]) for r in rows)), 'easyocr'
      except (ImportError, Exception):
        if preferred == 'easyocr': raise
    if preferred in ('auto','tesseract'):
      try:
        import pytesseract
        from PIL import Image
        lang = '+'.join(languages) if languages else 'eng'
        return _clean(pytesseract.image_to_string(Image.open(path), lang=lang)), 'tesseract'
      except ImportError as e:
        raise RuntimeError('Install easyocr or pytesseract + Pillow for local OCR') from e

def vision_api(path: Path, model: str, api_key: str, base_url: str) -> str:
    from urllib.request import Request, urlopen
    mime = {'jpg':'image/jpeg','jpeg':'image/jpeg','png':'image/png','webp':'image/webp'}.get(path.suffix[1:].lower(),'image/png')
    data = base64.b64encode(path.read_bytes()).decode()
    body={'model':model,'messages':[{'role':'user','content':[{'type':'text','text':'Transcribe all printed text exactly. Preserve paragraphs and tables in Markdown. Return only transcription.'},{'type':'image_url','image_url':{'url':f'data:{mime};base64,{data}'}}]}],'temperature':0}
    req=Request(base_url.rstrip('/')+'/chat/completions', data=json.dumps(body).encode(), headers={'Authorization':'Bearer '+api_key,'x-api-key':api_key,'Content-Type':'application/json'})
    last=None
    for attempt in range(3):
      try:
        with urlopen(req, timeout=180) as r: return _clean(json.loads(r.read())['choices'][0]['message']['content'])
      except Exception as e:
        last=e
        if attempt<2: time.sleep(2*(attempt+1))
    raise RuntimeError(f'API OCR failed after 3 attempts: {last}')

def to_markdown(source: Path, text: str, engine: str) -> str:
    stamp=datetime.now(timezone.utc).isoformat()
    return f'---\nsource: {source.name}\nengine: {engine}\nprocessed_at: {stamp}\n---\n\n# OCR Transcription\n\n{text or "_[No text detected]_"}\n'

def process(path: Path, out_dir: Path, languages: list[str], api: bool=False, engine: str='auto') -> Path:
    key=os.getenv('OCR_API_KEY') or os.getenv('OPENAI_API_KEY') or os.getenv('LLM_API_KEY')
    if api and key:
        text=vision_api(path, os.getenv('OCR_API_MODEL') or os.getenv('LLM_MODEL','gpt-4o-mini'), key, os.getenv('OCR_API_BASE_URL') or os.getenv('LLM_BASE_URL','https://api.openai.com/v1')); engine='vision-api'
    else: text,engine=local_ocr(path,languages,engine)
    out_dir.mkdir(parents=True,exist_ok=True); target=out_dir/(path.stem+'.md'); target.write_text(to_markdown(path,text,engine),encoding='utf-8'); return target

def main():
    ap=argparse.ArgumentParser(description='OCR images to Markdown')
    ap.add_argument('input', type=Path); ap.add_argument('-o','--output',type=Path,default=Path('output'))
    ap.add_argument('--lang',default='en',help='EasyOCR codes, comma separated (e.g. en,bn)')
    ap.add_argument('--api',action='store_true',help='Use configured vision API')
    a=ap.parse_args(); files=[a.input] if a.input.is_file() else sorted(p for p in a.input.rglob('*') if p.suffix.lower() in IMAGE_EXTS)
    if not files: raise SystemExit('No supported images found.')
    for f in files:
        try:
            langs=[x.strip() for x in a.lang.split(',') if x.strip()]
            print(f"[{f.name}] -> {process(f,a.output,langs,a.api)}")
        except Exception as e: print(f'ERROR {f}: {e}',file=sys.stderr)
if __name__=='__main__': main()
