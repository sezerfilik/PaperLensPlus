from pathlib import Path
import json,gzip,base64
h=Path('index.html').read_text()
for js in ['model.js','methods.js']:
    h=h.replace('<script src='+js+'></script>','<script>'+Path(js).read_text()+'</script>')
h=h.replace('MODEL_STATS',Path('summary.json').read_text())
rows=json.load(open('archive.json'))
rows.sort(key=lambda p:(-p['pubYear'],p['batch']!='Plus',-int(p['id'])))
def encode(row):
    raw=json.dumps(row,separators=(',',':'),ensure_ascii=False).encode()
    return base64.b64encode(gzip.compress(raw,compresslevel=5,mtime=0)).decode()
h=h.replace('ARCHIVE_DATA',json.dumps([encode(rows[i:i+768]) for i in range(0,len(rows),768)]))
Path('PaperLensPlus.html').write_text(h)
