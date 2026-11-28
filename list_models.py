import os,json
from dotenv import load_dotenv
from urllib.request import Request,urlopen
load_dotenv('.env'); k=os.getenv('LLM_API_KEY'); u=os.getenv('LLM_BASE_URL').rstrip('/')+'/models'
r=json.loads(urlopen(Request(u,headers={'Authorization':'Bearer '+k,'x-api-key':k})).read())
for m in r.get('data',[]):
 c=m.get('capabilities',{})
 if c.get('vision'): print(m['id'],m.get('access_tier'))
