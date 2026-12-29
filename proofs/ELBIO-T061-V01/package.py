from pathlib import Path
import zipfile,hashlib,json
D=Path(__file__).resolve().parent
names=['README.md','VISUAL-REVIEW.md','ELBIO-T061-V01-RedFox-V2.blend','ELBIO-T061-V01-RedFox-Preview.jpg','animated-donor.glb','animated-objaverse-metadata.json','live-reference-receipts.json','usfws-standing.jpg','usfws-face.jpg','mike-prince-uk1.jpg','mike-prince-uk2.jpg','mike-prince-uk3.jpg','source-inspection.json','pose-inspection.json','bind-standing-profile.jpg','bind-standing-front.jpg','pose-328-profile.jpg','pose-369-profile.jpg','pose-369-front.jpg','pose-410-profile.jpg','inspect-fox.py','inspect-pose.py','build-fox.py','build.log','build-qa.json','groom-roots.npz','prune-groom.py','prune-initial-failure.log','prune.log','v2-build-qa.json','groom-roots-v2.npz','audit-fox.py','independent-audit-initial-failure.log','independent-audit.log','independent-audit.json','cook-optics.py','optics.json','fox-isolated-texmat.bin','fox-bank-check.cpp','bank-check.log','native-input-pins.sha256','fox-native-probe.cpp','native-repeat.log','duplicate-repeat-offload.log','native-profile/probe.log','native-3q/probe.log','native-repeat-profile/probe.log','native-repeat-3q/probe.log','native-profile/on.ppm','native-profile/off.ppm','native-3q/on.ppm','native-3q/off.ppm','native-profile-on.jpg','native-profile-off.jpg','native-3q-on.jpg','native-3q-off.jpg','export-native-smooth.py','native-smooth-export.log','native-smooth-qa.json','fox-native-smooth-probe.cpp','smooth-repeat.log','smooth-profile/probe.log','smooth-3q/probe.log','smooth-profile/repeat.log','smooth-3q/repeat.log','smooth-profile/on.ppm','smooth-profile/off.ppm','smooth-3q/on.ppm','smooth-3q/off.ppm','smooth-profile-on.jpg','smooth-profile-off.jpg','smooth-3q-on.jpg','smooth-3q-off.jpg','compare-native.py','native-visual-comparison.json','source-pixel.py','source-pixel.log','check-colour.py','color-space-proof.json','color-space-proof.log','render-fox.py','render-initial-failure.log','render.log','v2-groom-on-profile.jpg','v2-groom-off-profile.jpg','v2-groom-on-three-quarter.jpg','v2-groom-off-three-quarter.jpg','preview.py','package.py']
for n in names:assert (D/n).is_file(),n
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a={n:{'sha256':sha(D/n),'bytes':(D/n).stat().st_size}for n in names}
a['native.tri (generated, not duplicated)']={'sha256':sha(D/'native.tri'),'bytes':(D/'native.tri').stat().st_size}
a['native-smooth.tri (generated, not duplicated)']={'sha256':sha(D/'native-smooth.tri'),'bytes':(D/'native-smooth.tri').stat().st_size}
a['V1 pre-prune (historical, not duplicated)']={'sha256':sha(D/'ELBIO-T061-V01-RedFox-Source-Rig-Candidate.blend'),'bytes':(D/'ELBIO-T061-V01-RedFox-Source-Rig-Candidate.blend').stat().st_size}
(D/'MANIFEST.json').write_text(json.dumps({'slot':'ELBIO-T061-V01','physical_increment':1,'SOTA_admitted':0,'status':'HOLD quality and live integration','files':a},indent=2))
out=D/'ELBIO-T061-V01-RedFox-SourceRig-TexMat-Qualification.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
 for n in names+['MANIFEST.json']:z.write(D/n,n)
with zipfile.ZipFile(out)as z:
 assert z.testzip()is None
 for n in names:assert hashlib.sha256(z.read(n)).hexdigest()==a[n]['sha256'],n
print(out,out.stat().st_size,sha(out),len(names)+1)
