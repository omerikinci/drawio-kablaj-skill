"""draw.io (Electron) Chrome DevTools Protocol istemcisi. Bağlantı ilk çağrıda kurulur.
Port: CDP_PORT ortam değişkeni (varsayılan 19227)."""
import json, os, urllib.request

try:
    import websocket
except ModuleNotFoundError:  # pragma: no cover
    websocket = None

_ws = None
_i = 0


class HazirDegil(RuntimeError):
    """CDP portu henüz yanıt vermiyor ya da sayfa yok (yeniden denenebilir)."""


def baglan():
    global _ws
    if _ws is not None:
        return _ws
    if websocket is None:
        raise SystemExit('websocket-client gerekli: pip install websocket-client')
    port = os.environ.get('CDP_PORT', '19227')
    try:
        pages = json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json/list', timeout=3))
    except OSError as err:
        raise HazirDegil(f'draw.io CDP portu {port} yanıt vermiyor ({err}). '
                         f'draw.io --remote-debugging-port={port} ile açık mı? (ya da qa.py --baslat)')
    pages = [p for p in pages if p.get('type') == 'page' and p.get('webSocketDebuggerUrl')]
    if not pages:
        raise HazirDegil(f'CDP portu {port} açık ama draw.io sayfası yok.')
    _ws = websocket.create_connection(pages[0]['webSocketDebuggerUrl'], suppress_origin=True, timeout=10)
    return _ws


def rpc(method, **params):
    global _i
    global _ws
    ws = baglan()
    _i += 1
    try:
        ws.send(json.dumps({'id': _i, 'method': method, 'params': params}))
    except Exception:
        _ws = None
        raise
    while True:
        try:
            data = json.loads(ws.recv())
        except Exception:
            _ws = None          # bağlantı koptu: sonraki çağrı yeniden bağlanır
            raise
        if data.get('id') == _i:
            if 'error' in data:
                raise RuntimeError(data)
            return data.get('result')


def js(expression):
    response = rpc('Runtime.evaluate', expression=expression, returnByValue=True, awaitPromise=True)
    if 'exceptionDetails' in response:
        raise RuntimeError(response)
    return response['result'].get('value')
