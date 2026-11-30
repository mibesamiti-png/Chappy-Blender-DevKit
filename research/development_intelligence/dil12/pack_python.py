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
    # Create all clean worktrees serially outside measured arms. Shared Git metadata
    # is an explicit limitation; no cross-arm source or output directory reuse.
    roots = {}
    for arm in ("serial", "parallel"):
        for v in VERSIONS:
            path = out / (arm + "-" + v)
            run_git(root, "worktree", "add", "--detach", str(path), PIN)
            require(run_git(path, "rev-parse", "HEAD") == PIN, "worktree SHA mismatch")
            require(not run_git(path, "status", "--porcelain"), "unclean worktree")
            roots[arm, v] = path

    def suite(arm, v):
        cwd = roots[arm, v]
        log = evidence / (arm + "-" + v + ".log")
        temp = out / ("tmp-" + arm + "-" + v)
        temp.mkdir()
        home = temp / "home"
        home.mkdir()
        env = dict(os.environ, TMPDIR=str(temp), TEMP=str(temp), TMP=str(temp),
                   HOME=str(home), PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1")
        env.pop("PYTHONPATH", None)
        start = time.perf_counter()
        with log.open("x", encoding="utf-8") as f:
            result = subprocess.run([str(interpreters[v]), "-m", "unittest", "discover",
                "-s", "tests", "-v"], cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT,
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
    for arm, workers in (("serial", 1), ("parallel", 3)):
        start_cpu, start = cpu(), time.perf_counter()
        with ThreadPoolExecutor(max_workers=workers) as pool:
            rows = list(pool.map(lambda v: suite(arm, v), VERSIONS))
        results[arm] = {"wall_seconds": time.perf_counter()-start,
                        "child_cpu_seconds": cpu()-start_cpu, "rows": rows}
    for left, right in zip(results["serial"]["rows"], results["parallel"]["rows"]):
        require(all(left[k] == right[k] for k in ("version", "tests", "outcome", "recognized_rows", "rows_sha256", "exit_code")),
                "suite outcome mismatch")
    result = {"arms": results, "same_version_outcomes_match": True,
              "scope": "one paired trial, no actual separate-runner counterfactual; preparation excluded"}
    (evidence / "summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("DIL12_PACK_RESULT " + json.dumps(result), flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
