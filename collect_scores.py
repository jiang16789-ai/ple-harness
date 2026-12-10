"""从 eval 运行目录收集每个任务的分数、token、耗时，产出 CSV 与汇总。

用途：PLE writeup 里的 score-vs-cost 图与失败分类，都从这份数据来。
"""
from __future__ import annotations

import json
import os
import sys

import pandas as pd


def collect(run_dirs: list[str]) -> pd.DataFrame:
    rows = []
    for d in run_dirs:
        f = os.path.join(d, "results.json")
        if not os.path.exists(f):
            continue
        r = json.load(open(f))
        for t in r.get("tasks", []):
            rows.append({
                "run": os.path.basename(os.path.dirname(d)) + "/" + os.path.basename(d),
                "task": t.get("id"),
                "score": t.get("score"),
                "status": t.get("status"),
                "kind": t.get("kind"),
                "seconds": t.get("seconds"),
                "in_tokens": (t.get("tokens") or {}).get("input"),
                "out_tokens": (t.get("tokens") or {}).get("output"),
                "judge": r.get("judge_model"),
            })
    return pd.DataFrame(rows)


def main() -> int:
    base = sys.argv[1] if len(sys.argv) > 1 else "."
    dirs = [os.path.join(base, d) for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))]
    df = collect(dirs)
    if df.empty:
        print("没有 results.json")
        return 1
    df = df.sort_values(["task", "run"])
    out = os.path.join(base, "scores.csv")
    df.to_csv(out, index=False)
    print(df.to_string(index=False))
    print("\nmean score", round(float(df["score"].mean()), 4), "| tasks", len(df))
    print("in tokens", int(df["in_tokens"].fillna(0).sum()), "| out", int(df["out_tokens"].fillna(0).sum()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
