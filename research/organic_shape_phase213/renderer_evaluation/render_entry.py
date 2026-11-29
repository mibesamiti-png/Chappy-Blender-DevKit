"""Research-only renderer entry point. No uploads, no implicit fallback."""
import argparse, hashlib, json, subprocess, sys, time
from pathlib import Path

PIN="a3a126f546728aa41dd209cfbed665cc3ceeb935"
CORE_SHA="d3eb22e3464e68e60466b9d60ac66af6a0ce9bc9f5c42aa7c66465001ca0d639"
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def command(args, cwd, timeout):
    return subprocess.run([str(x) for x in args],cwd=cwd,check=True,
                          capture_output=True,text=True,timeout=timeout)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("quick","native","shape","topology"))
    p.add_argument("source",type=Path)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--cbdk",type=Path,required=True)
    p.add_argument("--blender",type=Path)
    p.add_argument("--legacy-core",type=Path)
    p.add_argument("--resolution",type=int,default=256)
    a=p.parse_args()
    src=a.source.resolve();out=a.output.resolve();root=a.cbdk.resolve()
    if not src.is_file() or src.suffix.lower()!=".glb" or not 256<=a.resolution<=768: p.error("GLB and resolution 256..768 required")
    if out.exists(): p.error("output must be a new directory")
    if command(["git","rev-parse","HEAD"],root,15).stdout.strip()!=PIN: p.error("CBDK revision mismatch")
    # Never execute a modified tracked CBDK source under the pinned identity.
    if command(["git","status","--porcelain","--untracked-files=all"],root,15).stdout.strip(): p.error("CBDK checkout has changes")
    if a.mode=="native" and (not a.blender or not a.blender.is_file()):p.error("explicit trusted Blender executable required")
    if a.mode in ("shape","topology"):
        if not a.legacy_core or not a.legacy_core.is_file() or sha(a.legacy_core)!=CORE_SHA:p.error("explicit pinned local legacy core required")
    # Never create files on rejected preflight.
    start=time.monotonic();source_hash=sha(src)
    out.mkdir(parents=True,exist_ok=False)
    try:
        command([sys.executable,"-m","cbdk","glb-inspect",src,"--output",out/"structure.json"],root,60)
        info=json.loads((out/"structure.json").read_text())
        if info.get("external_uris"):raise ValueError("external URI refused")
        if a.mode in ("quick","native"):
            args=[sys.executable,"-m","cbdk","glb-preview" if a.mode=="native" else "glb-quick-preview",src,"--output",out/"views","--resolution",a.resolution]
            if a.mode=="native":args+=["--blender",a.blender.resolve(),"--timeout",180]
            r=command(args,root,240)
            (out/"backend.log").write_text(r.stdout+r.stderr)
            expected={"front","back","right","left","top","bottom","iso"}
            if not all((out/"views"/(x+".png")).stat().st_size>0 for x in expected):raise ValueError("missing preview")
        else:
            r=command([sys.executable,Path(__file__).with_name("local_legacy.py"),src,out/"views",a.legacy_core.resolve(),a.mode,a.resolution],root,240)
            (out/"backend.log").write_text(r.stdout+r.stderr)
            if not (out/"views"/"local_metadata.json").is_file():raise ValueError("missing local output")
        if sha(src)!=source_hash:raise ValueError("input changed")
        limits={
          "quick":["approximate occlusion","raw GLB camera axes, not native named views","no source material fidelity"],
          "native":["native clay, not source material fidelity","silhouette metadata review required: issue #205"],
          "shape":["local research raster, not Blender evidence","directional lights, not PBR"],
          "topology":["X-ray triangle edges, not original quad cage","hidden-line prototype not product-qualified"]
        }
        result={"status":"pass","mode":a.mode,"evidence":"native_blender_preview" if a.mode=="native" else "approximate_research_preview",
                "cbdk_sha":PIN,"source_sha256":source_hash,"limits":limits[a.mode],"elapsed_seconds":time.monotonic()-start,
                "files":{str(f.relative_to(out)):sha(f) for f in sorted(out.rglob("*")) if f.is_file()}}
        (out/"manifest.json").write_text(json.dumps(result,indent=2)+"\n")
    except Exception as exc:
        (out/"failure.json").write_text(json.dumps({"status":"failed","mode":a.mode,"error_type":type(exc).__name__},indent=2))
        raise
if __name__=="__main__":main()
