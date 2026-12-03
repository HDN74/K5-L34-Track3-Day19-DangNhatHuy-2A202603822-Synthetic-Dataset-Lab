"""Sinh -> chấm -> lọc. Cần Ollama đang chạy và đã pull model."""
import argparse
import json
import sys
import urllib.request
from pathlib import Path

from env import reset, to_prompt
from verifier import verify

URL = "http://localhost:11434/api/generate"


def ask(model, prompt, sample_seed, temperature):
    body = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",  # ép model trả JSON; verifier vẫn kiểm lại
        "options": {"temperature": temperature, "seed": sample_seed, "num_predict": 200},
    }
    request = urllib.request.Request(
        URL, json.dumps(body).encode(), {"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=300) as response:
        return json.load(response)["response"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="qwen2.5:0.5b")
    p.add_argument("--tasks", type=int, default=10, help="số đề")
    p.add_argument("--k", type=int, default=4, help="số lượt mỗi đề")
    p.add_argument("--n-tasks", type=int, default=3, help="số công việc mỗi đề (2-8)")
    p.add_argument("--slack", type=int, default=0, help="giờ dư cuối ngày")
    p.add_argument("--deadlines", type=int, default=2, help="số hạn chót mỗi đề")
    p.add_argument("--temperature", type=float, default=0.8)
    p.add_argument("--out", default="data")
    args = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    kept = rejected = mixed = solved = 0
    with open(out / "kept.jsonl", "w", encoding="utf-8") as f_kept, \
         open(out / "rejected.jsonl", "w", encoding="utf-8") as f_rej:
        for seed in range(args.tasks):
            task = reset(seed, args.n_tasks, args.slack, args.deadlines)
            prompt = to_prompt(task)
            passes, seen = 0, set()
            for run in range(args.k):
                answer = ask(args.model, prompt, seed * 1000 + run, args.temperature)
                ok, reason = verify(task, answer)
                passes += ok
                row = {"seed": seed, "run": run, "task": task, "prompt": prompt,
                       "answer": answer, "pass": ok, "reason": reason}
                line = json.dumps(row, ensure_ascii=False) + "\n"
                if not ok:
                    rejected += 1
                    f_rej.write(line)
                    continue
                # Bỏ lời giải trùng trong cùng một đề.
                key = json.dumps(json.loads(answer.strip().strip("`").removeprefix("json")), sort_keys=True)
                if key not in seen:
                    seen.add(key)
                    kept += 1
                    f_kept.write(line)
            solved += passes > 0
            mixed += 0 < passes < args.k
            print(f"đề {seed}: {passes}/{args.k} PASS")

    total = args.tasks * args.k
    summary = dict(vars(args), runs=total, passed=total - rejected, kept=kept,
                   duplicates=total - rejected - kept, rejected=rejected,
                   tasks_with_pass=solved, tasks_mixed=mixed)
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
