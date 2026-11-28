# OCR → Markdown

Production-ready batch OCR for printed documents. It writes one clean `.md` file per image with source metadata, timestamps, and preserved line structure.

## Quick start (Windows)
```powershell
py -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python ocr_system.py .\input -o .\output --lang en,bn
```

EasyOCR is the recommended local engine for printed English/Bangla. If it is unavailable, the program automatically falls back to Tesseract. For API OCR, copy `.env.example` to `.env`, set `OCR_API_KEY`, load it in your shell, then add `--api`.

## Examples
`python ocr_system.py scan.png --lang en,bn`  
`python ocr_system.py scans/ -o markdown/ --lang en,bn`

Outputs are safe UTF‑8 Markdown. No credentials are stored in output files.

## Upload UI
```powershell
.\portable-python\python.exe -m pip install -r requirements.txt
.\portable-python\python.exe web_app.py
```
Open `http://127.0.0.1:5050`. Choose Pure OCR or API OCR, upload an image, and download Markdown, TXT, or JSON.

## Production-style local server
```powershell
.\portable-python\python.exe -m pip install -r requirements.txt
.\portable-python\python.exe run_production.py
```
Keep `.env` outside source control. Set `HOST=0.0.0.0` only when you intentionally expose the service on your network.
