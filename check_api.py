import os, json
from dotenv import load_dotenv
from urllib.request import Request,urlopen
from urllib.error import HTTPError
load_dotenv('.env')
key=os.getenv('LLM_API_KEY'); url=os.getenv('LLM_BASE_URL').rstrip('/')+'/models'
req=Request(url,headers={'Authorization':'Bearer '+key,'x-api-key':key})
try:
 with urlopen(req,timeout=30) as r:
  d=json.loads(r.read()); print('API_OK',r.status,'models',len(d.get('data',[])))
except HTTPError as e: print('API_HTTP_ERROR',e.code,e.reason)
except Exception as e: print('API_ERROR',type(e).__name__,str(e))
