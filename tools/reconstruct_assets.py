#!/usr/bin/env python3
"""Recreate original Blender files from exact GitHub-hosted parts; validate complete SHA-256."""
import hashlib,json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
catalogue=json.loads((root/'registry/physical-masters.json').read_text())
extra=root/'registry/supplementary-masters.json'
if extra.exists():catalogue.extend(json.loads(extra.read_text()))
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
wanted=set(sys.argv[1:])
for item in catalogue:
    if wanted and not wanted.intersection(item['asset_ids']):continue
    out=root/item['path']
    if item['storage']=='split-exact':
        if out.exists() and digest(out)==item['sha256']:print('verified existing',out.relative_to(root));continue
        tmp=out.with_suffix(out.suffix+'.temporary')
        with tmp.open('wb') as dst:
            for part in item['parts']:
                src=root/part['path']
                assert src.stat().st_size==part['size'] and digest(src)==part['sha256'],f'part integrity failed: {src}'
                with src.open('rb') as fh:
                    while b:=fh.read(1024*1024):dst.write(b)
        assert tmp.stat().st_size==item['size'] and digest(tmp)==item['sha256'],'full asset integrity failed'
        tmp.replace(out)
    assert out.stat().st_size==item['size'] and digest(out)==item['sha256'],f'asset integrity failed: {out}'
    print('verified',out.relative_to(root),item['sha256'])
