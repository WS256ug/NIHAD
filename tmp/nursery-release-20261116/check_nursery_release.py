"""Read-only check; run before copying application files."""
import hashlib, json, sys
from pathlib import Path
package=Path(__file__).resolve().parent
target=Path(sys.argv[1]).resolve() if len(sys.argv)==2 else None
if target is None or not (target/'manage.py').is_file():
    raise SystemExit('Usage: python check_nursery_release.py /path/to/application')
def digest(p):
    if not p.is_file(): return None
    data=p.read_bytes()
    if p.suffix != '.png': data=data.replace(b'\r\n',b'\n')
    return hashlib.sha256(data).hexdigest()
manifest=json.loads((package/'NURSERY_RELEASE_MANIFEST.json').read_text())
errors=[]
for name, hashes in manifest['files'].items():
    if digest(package/name)!=hashes['after']: errors.append(name+': package integrity mismatch')
    if digest(target/name) not in (hashes['before'],hashes['after']): errors.append(name+': incompatible hosted file')
for name, expected in manifest['prerequisites'].items():
    if digest(target/name)!=expected: errors.append(name+': DOS baseline prerequisite mismatch')
if errors:
    print('CHECK FAILED. No files changed. Do not copy the update.'); print('\n'.join(errors)); sys.exit(1)
print('CHECK PASSED. No files changed.')
