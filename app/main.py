import hashlib,hmac,json,os,uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI,Header,HTTPException,Request
from pydantic import BaseModel,Field
from .db import connect,migrate
from .services import meter,usage
@asynccontextmanager
async def life(app):migrate();yield
app=FastAPI(title='Usage Metering Billing Engine',lifespan=life)
class Generate(BaseModel):tenant_id:str;api_calls:int=Field(1,ge=0,le=10000);input_tokens:int=Field(0,ge=0);cached_input_tokens:int=Field(0,ge=0);output_tokens:int=Field(0,ge=0);reasoning_tokens:int=Field(0,ge=0)
@app.get('/health')
def health():return {'status':'ok'}
@app.get('/usage/{tenant}')
def get_usage(tenant:str):
 r=usage(tenant)
 if not r:raise HTTPException(404,'tenant not found')
 return r
@app.post('/generate',status_code=201)
def generate(p:Generate,idempotency_key:str|None=Header(default=None)):
 if not idempotency_key:raise HTTPException(400,'Idempotency-Key is required')
 kind='ai_tokens' if (p.input_tokens+p.cached_input_tokens+p.output_tokens+p.reasoning_tokens) else 'api_call';qty=(p.input_tokens+p.cached_input_tokens+p.output_tokens+p.reasoning_tokens) if kind=='ai_tokens' else p.api_calls
 eid,created,error=meter(p.tenant_id,kind,qty,idempotency_key,{'input':p.input_tokens,'cached_input':p.cached_input_tokens,'output':p.output_tokens,'reasoning':p.reasoning_tokens})
 if error:raise HTTPException(error[0],error[1])
 return {'usage_event_id':eid,'created':created,'usage':usage(p.tenant_id)}
@app.post('/checkout/{tenant}')
def checkout(tenant:str):return {'mode':'stripe_test','checkout_url':f'https://checkout.stripe.com/test/demo?tenant={tenant}','message':'Use Stripe test mode only; complete with 4242 4242 4242 4242 when configured.'}
@app.post('/webhooks/stripe')
async def webhook(request:Request,stripe_signature:str|None=Header(default=None)):
 raw=await request.body();expected=hmac.new(os.getenv('STRIPE_WEBHOOK_SECRET','whsec_demo_secret').encode(),raw,hashlib.sha256).hexdigest()
 if not stripe_signature or not hmac.compare_digest(stripe_signature,expected):raise HTTPException(400,'invalid Stripe webhook signature')
 e=json.loads(raw);eid=e.get('id');typ=e.get('type');tenant=e.get('data',{}).get('tenant_id')
 with connect() as d:
  if d.execute('SELECT 1 FROM webhook_events WHERE id=?',(eid,)).fetchone():return {'processed':False,'reason':'duplicate event'}
  d.execute('INSERT INTO webhook_events(id) VALUES(?)',(eid,))
  if typ in ('checkout.session.completed','customer.subscription.updated'):d.execute("UPDATE tenants SET plan_id='pro',status='active' WHERE id=?",(tenant,))
  if typ=='customer.subscription.deleted':d.execute("UPDATE tenants SET status='inactive' WHERE id=?",(tenant,))
 return {'processed':True,'type':typ}
