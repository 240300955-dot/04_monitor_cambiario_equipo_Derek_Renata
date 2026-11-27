"""Comprobación local, sin red, sin datos personales y sin instalar programas."""
import importlib.util,sys,shutil,json
mods=['playwright','pypdf','PIL','pytesseract','dotenv']
print(json.dumps({'python':sys.version.split()[0],'ejecutable':sys.executable,'modulos':{m:importlib.util.find_spec(m) is not None for m in mods},'tesseract':shutil.which('tesseract'),'nota':'No comprueba Chromium, PAD, Excel, correo ni tokens. No instala nada.'},ensure_ascii=False,indent=2))
