import json, os, urllib.request, websocket
PORT=os.environ.get('CDP_PORT','19227')  # her agent kendi draw.io örneği için farklı port kullanır
page=[p for p in json.load(urllib.request.urlopen(f'http://127.0.0.1:{PORT}/json/list')) if p.get('type')=='page'][0]
ws=websocket.create_connection(page['webSocketDebuggerUrl'], suppress_origin=True,timeout=10)
i=0
def rpc(method, **params):
 global i
 i+=1
 ws.send(json.dumps({'id':i,'method':method,'params':params}))
 while True:
  data=json.loads(ws.recv())
  if data.get('id')==i:
   if 'error' in data: raise RuntimeError(data)
   return data.get('result')
def js(expression):
 response=rpc('Runtime.evaluate',expression=expression,returnByValue=True,awaitPromise=True)
 if 'exceptionDetails' in response: raise RuntimeError(response)
 return response['result'].get('value')
if __name__=='__main__':
 print(js("Object.keys(window).filter(k => /^(app|editor|graph|ui)/i.test(k)).slice(-60)"))
 print(js("String(Graph.prototype.isCellConnectable).slice(0,1100)"))
 print(js("Object.keys(EditorUi.prototype).filter(k => /library/i.test(k))"))
 print(js("document.querySelector('.geDiagramContainer')?.outerHTML.slice(0,250)"))
