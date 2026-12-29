import json,hashlib,subprocess,os
from urllib.parse import quote
from pathlib import Path
from PIL import Image
items=[('nettle-female','Urtica dioica female.jpg','Jerome Prohaska','CC BY 2.5','female hanging flower structures and opposite serrated leaves'),('nettle-clump','Urtica dioica fresh.jpg','Solipsist','CC BY-SA; exact Wikimedia page','fresh dense clump habit'),('nettle-leaf','Stinging Nettle Leaf Detail.jpg','Flappy Pigeon','CC BY-SA; exact Wikimedia page','leaf serration and venation, Cornwall UK'),('reed-panicle','Phragmites australis (inflorescences).jpg','Le.Loup.Gris','CC BY-SA 3.0','late-summer flower panicle silhouette), not UK occurrence'),('reed-stand','Phragmites australis - geograph.org.uk - 967009.jpg','Jonathan Wilkins','CC BY-SA 2.0','British autumn fresh purple flower heads, reed leaf bend')]
receipt=[];sheet=Image.new('RGB',(1500,1000),'white')
for i,(key,name,author,license,obs) in enumerate(items):
 n=name.replace(' ','_');h=hashlib.md5(n.encode()).hexdigest();url='https://upload.wikimedia.org/wikipedia/commons/'+h[0]+'/'+h[:2]+'/'+quote(n);p=Path(key+'.jpg');r=subprocess.run(['curl','-fLsS','--max-time','25','-w','%{http_code} %{size_download}',url,'-o',str(p)],capture_output=True,text=True);print(key,r.stdout,flush=True)
 q={'key':key,'source': 'https://commons.wikimedia.org/wiki/File:'+quote(n),'url':url,'author':author,'license':license,'observation':obs,'retrieval':r.stdout,'source_pixels_excluded':True,'visually_inspected':False}
 if r.returncode==0:
  im=Image.open(p);q.update(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),pixels=im.size);im.thumbnail((500,500));sheet.paste(im,((i%3)*500,(i//3)*500))
 receipt.append(q)
Path('references.json').write_text(json.dumps(receipt,indent=2));sheet.save('reference-sheet.jpg')
