import os,tempfile,json,hashlib,hmac
f=tempfile.NamedTemporaryFile(suffix='.db',delete=False);f.close();os.environ['DATABASE_PATH']=f.name;os.environ['STRIPE_WEBHOOK_SECRET']='whsec_demo_secret'
from fastapi.testclient import TestClient
from app.main import app
from app.seed import main as seed
def setup_module():seed()
def c():return TestClient(app)
def test_exactly_once_and_cost_math():
 p={'tenant_id':'tenant-a','input_tokens':100,'cached_input_tokens':100,'output_tokens':50,'reasoning_tokens':50};h={'Idempotency-Key':'same'}
 a=c().post('/generate',json=p,headers=h);b=c().post('/generate',json=p,headers=h);assert a.status_code==201 and b.json()['created'] is False
 assert c().get('/usage/tenant-a').json()['token_cost_microcents']==1100 # 100*2+100*1+(50+50)*8
def test_boundary_and_webhook_replay():
 with __import__('app.db',fromlist=['connect']).connect() as d:d.execute("UPDATE plans SET api_limit=1 WHERE id='free'")
 assert c().post('/generate',json={'tenant_id':'tenant-a'},headers={'Idempotency-Key':'one'}).status_code==201
 assert c().post('/generate',json={'tenant_id':'tenant-a'},headers={'Idempotency-Key':'two'}).status_code==429
 raw=json.dumps({'id':'evt_1','type':'checkout.session.completed','data':{'tenant_id':'tenant-a'}}).encode();sig=hmac.new(b'whsec_demo_secret',raw,hashlib.sha256).hexdigest()
 assert c().post('/webhooks/stripe',content=raw,headers={'Stripe-Signature':sig}).json()['processed']
 assert c().post('/webhooks/stripe',content=raw,headers={'Stripe-Signature':sig}).json()['processed'] is False
 assert c().post('/webhooks/stripe',content=raw,headers={'Stripe-Signature':'bad'}).status_code==400
