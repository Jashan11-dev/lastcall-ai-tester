"""Shared helpers for the Last Call AI-tester experiment.

Python 3.9+ standard library only. Requires a JDK (javac/java 17+) on PATH.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCHMARK = ROOT / "benchmark"
PROMPTS = ROOT / "prompts"
AI_OUTPUTS = ROOT / "ai_outputs"
RESULTS = ROOT / "results"
BUILD = ROOT / "build"
LIB = ROOT / "lib"
JUNIT_JAR = LIB / "junit-platform-console-standalone.jar"
SHIM_SRC = ROOT / "devtools" / "junit-shim" / "src"

CONDITIONS = ["basic", "checklist"]
TEST_TIMEOUT_SECONDS = 60
CLASSPATH_SEP = os.pathsep


# --------------------------------------------------------------------------- specs

@dataclass
class Mutant:
    id: str
    category: str
    description: str
    edits: list


@dataclass
class Spec:
    id: str                      # e.g. S01_TabSplitter
    dir: Path
    name: str                    # e.g. TabSplitter
    impl_class: str              # e.g. TabSplitterImpl
    api_files: list = field(default_factory=list)
    reference_file: Path = None
    mutants: list = field(default_factory=list)
    oracle_file: Path = None
    mutant_set: str = "seeded"

    @property
    def test_class(self) -> str:
        return f"{self.name}Test"

    @property
    def api_type_names(self) -> list:
        return [p.stem for p in self.api_files]

    def spec_text(self) -> str:
        return (self.dir / "spec.md").read_text(encoding="utf-8")


def load_specs(only=None, mutant_set="seeded") -> list:
    """mutant_set: 'seeded' (mutants.json, Experiment 1) or 'auto' (auto_mutants.json, Experiment 2)."""
    specs = []
    for d in sorted(BENCHMARK.iterdir()):
        if not d.is_dir() or not re.match(r"S\d\d_", d.name):
            continue
        if only and d.name not in only and d.name.split("_")[0] not in only:
            continue
        name = d.name.split("_", 1)[1]
        ref = d / "reference" / f"{name}Impl.java"
        mfile = d / ("mutants.json" if mutant_set == "seeded" else "auto_mutants.json")
        mutants = [Mutant(**m) for m in json.loads(mfile.read_text(encoding="utf-8"))] if mfile.exists() else []
        oracle = next((d / "oracle").glob("*.java"), None)
        specs.append(Spec(
            id=d.name, dir=d, name=name, impl_class=f"{name}Impl",
            api_files=sorted((d / "api").glob("*.java")),
            reference_file=ref, mutants=mutants, oracle_file=oracle, mutant_set=mutant_set,
        ))
    return specs


def apply_mutant(source: str, mutant: Mutant) -> str:
    """Apply a mutant's edits in order. Each 'find' must occur exactly once."""
    out = source
    for edit in mutant.edits:
        count = out.count(edit["find"])
        if count != 1:
            raise ValueError(f"mutant {mutant.id}: find string occurs {count} times: {edit['find']!r}")
        out = out.replace(edit["find"], edit["replace"])
    if out == source:
        raise ValueError(f"mutant {mutant.id} made no change")
    return out


# --------------------------------------------------------------------------- java tooling

def _java_env():
    env = dict(os.environ)
    return env


