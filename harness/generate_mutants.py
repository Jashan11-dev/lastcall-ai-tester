#!/usr/bin/env python3
"""Experiment 2: generate a larger, systematic set of mutants with standard mutation operators.

Experiment 1 used 45 hand-seeded faults (3 per spec). Both prompt conditions detected all of
them (a ceiling effect). Experiment 2 measures test-suite strength more finely by applying
classic mutation operators (as in PIT / muJava) to every reference implementation:

  ROR   relational boundary/negation:  <  <=  >  >=  ==  !=
  AOR   arithmetic:                    + <-> -,  * <-> /,  % -> /
  LCR   logical connector:             && <-> ||
  CRP   integer constant replacement:  n -> n+1, n -> n-1  (n -> 1 when n == 0)
  BLR   boolean literal:               true <-> false
  UOI   negation removal:              !x -> x

Each mutation is a single token change. Mutants that do not compile ('stillborn') are dropped.
Strings, characters and comments are never mutated. The result is written to
benchmark/<spec>/auto_mutants.json in the same edit format as mutants.json, so the normal
harness can run it (use --mutant-set auto).

Usage:  python3 harness/generate_mutants.py
"""
import json
import re
import shutil

import common

TOKEN_RE = re.compile(r"""
    (?P<comment>//[^\n]*|/\*.*?\*/)
  | (?P<string>"(?:\\.|[^"\\])*")
  | (?P<char>'(?:\\.|[^'\\])')
  | (?P<number>\b\d[\d_]*L?\b)
  | (?P<ident>[A-Za-z_]\w*)
  | (?P<op>->|::|\+\+|--|&&|\|\||==|!=|<=|>=|<<|>>|\+=|-=|\*=|/=|%=|[-+*/%<>=!&|^~?:;,.(){}\[\]@])
  | (?P<ws>\s+)
""", re.VERBOSE | re.DOTALL)

ROR = {"<": ["<=", ">"], "<=": ["<", ">"], ">": [">=", "<"], ">=": [">", "<"],
       "==": ["!="], "!=": ["=="]}
AOR = {"+": ["-"], "-": ["+"], "*": ["/"], "/": ["*"], "%": ["/"]}
LCR = {"&&": ["||"], "||": ["&&"]}


def tokens(src):
    pos = 0
    out = []
    while pos < len(src):
        m = TOKEN_RE.match(src, pos)
        if not m:
            raise ValueError(f"tokenizer stuck at {src[pos:pos + 20]!r}")
        out.append((m.lastgroup, m.group(), m.start(), m.end()))
        pos = m.end()
    return out


def mutation_candidates(src):
    toks = tokens(src)
    sig = [t for t in toks if t[0] not in ("ws", "comment")]
    # Mutate only inside method bodies: track brace depth (class body = 1, method body >= 2)
    depth = 0
    body_ranges = []
    for kind, text, s, e in sig:
        if text == "{":
            depth += 1
            if depth == 2:
                start = e
        elif text == "}":
            if depth == 2:
                body_ranges.append((start, s))
            depth -= 1
    in_body = lambda p: any(a <= p < b for a, b in body_ranges)

    cands = []
    for i, (kind, text, s, e) in enumerate(sig):
        if not in_body(s):
            continue
        prev = sig[i - 1][1] if i > 0 else ""
        nxt = sig[i + 1][1] if i + 1 < len(sig) else ""
        line = src.count("\n", 0, s) + 1
        if kind == "op":
            if text in ROR:
                for r in ROR[text]:
                    cands.append(("ROR", s, e, text, r, line))
            elif text in AOR:
                # skip unary minus/plus (e.g. 'return -x', '(-1') -> handled by compile anyway
                if text in "+-" and prev in ("(", "=", "return", ",", "?", ":", "") :
                    continue
                for r in AOR[text]:
                    cands.append(("AOR", s, e, text, r, line))
            elif text in LCR:
                for r in LCR[text]:
                    cands.append(("LCR", s, e, text, r, line))
            elif text == "!" and nxt not in ("=",):
                cands.append(("UOI", s, e, text, "", line))
        elif kind == "number":
            raw = text.replace("_", "")
            suffix = "L" if raw.endswith("L") else ""
            n = int(raw.rstrip("L"))
            reps = [n + 1, n - 1] if n != 0 else [1]
            for r in reps:
                if r < 0:
                    continue
                cands.append(("CRP", s, e, text, f"{r}{suffix}", line))
        elif kind == "ident" and text in ("true", "false"):
            cands.append(("BLR", s, e, text, "false" if text == "true" else "true", line))
    return cands


def context_find(src, s, e, width=60):
    """Return a find string containing the token that is unique in src."""
    for w in range(8, width, 4):
        a, b = max(0, s - w), min(len(src), e + w)
        snippet = src[a:b]
        if src.count(snippet) == 1:
            return snippet, s - a
    raise ValueError("could not make unique context")


def main():
    specs = common.load_specs()
    grand = 0
    for spec in specs:
        src = spec.reference_file.read_text(encoding="utf-8")
        mutants = []
        seen = set()
        for op, s, e, old, new, line in mutation_candidates(src):
            mutated = src[:s] + new + src[e:]
            if mutated in seen:
                continue
            seen.add(mutated)
            snippet, off = context_find(src, s, e)
            replaced = snippet[:off] + new + snippet[off + (e - s):]
            mutants.append({
                "id": f"A{len(mutants) + 1:02d}", "category": op,
                "description": f"line {line}: '{old}' -> '{new or '(removed)'}'",
                "edits": [{"find": snippet, "replace": replaced}],
            })
        # drop stillborn mutants
        keep = []
        tmp = common.BUILD / "_mutgen" / spec.id
        for m in mutants:
            if tmp.exists():
                shutil.rmtree(tmp)
            (tmp / "src").mkdir(parents=True)
            f = tmp / "src" / f"{spec.impl_class}.java"
            f.write_text(common.apply_mutant(src, common.Mutant(**m)), encoding="utf-8")
            ok, _ = common.javac(spec.api_files + [f], tmp / "out")
            if ok:
                keep.append(m)
        for i, m in enumerate(keep, 1):
            m["id"] = f"A{i:02d}"
        (spec.dir / "auto_mutants.json").write_text(json.dumps(keep, indent=1), encoding="utf-8")
        grand += len(keep)
        print(f"{spec.id:28s} candidates={len(mutants):3d}  compilable={len(keep):3d}")
    print(f"\nTotal compilable auto mutants: {grand}")


if __name__ == "__main__":
    main()
