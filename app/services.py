import uuid
from .db import connect
PRICES={'input':2,'cached_input':1,'output':8,'reasoning':8} # micro-cents/token, pinned
def usage(tenant):
 with connect() as d:
  t=d.execute('SELECT t.*,p.api_limit,p.tokens_limit,p.api_price_cents FROM tenants t JOIN plans p ON p.id=t.plan_id WHERE t.id=?',(tenant,)).fetchone()
  if not t:return None
  rows=d.execute('SELECT kind,COALESCE(SUM(quantity),0) n FROM usage_events WHERE tenant_id=? GROUP BY kind',(tenant,)).fetchall(); used={r['kind']:r['n'] for r in rows}
  costs=d.execute('SELECT COALESCE(SUM(input_tokens*2+cached_input_tokens*1+output_tokens*8+reasoning_tokens*8),0) FROM usage_events WHERE tenant_id=?',(tenant,)).fetchone()[0]
  return {'tenant_id':tenant,'plan':t['plan_id'],'status':t['status'],'api_calls':{'used':used.get('api_call',0),'limit':t['api_limit']},'ai_tokens':{'used':used.get('ai_tokens',0),'limit':t['tokens_limit']},'token_cost_microcents':costs,'token_cost_cents':costs/1000000}
def meter(tenant,kind,qty,key,tokens):
 with connect() as d:
  old=d.execute('SELECT id FROM usage_events WHERE tenant_id=? AND idem_key=?',(tenant,key)).fetchone()
  if old:return old['id'],False,None
  summary=usage(tenant)
  if not summary: return None,None,(404,'tenant not found')
  if summary['status']!='active':return None,None,(402,'subscription inactive: upgrade/payment required')
  bucket='api_calls' if kind=='api_call' else 'ai_tokens'
  if summary[bucket]['used']+qty>summary[bucket]['limit']:return None,None,(429,f'{kind} quota exceeded; retry next month or upgrade')
  eid=str(uuid.uuid4());d.execute('INSERT INTO usage_events(id,tenant_id,kind,quantity,idem_key,input_tokens,cached_input_tokens,output_tokens,reasoning_tokens) VALUES(?,?,?,?,?,?,?,?,?)',(eid,tenant,kind,qty,key,tokens.get('input',0),tokens.get('cached_input',0),tokens.get('output',0),tokens.get('reasoning',0)));return eid,True,None