def javac(sources, out_dir: Path, classpath=None):
    """Compile sources. Returns (ok, compiler_output)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = ["javac", "-nowarn", "-encoding", "UTF-8", "-d", str(out_dir)]
    if classpath:
        cmd += ["-cp", CLASSPATH_SEP.join(str(c) for c in classpath)]
    cmd += [str(s) for s in sources]
    proc = subprocess.run(cmd, capture_output=True, text=True, env=_java_env())
    output = "\n".join(
        line for line in (proc.stdout + proc.stderr).splitlines()
        if not line.startswith("Picked up ")
    )
    return proc.returncode == 0, output


_shim_classes = None


def shim_classes() -> Path:
    """Compile the dev-only JUnit shim once per process."""
    global _shim_classes
    if _shim_classes is None:
        out = BUILD / "_shim"
        if out.exists():
            shutil.rmtree(out)
        ok, msg = javac(sorted(SHIM_SRC.rglob("*.java")), out)
        if not ok:
            raise RuntimeError("shim failed to compile:\n" + msg)
        _shim_classes = out
    return _shim_classes


def test_compile_classpath(backend: str) -> list:
    if backend == "junit":
        if not JUNIT_JAR.exists():
            raise SystemExit(f"JUnit jar not found at {JUNIT_JAR}. Run ./setup.sh first.")
        return [JUNIT_JAR]
    return [shim_classes()]


def run_tests(classpath, test_class: str, reports_dir: Path, backend: str):
    """Run one test class. Returns (status, {test_id: outcome}).

    status: 'ok' | 'timeout' | 'crash'
    outcome per test: 'passed' | 'failed' | 'error' | 'skipped'
    """
    if reports_dir.exists():
        shutil.rmtree(reports_dir)
    reports_dir.mkdir(parents=True)
    cp = CLASSPATH_SEP.join(str(c) for c in classpath)
    if backend == "junit":
        cmd = ["java", "-jar", str(JUNIT_JAR), "execute",
               "--class-path", cp, "--select-class", test_class,
               "--reports-dir", str(reports_dir), "--disable-banner", "--details=none"]
    else:
        cmd = ["java", "-cp", CLASSPATH_SEP.join([str(shim_classes()), cp]),
               "ShimRunner", str(reports_dir), test_class]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=TEST_TIMEOUT_SECONDS, env=_java_env())
    except subprocess.TimeoutExpired:
        return "timeout", {}
    report = reports_dir / "TEST-junit-jupiter.xml"
    if not report.exists():
        return "crash", {"_output": (proc.stdout + proc.stderr)[-2000:]}
    return "ok", parse_junit_xml(report)


def parse_junit_xml(path: Path) -> dict:
    outcomes = {}
    root = ET.parse(path).getroot()
    for case in root.iter("testcase"):
        test_id = f"{case.get('classname')}#{case.get('name')}"
        if case.find("failure") is not None:
            outcome = "failed"
        elif case.find("error") is not None:
            outcome = "error"
        elif case.find("skipped") is not None:
            outcome = "skipped"
        else:
            outcome = "passed"
        outcomes[test_id] = outcome
    return outcomes


# --------------------------------------------------------------------------- variants (CUT builds)

def build_variants(spec: Spec, rebuild=False) -> dict:
    """Compile api + reference, and api + each mutant. Returns {variant_id: classes_dir}."""
    base = BUILD / "_cut" / spec.mutant_set / spec.id
    variants = {}
    ref_src = spec.reference_file.read_text(encoding="utf-8")
    sources = {"reference": ref_src}
    for m in spec.mutants:
        sources[m.id] = apply_mutant(ref_src, m)
    for vid, src in sources.items():
        out = base / vid
        marker = out / ".ok"
        if marker.exists() and not rebuild:
            variants[vid] = out
            continue
        if out.exists():
            shutil.rmtree(out)
        src_dir = base / f"{vid}_src"
        if src_dir.exists():
            shutil.rmtree(src_dir)
        src_dir.mkdir(parents=True)
        impl_path = src_dir / f"{spec.impl_class}.java"
        impl_path.write_text(src, encoding="utf-8")
        ok, msg = javac(spec.api_files + [impl_path], out)
        if not ok:
            raise RuntimeError(f"{spec.id}/{vid} failed to compile:\n{msg}")
        marker.write_text("ok")
        variants[vid] = out
    return variants


# --------------------------------------------------------------------------- AI output extraction

FENCE_RE = re.compile(r"```[ \t]*([A-Za-z0-9_+-]*)[ \t]*\n(.*?)```", re.DOTALL)
TYPE_DECL_RE = re.compile(r"^\s*(?:public\s+|final\s+|abstract\s+)*(class|interface|enum|record)\s+(\w+)", re.MULTILINE)


def find_ai_output(condition: str, run: str, spec: Spec):
    folder = AI_OUTPUTS / condition / run
    for ext in (".md", ".txt", ".java"):
        p = folder / f"{spec.id}{ext}"
        if p.exists():
            return p
    return None


def extract_java(text: str, expected_class: str):
    """Return (java_code, class_name, notes) from a raw AI reply, or (None, None, notes)."""
    notes = []
    blocks = [(lang.lower(), body) for lang, body in FENCE_RE.findall(text)]
    candidates = [b for lang, b in blocks if "class " in b and lang in ("java", "")]
    if not candidates:
        candidates = [b for _, b in blocks if "class " in b]
    if candidates:
        named = [b for b in candidates if re.search(rf"\bclass\s+{re.escape(expected_class)}\b", b)]
        code = max(named or candidates, key=len)
        if len(candidates) > 1:
            notes.append(f"{len(candidates)} code blocks; used {'named' if named else 'longest'}")
    elif "class " in text:
        code = text
        notes.append("no code fence; used whole reply")
    else:
        return None, None, ["no Java class found"]
    code = re.sub(r"^\s*package\s+[\w.]+\s*;\s*$", "", code, flags=re.MULTILINE)
    decls = TYPE_DECL_RE.findall(code)
    public = re.search(r"^\s*public\s+(?:final\s+|abstract\s+)*class\s+(\w+)", code, re.MULTILINE)
    class_name = public.group(1) if public else (decls[0][1] if decls else None)
    if class_name != expected_class:
        notes.append(f"class named {class_name}, expected {expected_class}")
    return code, class_name, notes


def declared_type_names(code: str) -> list:
    return [name for _, name in TYPE_DECL_RE.findall(code)]


# --------------------------------------------------------------------------- evaluating one suite

def evaluate_suite(spec: Spec, code: str, class_name: str, work_dir: Path, backend: str, variants: dict):
    """Compile a test suite and run it against reference + all mutants.

    Returns a dict with suite-level info and per-variant outcomes.
    """
    result = {"suite_status": None, "compile_output": "", "variants": {}}
    forbidden = set(spec.api_type_names) | {spec.impl_class}
    redefined = sorted(forbidden & set(declared_type_names(code)))
    if redefined:
        result["suite_status"] = "redefines_cut"
        result["compile_output"] = "Suite declares its own " + ", ".join(redefined)
        return result

    if work_dir.exists():
        shutil.rmtree(work_dir)
    src_dir = work_dir / "src"
    src_dir.mkdir(parents=True)
    test_file = src_dir / f"{class_name}.java"
    test_file.write_text(code, encoding="utf-8")
    test_classes = work_dir / "test-classes"
    ok, msg = javac([test_file], test_classes,
                    classpath=test_compile_classpath(backend) + [variants["reference"]])
    result["compile_output"] = msg
    if not ok:
        result["suite_status"] = "compile_error"
        return result
    result["suite_status"] = "compiled"

    for vid, cut_dir in variants.items():
        status, outcomes = run_tests([cut_dir, test_classes], class_name, work_dir / "reports" / vid, backend)
        result["variants"][vid] = {"status": status, "outcomes": outcomes}
    return result


def score_suite(spec: Spec, result: dict) -> dict:
    """Derive metrics from evaluate_suite output.

    False alarm test: a test that does not pass on the (correct) reference implementation.
    Mutant killed (raw):   any test fails/errors on the mutant, or the run times out.
    Mutant killed (clean): a test that PASSED on the reference fails/errors on the mutant
                           (so wrong assertions cannot 'detect' faults by accident).
    """
    out = {"compiled": result["suite_status"] == "compiled", "n_tests": 0,
           "false_alarm_tests": 0, "reference_status": None, "mutants": {}}
    if not out["compiled"]:
        for m in spec.mutants:
            out["mutants"][m.id] = {"killed_raw": False, "killed_clean": False, "status": "not_run"}
        return out
    ref = result["variants"]["reference"]
    out["reference_status"] = ref["status"]
    ref_outcomes = {k: v for k, v in ref["outcomes"].items() if not k.startswith("_")}
    out["n_tests"] = len(ref_outcomes)
    out["false_alarm_tests"] = sum(1 for v in ref_outcomes.values() if v in ("failed", "error"))
    good_tests = {k for k, v in ref_outcomes.items() if v == "passed"}
    for m in spec.mutants:
        mv = result["variants"][m.id]
        if ref["status"] != "ok":
            out["mutants"][m.id] = {"killed_raw": False, "killed_clean": False, "status": "reference_" + ref["status"]}
            continue
        if mv["status"] == "timeout":
            out["mutants"][m.id] = {"killed_raw": True, "killed_clean": bool(good_tests), "status": "timeout"}
            continue
        if mv["status"] != "ok":
            out["mutants"][m.id] = {"killed_raw": True, "killed_clean": bool(good_tests), "status": mv["status"]}
            continue
        failing = {k for k, v in mv["outcomes"].items() if v in ("failed", "error")}
        # a test missing from the mutant report (e.g. lifecycle crash) counts as failing
        failing |= {k for k in ref_outcomes if k not in mv["outcomes"]}
        out["mutants"][m.id] = {
            "killed_raw": bool(failing),
            "killed_clean": bool(failing & good_tests),
            "killing_tests": sorted(failing & good_tests),
            "status": "ok",
        }
    return out
