#!/usr/bin/env python3
"""Interactive helper for collecting AI replies (macOS clipboard; manual fallback elsewhere).

For each missing (spec, condition) pair, in an interleaved order (S01 basic, S01 checklist,
S02 checklist, S02 basic, ...), it:
  1. copies the prompt to the clipboard (pbcopy),
  2. waits while you paste it into a NEW chat and copy the AI's full reply,
  3. reads the reply from the clipboard (pbpaste) and saves it UNEDITED to
     ai_outputs/<condition>/<run>/<SpecId>.md, and appends a row to ai_outputs/run_log.csv.

Usage:  python3 harness/collect.py --run run1 --model "ChatGPT (GPT-5, free tier)"
"""
import argparse
import csv
import datetime as dt
import shutil
import subprocess

import common


def clip_copy(text):
    if shutil.which("pbcopy"):
        subprocess.run(["pbcopy"], input=text, text=True, check=True)
        return True
    return False


def clip_paste():
    if shutil.which("pbpaste"):
        return subprocess.run(["pbpaste"], capture_output=True, text=True, check=True).stdout
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="run1")
    ap.add_argument("--model", required=True, help="Exact model/tool name, e.g. 'ChatGPT GPT-5 (free)'")
    ap.add_argument("--collector", default="", help="Who collected this run (team member)")
    args = ap.parse_args()

    specs = common.load_specs()
    log_path = common.AI_OUTPUTS / "run_log.csv"
    new_log = not log_path.exists()
    jobs = []
    for i, spec in enumerate(specs):
        order = common.CONDITIONS if i % 2 == 0 else list(reversed(common.CONDITIONS))
        for cond in order:
            if common.find_ai_output(cond, args.run, spec) is None:
                jobs.append((spec, cond))
    print(f"{len(jobs)} replies still to collect for {args.run}.\n")

    with log_path.open("a", newline="") as logf:
        log = csv.writer(logf)
        if new_log:
            log.writerow(["timestamp", "run", "condition", "spec", "model", "collector", "chars"])
        for n, (spec, cond) in enumerate(jobs, 1):
            prompt = (common.PROMPTS / cond / f"{spec.id}.txt").read_text(encoding="utf-8")
            print(f"[{n}/{len(jobs)}] {spec.id} — {cond.upper()}")
            if clip_copy(prompt):
                print("  Prompt copied. Open a NEW chat, paste, send. Then copy the WHOLE reply.")
            else:
                print(f"  Copy the prompt from prompts/{cond}/{spec.id}.txt into a NEW chat.")
            cmd = input("  Press Enter when the reply is on your clipboard (s = skip, q = quit): ").strip().lower()
            if cmd == "q":
                break
            if cmd == "s":
                continue
            reply = clip_paste()
            if reply is None:
                print(f"  No clipboard tool. Save the reply manually as ai_outputs/{cond}/{args.run}/{spec.id}.md")
                continue
            if reply.strip() == prompt.strip() or len(reply.strip()) < 50:
                print("  Clipboard still holds the prompt (or is empty). Skipped — run again later.")
                continue
            out = common.AI_OUTPUTS / cond / args.run / f"{spec.id}.md"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(reply, encoding="utf-8")
            log.writerow([dt.datetime.now().isoformat(timespec="seconds"), args.run, cond, spec.id,
                          args.model, args.collector, len(reply)])
            logf.flush()
            print(f"  Saved {out.relative_to(common.ROOT)} ({len(reply)} chars)\n")


if __name__ == "__main__":
    main()
