"""Research-only fresh-runner rejection regression, no private assets."""
import hashlib,json,os,struct,subprocess,sys
from pathlib import Path
root,out,entry=map(Path,sys.argv[1:])
src=out/"fixture.glb"
hash0=hashlib.sha256(src.read_bytes()).hexdigest()
def call(name,mode="quick",source=src,extra=(),checkout=root,expect_failure_record=False):
    target=out/("negative-"+name)
    args=[sys.executable,str(entry),mode,str(source),"--output",str(target),"--cbdk",str(checkout),*map(str,extra)]
    r=subprocess.run(args,capture_output=True,text=True,timeout=75)
    assert r.returncode!=0,(name,r.stdout)
    assert not (target/"manifest.json").exists(),name
    assert not (target/"views").exists(),name
    if expect_failure_record:
        assert json.loads((target/"failure.json").read_text())["status"]=="failed",name
    else:assert not target.exists(),name
    return {"name":name,"refused":True,"failure_record":expect_failure_record,"returncode":r.returncode}
bad=out/"bad.glb";bad.write_bytes(b"not a glb")
# Valid GLB container, deliberately external resource; no network fetch attempted.
external=out/"external.glb"
doc=json.dumps({"asset":{"version":"2.0"},"buffers":[{"byteLength":12,"uri":"https://example.invalid/never-fetch.bin"}]}).encode()
doc+=b" "*((-len(doc))%4)
external.write_bytes(struct.pack("<4sII",b"glTF",2,20+len(doc))+struct.pack("<I4s",len(doc),b"JSON")+doc)
core=out/"wrong_core.py";core.write_text("raise RuntimeError('MUST NOT EXECUTE')\n")
results=[call("malformed",source=bad,expect_failure_record=True),
         call("external-uri",source=external,expect_failure_record=True),
         call("wrong-core",mode="shape",extra=("--legacy-core",core)),
         call("resolution",extra=("--resolution",769)),
         call("wrong-checkout",checkout=out)]
# Dirty checkout (untracked file) must fail before any output, then restore.
marker=root/"GL_RESTART_AUDIT_UNTRACKED.tmp"
assert not marker.exists();marker.write_text("synthetic test\n")
try:results.append(call("dirty-checkout"))
finally:marker.unlink()
assert subprocess.check_output(["git","status","--porcelain","--untracked-files=all"],cwd=root,text=True)==""
assert hashlib.sha256(src.read_bytes()).hexdigest()==hash0
(out/"restart-negative.json").write_text(json.dumps({"results":results,"source_unchanged":True},indent=2)+"\n")
