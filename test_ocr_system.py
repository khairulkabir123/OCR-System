from pathlib import Path
from ocr_system import to_markdown
def test_markdown_metadata():
    s=to_markdown(Path('sample.png'),'Hello\n\nWorld','test')
    assert 'source: sample.png' in s and '# OCR Transcription' in s and 'Hello' in s
