"""Publish the next unposted image in posting_queue.json to @coldsun.lab. Needs env IG_TOKEN_COLDSUN."""
import json,os,time,urllib.request,urllib.parse,sys
Q=os.path.join(os.path.dirname(os.path.abspath(__file__)),'posting_queue.json')
q=json.load(open(Q)); e=next((x for x in q if not x['posted']),None)
if not e: print('QUEUE_EMPTY'); sys.exit(0)
tok=os.environ['IG_TOKEN_COLDSUN']; uid='17841461681982197'; H='https://graph.facebook.com/v23.0'
def call(m,url,**p):
    p['access_token']=tok; d=urllib.parse.urlencode(p).encode()
    req=urllib.request.Request(url+('' if m=='POST' else '?'+d.decode()),data=d if m=='POST' else None,method=m)
    try: return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as err: print('API_ERROR',err.read().decode()); sys.exit(1)
c=call('POST',f'{H}/{uid}/media',image_url=e['raw_url'],caption=e['caption'])
for _ in range(30):
    if call('GET',f"{H}/{c['id']}",fields='status_code')['status_code']=='FINISHED': break
    time.sleep(3)
r=call('POST',f'{H}/{uid}/media_publish',creation_id=c['id'])
m=call('GET',f"{H}/{r['id']}",fields='permalink')
e.update(posted=True,media_id=r['id'],permalink=m['permalink'])
json.dump(q,open(Q,'w'),ensure_ascii=False,indent=2)
print('POSTED',e['order'],e['file'],m['permalink'],'remaining',sum(not x['posted'] for x in q))
