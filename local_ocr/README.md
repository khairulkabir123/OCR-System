# Local OCR engine

The shared `ocr_system.py` selects PaddleOCR first because it is stronger for printed document layout and detection. It then tries EasyOCR and finally Tesseract only when the preferred engines are unavailable. Install `paddleocr` and `paddlepaddle` to make the recommended engine active.
