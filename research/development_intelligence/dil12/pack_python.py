"""One-runner packing experiment; independent checkouts and explicit interpreters."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import sys
import time
from native_compare import MemorySampler, resource_context, self_cpu

PIN = "95117011924588a7b57758a4d26d7564859539bd"
VERSIONS = ("3.11", "3.12", "3.13")


def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def run_git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def cpu():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def main(root, out):
    require(run_git(root, "rev-parse", "HEAD") == PIN, "source mismatch")
    out.mkdir(parents=True, exist_ok=False)
    evidence = out / "evidence"
    evidence.mkdir()
    interpreters = {}
    for version in VERSIONS:
        exe = Path(os.environ["PACK" + version.replace(".", "")]).resolve()
        require(exe.is_file(), "missing interpreter")
        actual = subprocess.check_output([str(exe), "-c",
            "import sys; print('.'.join(map(str, sys.version_info[:2])))"], text=True).strip()
        require(actual == version, "wrong interpreter version")
        interpreters[version] = exe
    require(len(set(interpreters.values())) == 3, "interpreters not distinct")
    print("DIL12_PACK_CONTEXT " + json.dumps({"head": PIN, "affinity": len(os.sched_getaffinity(0)),
          "versions": VERSIONS, "logical_cores": os.cpu_count()}), flush=True)
    print("DIL12_PACK_RESOURCES " + json.dumps(resource_context(), sort_keys=True), flush=True)
    prep_start = time.perf_counter()
    # Create all clean worktrees serially outside measured arms. Shared Git metadata
    # is an explicit limitation; no cross-arm source or output directory reuse.
    roots = {}
    for arm in ("serial", "two", "parallel"):
        for v in VERSIONS:
            path = out / (arm + "-" + v)
            run_git(root, "worktree", "add", "--detach", str(path), PIN)
            require(run_git(path, "rev-parse", "HEAD") == PIN, "worktree SHA mismatch")
            require(not run_git(path, "status", "--porcelain"), "unclean worktree")
            roots[arm, v] = path

    prep_seconds = time.perf_counter() - prep_start

    def suite(arm, v):
        cwd = roots[arm, v]
        log = evidence / (arm + "-" + v + ".stderr.log")
        stdout = evidence / (arm + "-" + v + ".stdout.log")
        temp = out / ("tmp-" + arm + "-" + v)
        temp.mkdir()
        home = temp / "home"
        home.mkdir()
        env = dict(os.environ, TMPDIR=str(temp), TEMP=str(temp), TMP=str(temp),
                   HOME=str(home), PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1")
        prefix = interpreters[v].parent.parent
        other_prefixes = [str(exe.parent.parent) for key, exe in interpreters.items() if key != v]
        for key in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX"):
            env.pop(key, None)
        for key, directory in (("PATH", interpreters[v].parent),
                               ("LD_LIBRARY_PATH", prefix / "lib"),
                               ("PKG_CONFIG_PATH", prefix / "lib/pkgconfig")):
            paths = [x for x in env.get(key, "").split(os.pathsep) if x and not any(
                x == p or x.startswith(p + "/") for p in other_prefixes)]
            env[key] = os.pathsep.join([str(directory)] + paths)
        for key in ("pythonLocation", "Python_ROOT_DIR", "Python2_ROOT_DIR", "Python3_ROOT_DIR"):
            env[key] = str(prefix)
        probe = subprocess.check_output(["python", "-c",
            "import sys; print('.'.join(map(str, sys.version_info[:2])))"],
            cwd=cwd, env=env, text=True, timeout=15).strip()
        require(probe == v, "PATH interpreter mismatch")
        start = time.perf_counter()
        with log.open("x", encoding="utf-8") as f, stdout.open("x", encoding="utf-8") as g:
            result = subprocess.run([str(interpreters[v]), "-m", "unittest", "discover",
                "-s", "tests", "-v"], cwd=cwd, env=env, stdout=g, stderr=f,
                timeout=240, check=False)
        elapsed = time.perf_counter() - start
        txt = log.read_text(encoding="utf-8", errors="replace")
        counts = re.findall(r"(?m)^Ran (\d+) tests? in [\d.]+s\s*$", txt)
        outcome = re.findall(r"(?m)^OK(?: \([^\n]*\))?\s*$", txt)
        require(result.returncode == 0 and len(counts) == 1 and len(outcome) == 1,
                f"{arm}/{v} failed; see individual log")
        rows = sorted(re.findall(r"(?m)^(test_\S+ \([^\n]+?\)) \.\.\. (ok|skipped[^\n]*|expected failure)$", txt))
        # Some verbose tests interleave stdout. Compare recognizable rows and
        # require the same overall counts/outcomes; do not claim exhaustive ID proof.
        data = {"version": v, "seconds": elapsed, "tests": int(counts[0]),
                "outcome": outcome[0].strip(), "recognized_rows": len(rows),
                "rows_sha256": hashlib.sha256(json.dumps(rows).encode()).hexdigest(),
                "exit_code": result.returncode}
        print("DIL12_PACK_CASE " + json.dumps({"arm": arm, **data}), flush=True)
        return data

    results = {}
    # Reverse order from the previous experiment; one round only.
    for arm, workers in (("parallel", 3), ("two", 2), ("serial", 1)):
        start_cpu, start_self, start = cpu(), self_cpu(), time.perf_counter()
        with MemorySampler() as sampler:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                rows = list(pool.map(lambda v: suite(arm, v), VERSIONS))
        results[arm] = {"wall_seconds": time.perf_counter()-start,
                        "child_cpu_seconds": cpu()-start_cpu,
                        "parent_cpu_seconds": self_cpu()-start_self,
                        "memory": sampler.report(), "rows": rows}
        print("DIL12_PACK_ARM " + json.dumps({"arm": arm, **results[arm]}), flush=True)
    for arm in ("two", "parallel"):
        for left, right in zip(results["serial"]["rows"], results[arm]["rows"]):
            require(all(left[k] == right[k] for k in ("version", "tests", "outcome", "recognized_rows", "rows_sha256", "exit_code")),
                    "suite outcome mismatch")
    result = {"arms": results, "same_version_outcomes_match": True,
              "worktree_prep_seconds": prep_seconds,
              "scope": "one round, same runner, no actual separate-runner counterfactual; preparation excluded"}
    (evidence / "summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("DIL12_PACK_RESULT " + json.dumps(result), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
