from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
import json, tempfile, secrets, time
import os
from flask import Flask, request, render_template_string, send_file, session, redirect, url_for
from werkzeug.utils import secure_filename
from ocr_system import process

app=Flask(__name__)
app.secret_key=os.getenv('FLASK_SECRET_KEY') or secrets.token_hex(32)
app.config['MAX_CONTENT_LENGTH']=100*1024*1024
ALLOWED={'.png','.jpg','.jpeg','.webp','.bmp','.tif','.tiff','.pdf'}
USERNAME=os.getenv('APP_USERNAME','admin'); PASSWORD=os.getenv('APP_PASSWORD','')
ROOT=Path(__file__).parent; OUT=ROOT/'web_output'; OUT.mkdir(exist_ok=True)
HTML='''<!doctype html><html><head><meta charset="utf-8"><title>OCR → Markdown</title>'<style>:root{--ink:#172033;--muted:#6b7280;--line:#e5e7eb;--blue:#2563eb;--blue2:#1d4ed8;--bg:#f3f6fb}*{box-sizing:border-box}body{margin:0;background:linear-gradient(135deg,#eef4ff,#f8fafc);font:15px Inter,Segoe UI,Arial;color:var(--ink)}.wrap{max-width:920px;margin:48px auto;padding:0 20px}.card{background:#fff;border:1px solid #e6ebf2;border-radius:20px;box-shadow:0 18px 50px rgba(31,55,90,.12);overflow:hidden}.hero{padding:30px 34px 24px;background:linear-gradient(120deg,#173b7a,#2563eb);color:white}.hero h1{margin:0 0 8px;font-size:28px;letter-spacing:-.4px}.hero p{margin:0;color:#dbeafe}.body{padding:30px 34px}label{display:block;margin:18px 0 7px;font-weight:650;font-size:13px;color:#344054}input,select{width:100%;padding:12px 13px;border:1px solid var(--line);border-radius:10px;background:#fff;color:var(--ink);font-size:15px;outline:none}input:focus,select:focus{border-color:#7aa2f7;box-shadow:0 0 0 3px #dbeafe}input[type=file]{padding:9px;background:#f8fafc}button{margin-top:24px;width:100%;padding:13px;border:0;border-radius:10px;background:var(--blue);color:white;font-weight:700;font-size:15px;cursor:pointer}button:hover{background:var(--blue2)}.hint{font-size:12px;color:var(--muted);margin-top:7px}.result{margin-top:24px;padding:18px;border:1px solid var(--line);border-radius:12px;background:#f8fafc;white-space:pre-wrap;max-height:420px;overflow:auto;line-height:1.55}.links{display:flex;gap:12px;margin-top:16px;flex-wrap:wrap}.links a{color:var(--blue);font-weight:650;text-decoration:none;padding:9px 12px;border:1px solid #bfdbfe;border-radius:8px;background:#eff6ff}.error{margin-top:18px;padding:12px;border-radius:9px;background:#fff1f2;color:#be123c}.section-title{font-size:12px;color:#64748b;text-transform:uppercase;letter-spacing:1px;margin-top:4px}</style>'</head><body><div class="wrap"><div class="card"><div class="hero"><h1>Document OCR</h1><p>Convert printed documents into clean, searchable files.</p></div><div class="body"><h1>OCR → Markdown</h1><p class="section-title">Upload and process</p><form method="post" enctype="multipart/form-data"><label>File</label><input type="file" name="file" accept=".png,.jpg,.jpeg,.webp,.bmp,.tif,.tiff,.pdf" required><label>OCR mode</label><select name="mode"><option value="local">Pure OCR (runs locally)</option><option value="api">API OCR (vision model)</option></select><label>Document type</label><select name="doc_type"><option value="printed">Printed document</option><option value="scanned">Scanned document</option></select><label>Local engine</label><select name="local_engine"><option value="easyocr">EasyOCR — multilingual</option><option value="tesseract">Tesseract — fast printed text</option><option value="paddleocr">PaddleOCR — document layout</option></select><label>Languages (local OCR)</label><input name="lang" value="en,bn"><button type="submit">Run OCR</button></form>{% if error %}<p style="color:#b00">{{error}}</p>{% endif %}{% if result %}<hr><h2>Result</h2><div class="result">{{result}}</div><div class="links"><a href="/download/{{base}}/md">Download Markdown</a><a href="/download/{{base}}/txt">Download TXT</a><a href="/download/{{base}}/json">Download JSON</a></div>{% endif %}<script>const mode=document.querySelector("select[name=mode]");const localFields=[document.querySelector("select[name=local_engine]"),document.querySelector("input[name=lang]")];function toggle(){localFields.forEach(x=>x.style.display=mode.value==="api"?"none":"block")}mode.addEventListener("change",toggle);toggle();</script></div></div></body></html>'''

