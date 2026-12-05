"""DIL-12 research-only comparison; use pinned CBDK native runner, no private input."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import statistics
import sys
import time
import threading

PIN = "95117011924588a7b57758a4d26d7564859539bd"
CASES = (
    ("same", "2048_base", "retessellated", "expanded_2048"),
    ("cut", "2048_base", "opening", "expanded_2048"),
    ("over", "2048_base", "over_limit", "expanded_2048"),
    ("old_cap", "2048_base", "2048_base", "legacy_512"),
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, report):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, sort_keys=True, allow_nan=False)


def prepare(root):
    # This trusted CBDK function already exports the exact synthetic fixtures
    # and runs every original R20 assertion, including timing and dense controls.
    import bpy
    from scripts import blender_surface_inventory_smoke as smoke
    require(Path(smoke.__file__).resolve() == root / "scripts/blender_surface_inventory_smoke.py",
            "unexpected original fixture module")
    require(bpy.app.background and bpy.app.version_string.startswith(os.environ["BLENDER_VERSION"]), "wrong Blender")
    target = root / "reports/ci/dil12-prep"
    target.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    smoke._expanded_surface_roundtrip(target)
    save(target / "prep_metadata.json", {"seconds": time.perf_counter() - start,
                                         "blender": bpy.app.version_string})
    print("DIL12_PREP_PASS", flush=True)


def cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def descendants(pid):
    # Each worker thread can launch children; /proc/PID/task/TID/children
    # must be read for every thread, not just the process leader.
    seen, pending = {pid}, [pid]
    while pending:
        current = pending.pop()
        for path in Path(f"/proc/{current}/task").glob("*/children"):
            try:
                children = [int(v) for v in path.read_text().split()]
            except (FileNotFoundError, ProcessLookupError):
                continue
            for child in children:
                if child not in seen:
                    seen.add(child)
                    pending.append(child)
    seen.remove(pid)
    return seen


def sample_memory():
    total, count = 0, 0
    for pid in descendants(os.getpid()):
        try:
            fields = Path(f"/proc/{pid}/status").read_text().splitlines()
        except (FileNotFoundError, ProcessLookupError):
            continue
        for line in fields:
            if line.startswith("VmRSS:"):
                total += int(line.split()[1])
                count += 1
                break
    available = next(int(line.split()[1]) for line in Path("/proc/meminfo").read_text().splitlines()
                     if line.startswith("MemAvailable:"))
    return total, count, available


class MemorySampler:
    def __init__(self):
        self.stop = threading.Event()
        self.rows = []
        self.error = None
        self.thread = threading.Thread(target=self.collect)

    def collect(self):
        try:
            while not self.stop.is_set():
                self.rows.append(sample_memory())
                self.stop.wait(0.05)
        except Exception as exc:
            self.error = exc

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *args):
        self.stop.set()
        self.thread.join()

    def report(self):
        require(self.error is None and self.rows and max(r[1] for r in self.rows) > 0,
                "memory sampler did not observe child processes")
        return {"sample_count": len(self.rows), "peak_descendant_rss_sum_kib": max(r[0] for r in self.rows),
                "peak_observed_descendants": max(r[1] for r in self.rows),
                "min_host_available_kib": min(r[2] for r in self.rows),
                "sample_interval_seconds": 0.05}


def resource_context():
    # Capture Linux cgroup v2 limits along the actual process's hierarchy.
    # Missing/unsupported files are unknown, not unlimited.
    line = next((v for v in Path("/proc/self/cgroup").read_text().splitlines()
                 if v.startswith("0::")), None)
    result = {"affinity": len(os.sched_getaffinity(0)), "logical_cores": os.cpu_count(),
              "cgroup_v2": []}
    if line is None:
        return result
    root = Path("/sys/fs/cgroup")
    path = root / line[3:].lstrip("/")
    if not path.is_dir():
        return result
    while True:
        row = {"depth": len(path.relative_to(root).parts)}
        for key in ("cpu.max", "memory.max", "memory.current", "memory.events"):
            try:
                row[key] = (path / key).read_text().strip()
            except OSError:
                row[key] = None
        result["cgroup_v2"].append(row)
        if path == root:
            break
        path = path.parent
    return result


def self_cpu():
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return usage.ru_utime + usage.ru_stime


def compare(root, blender, out):
    from cbdk import glb_surface_pipeline as pipeline
    require(Path(pipeline.__file__).resolve() == root / "cbdk/glb_surface_pipeline.py",
            "unexpected CBDK launcher")
    prep = root / "reports/ci/dil12-prep"
    out.mkdir(parents=True, exist_ok=False)
    inputs = {name: prep / ("r20_" + name + ".glb")
              for _, left, right, _ in CASES for name in (left, right)}
    hashes = {name: digest(path) for name, path in inputs.items()}
    # The original function checked each of these full reports with its
    # original assertions. Compare all fields exactly, no ignored fields.
    expected = {label: load(prep / ("r20_" + label + ".json"))
                for label, *_ in CASES}
    require(all(v["blender_version"].startswith(os.environ["BLENDER_VERSION"]) for v in expected.values()),
            "unexpected original report version")
    meta = {"pinned_source": PIN, "blender_executable_sha256": digest(blender),
            "prep": load(prep / "prep_metadata.json"), "inputs_sha256": hashes,
            "source_sha256": {name: digest(root / name) for name in (
                "scripts/blender_surface_inventory_smoke.py",
                "scripts/blender_glb_surface_review.py", "cbdk/glb_surface_pipeline.py")},
            "platform": platform.platform(), "python": platform.python_version(),
            "logical_cores": os.cpu_count(),
            "affinity": len(os.sched_getaffinity(0)), "memory_metric": "sampled descendant RSS sum; shared pages may be counted repeatedly"}
    meta["resources"] = resource_context()
    save(out / "metadata.json", meta)
    print("DIL12_RESOURCE_CONTEXT " + json.dumps(meta["resources"], sort_keys=True), flush=True)

    def arm(pair, workers):
        directory = out / f"pair{pair}-workers{workers}"
        directory.mkdir(exist_ok=False)
        def run_case(case):
            label, left, right, profile = case
            paths = [inputs[left], inputs[right]]
            before = [digest(path) for path in paths]
            require(before == [hashes[left], hashes[right]], "input changed before case")
            start = time.perf_counter()
            target = directory / (label + ".json")
            require(not target.exists(), "stale output")
            report = pipeline.run_glb_surface_review(blender, *paths, target, profile=profile)
            elapsed = time.perf_counter() - start
            require([digest(path) for path in paths] == before, "input changed during case")
            require(report == load(target) == expected[label], "full report mismatch: " + label)
            return {"case": label, "seconds": elapsed, "status": "matched"}
        start_cpu, start_self, start = cpu(), self_cpu(), time.perf_counter()
        with MemorySampler() as sampler:
            if workers == 1:
                rows = [run_case(case) for case in CASES]
            else:
                with ThreadPoolExecutor(max_workers=workers) as pool:
                    rows = list(pool.map(run_case, CASES))
        seconds, child_cpu = time.perf_counter() - start, cpu() - start_cpu
        parent_cpu = self_cpu() - start_self
        memory = sampler.report()
        require([row["case"] for row in rows] == [case[0] for case in CASES], "case coverage")
        require({p.name for p in directory.iterdir()} == {c[0]+".json" for c in CASES},
                "output coverage")
        require({name: digest(path) for name, path in inputs.items()} == hashes, "input drift")
        data = {"pair": pair, "workers": workers, "wall_seconds": seconds,
                "sum_case_seconds": sum(row["seconds"] for row in rows),
                "child_cpu_seconds": child_cpu, "parent_cpu_seconds": parent_cpu,
                "memory": memory, "rows": rows}
        save(out / f"pair{pair}-workers{workers}.json", data)
        print("DIL12_ARM " + json.dumps(data, sort_keys=True), flush=True)
        return data

    # Three rounds, four worker counts; order varied to reduce warm-cache bias.
    # Keep identical cases, source, fixture hashes and strict report oracle.
    arms = []
    for pair, order in enumerate(((1, 2, 3, 4), (4, 3, 2, 1), (2, 4, 1, 3)), 1):
        for workers in order:
            arms.append(arm(pair, workers))
    medians = {}
    for workers in (1, 2, 3, 4):
        selected = [a for a in arms if a["workers"] == workers]
        medians[str(workers)] = {
            "wall_seconds": statistics.median(a["wall_seconds"] for a in selected),
            "total_measured_cpu_seconds": statistics.median(
                a["child_cpu_seconds"] + a["parent_cpu_seconds"] for a in selected),
            "peak_descendant_rss_sum_kib": statistics.median(
                a["memory"]["peak_descendant_rss_sum_kib"] for a in selected),
            "peak_observed_descendants": max(a["memory"]["peak_observed_descendants"] for a in selected),
        }
    require(len(arms) == 12 and sum(len(a["rows"]) for a in arms) == 48, "arm coverage")
    base = medians["1"]
    for row in medians.values():
        row["wall_ratio_to_serial"] = row["wall_seconds"] / base["wall_seconds"]
        row["cpu_ratio_to_serial"] = row["total_measured_cpu_seconds"] / base["total_measured_cpu_seconds"]
    # Fixed advisory decision before results: smallest worker count within 5%
    # of the fastest median, subject to CPU <= 1.15x serial. No production use.
    eligible = [k for k, v in medians.items() if v["cpu_ratio_to_serial"] <= 1.15]
    fastest = min(medians[k]["wall_seconds"] for k in eligible)
    recommended = min(int(k) for k in eligible if medians[k]["wall_seconds"] <= fastest * 1.05)
    summary = {"report_matches": sum(len(a["rows"]) for a in arms), "expected_matches": 48,
               "medians": medians, "advisory_worker_count": recommended,
               "decision_rule": "smallest within 5% of fastest eligible median, CPU <= 1.15x serial",
               "scope": "four untimed R20 cases only; no general resource policy or CI adoption"}
    # Bounded failure control: corrupt synthetic input is rejected by the
    # existing strict preflight; a valid sibling must still finish correctly.
    # A failed batch is never recorded as a successful complete batch.
    fault_dir = out / "failure-control"
    fault_dir.mkdir()
    invalid = fault_dir / "invalid.glb"
    invalid.write_bytes(b"not a GLB")
    bad_output, good_output = fault_dir / "bad.json", fault_dir / "good.json"
    with ThreadPoolExecutor(max_workers=2) as pool:
        bad = pool.submit(pipeline.run_glb_surface_review, blender, invalid,
                          inputs["2048_base"], bad_output, profile="expanded_2048")
        good = pool.submit(pipeline.run_glb_surface_review, blender,
                           inputs["2048_base"], inputs["retessellated"], good_output,
                           profile="expanded_2048")
        try:
            bad.result()
        except pipeline.GLBSurfacePipelineError as exc:
            require("static preflight" in str(exc), "unexpected failure reason")
        else:
            raise RuntimeError("invalid input accepted")
        require(good.result() == load(good_output) == expected["same"], "sibling report changed")
    require(not bad_output.exists(), "failed case published report")
    require({name: digest(path) for name, path in inputs.items()} == hashes, "failure changed inputs")
    fault = {"bad_input_rejected": True, "good_sibling_matched": True,
             "bad_output_absent": True, "batch_success": False, "scope": "static preflight only"}
    save(out / "failure_control.json", fault)
    print("DIL12_FAILURE_CONTROL " + json.dumps(fault, sort_keys=True), flush=True)

    summary["failure_control"] = fault
    save(out / "summary.json", summary)
    print("DIL12_NATIVE_RESULT " + json.dumps(summary, sort_keys=True), flush=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    require(len(args) in (2, 4), "invalid arguments")
    root = Path(args[1]).resolve()
    sys.path.insert(0, str(root))
    if args[0] == "prepare" and len(args) == 2:
        prepare(root)
    elif args[0] == "compare" and len(args) == 4:
        compare(root, Path(args[2]).resolve(), Path(args[3]).resolve())
    else:
        raise RuntimeError("invalid mode")
