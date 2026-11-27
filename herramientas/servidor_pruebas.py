"""Banco local de entrada para prácticas RPA; no contiene un bot ni genera reportes."""
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
import argparse,json,html,time
ROOT=Path(__file__).resolve().parents[1]/'recursos'
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
 def send_page(self,text,status=200,location=None):
  self.send_response(status)
  if location:self.send_header('Location',location)
  self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Cache-Control','no-store');self.end_headers()
  try:self.wfile.write(text.encode())
  except (BrokenPipeError,ConnectionResetError):pass
 def do_GET(self):
  parsed=urlsplit(self.path);path=parsed.path
  if path=='/':return self.send_page('<h1>Banco local RPA</h1><p>PRUEBA CONTROLADA</p><a href="/precios/P01">Precios</a> <a href="/auditor/index.html">Auditor</a>')
  if path.startswith('/precios/'):
   file=ROOT/'01_monitor_precios/productos_locales.json'
   if not file.exists():return self.send_page('<h1>Este paquete no incluye monitor</h1>',404)
   id=path.rsplit('/',1)[-1];product=next((x for x in json.loads(file.read_text()) if x['id']==id),None)
   if product is None:return self.send_page('<h1>Producto no encontrado</h1>',404)
   p=product.copy();scenario=parse_qs(parsed.query).get('escenario',['base'])[0]
   scenarios=['base','bajada','sin_precio','sin_stock','otro_almacen','otra_parte','moneda_ambigua']
   if scenario not in scenarios:return self.send_page('<h1>Escenario desconocido</h1>',400)
   if scenario=='bajada' and id=='P01':p['precio']=144
   if scenario=='sin_stock':p['stock']=0
   if scenario=='otra_parte':p['parte']='OTRO-MODELO'
   moneda='Moneda no informada' if scenario=='moneda_ambigua' else 'MXN - pesos mexicanos'
   precio='Consultar' if scenario=='sin_precio' else f"${p['precio']:.2f}"
   almacen='B' if scenario=='otro_almacen' else 'A'
   return self.send_page(f'''<!doctype html><html lang="es"><meta charset="utf-8"><title>{html.escape(p['titulo'])} - prueba</title><style>body{{font:18px system-ui;max-width:800px;margin:40px auto}}section{{border:1px solid #aaa;padding:20px;margin:20px}}strong{{color:#075}}</style><h1>{html.escape(p['titulo'])}</h1><p>SIMULADO - PRUEBA CONTROLADA. No es una tienda ni una cotización.</p><p>Número de parte: <span data-testid="parte">{p['parte']}</span></p><p>{moneda}</p><section aria-label="Oferta almacén {almacen}"><h2>Almacén {almacen}</h2><p class="precio">{precio}</p><p>IVA incluido</p><p>Existencia: {p['stock']} piezas</p></section><section aria-label="Oferta almacén Z"><h2>Almacén Z</h2><p class="precio">$999.00</p><p>IVA incluido</p><p>Existencia: 10 piezas</p></section><p>Envío: no informado</p><footer>Escenario: {scenario}. No existen botones de compra.</footer></html>''')
  if path=='/redireccion':return self.send_page('Redirección',302,'/auditor/guia.html')
  if path=='/restringido':return self.send_page('<h1>Acceso restringido - controlado</h1>',403)
  if path=='/lento':time.sleep(4);return self.send_page('<h1>Respuesta lenta - controlada</h1>')
  if path.startswith('/auditor/'):
   # Ruta lógica del sitio hacia carpeta de recursos del equipo auditor.
   self.path='/05_auditor_web'+self.path
  super().do_GET()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8030);args=p.parse_args()
 print(f'Banco local: http://127.0.0.1:{args.port} | Ctrl+C para detener',flush=True)
 ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