def pdf_text(path):
    import fitz
    d=fitz.open(path); return '\n\n'.join(f'## Page {i+1}\n\n{p.get_text().strip()}' for i,p in enumerate(d) if p.get_text().strip())

def pdf_pages(path, folder):
    import fitz
    folder.mkdir(parents=True, exist_ok=True)
    d=fitz.open(path); pages=[]
    for i,p in enumerate(d):
        out=folder/f'page_{i+1}.png'; p.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(out); pages.append(out)
    return pages

@app.before_request
def auth_guard():
    if PASSWORD and request.endpoint not in ('login','static') and not session.get('user'): return redirect(url_for('login'))

@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST' and request.form.get('username')==USERNAME and secrets.compare_digest(request.form.get('password',''),PASSWORD): session['user']=USERNAME; return redirect(url_for('home'))
    return '<h2>OCR Login</h2><form method=post><input name=username placeholder=Username><input name=password type=password placeholder=Password><button>Sign in</button></form>'

@app.route('/logout')
def logout(): session.clear(); return redirect(url_for('login'))

@app.route('/',methods=['GET','POST'])
def home():
    cutoff=time.time()-86400
    for old in OUT.iterdir():
        if old.is_file() and old.stat().st_mtime < cutoff:
            old.unlink(missing_ok=True)
    result=error=None; base=None
    if request.method=='POST':
        f=request.files.get('file')
        try:
            if not f or not f.filename: raise ValueError('Choose a file first.')
            safe=secure_filename(f.filename); ext=Path(safe).suffix.lower()
            if ext not in ALLOWED: raise ValueError('Unsupported file type. Use PDF, PNG, JPG, WEBP, BMP or TIFF.')
            src=OUT/safe; f.save(src); base=Path(safe).stem
            mode=request.form.get('mode','local'); local_engine=request.form.get('local_engine','easyocr'); doc_type=request.form.get('doc_type','printed')
            if src.suffix.lower()=='.pdf' and mode=='local' and pdf_text(src).strip(): text=pdf_text(src); engine='pdf-text'
            else:
                pages=pdf_pages(src, OUT/(base+'_pages')) if src.suffix.lower()=='.pdf' else [src]
                chunks=[]
                for i,page in enumerate(pages):
                    target=process(page,OUT,[x.strip() for x in request.form.get('lang','en').split(',')],mode=='api',local_engine)
                    chunks.append(f'## Page {i+1}\n\n'+target.read_text(encoding='utf-8').split('# OCR Transcription',1)[-1].strip())
                text='\n\n'.join(chunks); engine=local_engine if mode=='local' else 'vision-api'
            (OUT/(base+'.md')).write_text(f'# OCR Transcription\n\n{text}\n',encoding='utf-8'); (OUT/(base+'.txt')).write_text(text,encoding='utf-8'); (OUT/(base+'.json')).write_text(json.dumps({'source':safe,'engine':engine,'text':text},ensure_ascii=False,indent=2),encoding='utf-8'); result=text
        except Exception as e: error=str(e)
    return render_template_string(HTML,result=result,error=error,base=base)

@app.errorhandler(413)
def too_large(_): return render_template_string(HTML,error='File is too large. Maximum upload size is 100 MB.',result=None,base=None),413

@app.route('/download/<base>/<kind>')
def download(base,kind):
    ext={'md':'md','txt':'txt','json':'json'}.get(kind,'md'); return send_file(OUT/(base+'.'+ext),as_attachment=True,download_name=base+'.'+ext)

if __name__=='__main__': app.run(host='127.0.0.1',port=int(os.getenv('PORT','5050')),debug=False)








