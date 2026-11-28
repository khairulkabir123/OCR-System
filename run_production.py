import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from waitress import serve
from web_app import app

serve(app, host=os.getenv('HOST','127.0.0.1'), port=int(os.getenv('PORT','5050')), threads=4)
