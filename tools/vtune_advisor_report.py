#!/usr/bin/env python3
import argparse
import csv
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional

DEFAULT_THRESHOLDS = {
    "top_n": 10,
    "cpu_time_share_warn": 0.30,
    "wait_time_share_warn": 0.20,
    "vectorization_efficiency_low": 0.50,
    "memory_bound_high": 0.60,
}


def load_thresholds(path: Optional[str]) -> Dict:
    data = dict(DEFAULT_THRESHOLDS)
    if path:
        try:
            with open(path, "r", encoding="utf-8") as f:
                data.update(json.load(f))
        except Exception:
            pass
    return data


def is_number(value: str) -> bool:
    try:
        float(value)
        return True
    except Exception:
        return False


def extract_number(value: str) -> Optional[float]:
    if value is None:
        return None
    s = str(value).strip()
    if not s:
        return None
    s = s.replace(",", "")
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    if not m:
        return None
    try:
        return float(m.group(0))
    except Exception:
        return None


def is_percent_column(col: str, values: List[float]) -> bool:
    name = col.lower()
    if "%" in name or "percent" in name or "pct" in name:
        return True
    if not values:
        return False
    vmax = max(values)
    if 1.5 <= vmax <= 100.0:
        return True
    return False


def read_csv_table(path: Path) -> Tuple[List[str], List[Dict[str, str]]]:
    rows: List[List[str]] = []
    with open(path, "r", encoding="utf-8-sig", errors="ignore") as f:
        reader = csv.reader(f)
        for row in reader:
            if not row:
                continue
            if all(not c.strip() for c in row):
                continue
            first = row[0].strip().lower()
            if first.startswith("#") or first.startswith("sep="):
                continue
            rows.append([c.strip() for c in row])

    if not rows:
        return [], []

    header_idx = None
    for i, row in enumerate(rows[:50]):
        if len(row) < 2:
            continue
        alpha = sum(1 for c in row if re.search(r"[A-Za-z]", c or ""))
        numeric = sum(1 for c in row if is_number(c))
        if alpha >= 1 and alpha >= numeric:
            header_idx = i
            break

    if header_idx is None:
        return [], []

    header = rows[header_idx]
    data_rows = rows[header_idx + 1 :]
    records: List[Dict[str, str]] = []
    for row in data_rows:
        if len(row) < len(header):
            row = row + [""] * (len(header) - len(row))
        if len(row) > len(header):
            row = row[: len(header)]
        records.append({h: v for h, v in zip(header, row)})
    return header, records


def guess_label_column(header: List[str]) -> str:
    patterns = [
        r"function", r"loop", r"module", r"task", r"callstack", r"source",
        r"process", r"thread", r"kernel", r"event", r"object", r"name"
    ]
    for p in patterns:
        for col in header:
            if re.search(p, col.lower()):
                return col
    return header[0] if header else ""


def pick_column(header: List[str], patterns: List[str]) -> Optional[str]:
    for p in patterns:
        for col in header:
            if re.search(p, col.lower()):
                return col
    return None


def summarize_table(header: List[str], records: List[Dict[str, str]], thresholds: Dict) -> Dict:
    if not header or not records:
        return {"columns": header, "rows": 0}

    label_col = guess_label_column(header)
    numeric_cols = []
    col_values: Dict[str, List[float]] = {}

    for col in header:
        values = []
        for r in records:
            v = extract_number(r.get(col, ""))
            if v is not None:
                values.append(v)
        if values:
            numeric_cols.append(col)
            col_values[col] = values

    def top_by(col: str, n: int):
        values = []
        for r in records:
            val = extract_number(r.get(col, ""))
            if val is None:
                continue
            label = r.get(label_col, "")
            values.append((label, val, r))
        values.sort(key=lambda x: x[1], reverse=True)
        return values[:n]

    cpu_col = pick_column(header, [r"cpu time", r"cpu_time", r"time"])
    wait_col = pick_column(header, [r"wait", r"spin", r"lock", r"sync"])
    mem_col = pick_column(header, [r"memory bound", r"dram", r"bandwidth", r"cache", r"miss", r"latency"])
    vec_col = pick_column(header, [r"vector", r"simd"])

    top_n = int(thresholds.get("top_n", 10))
    summary = {
        "columns": header,
        "rows": len(records),
        "label_column": label_col,
        "numeric_columns": numeric_cols,
        "top": {},
        "findings": [],
    }

    if cpu_col:
        summary["top"][cpu_col] = top_by(cpu_col, top_n)
        total = sum(col_values.get(cpu_col, []))
        if total > 0 and summary["top"][cpu_col]:
            top_label, top_val, _ = summary["top"][cpu_col][0]
            share = top_val / total
            if share >= thresholds.get("cpu_time_share_warn", 0.30):
                summary["findings"].append(
                    f"CPU 时间热点集中：{top_label} 占比约 {share:.0%}"
                )

    if wait_col:
        summary["top"][wait_col] = top_by(wait_col, top_n)
        total = sum(col_values.get(wait_col, []))
        if total > 0 and summary["top"][wait_col]:
            top_label, top_val, _ = summary["top"][wait_col][0]
            share = top_val / total
            if share >= thresholds.get("wait_time_share_warn", 0.20):
                summary["findings"].append(
                    f"等待/同步开销显著：{top_label} 占比约 {share:.0%}"
                )

    if vec_col:
        values = col_values.get(vec_col, [])
        if values:
            avg = sum(values) / len(values)
            v = avg
            if is_percent_column(vec_col, values):
                v = avg / 100.0
            if v <= thresholds.get("vectorization_efficiency_low", 0.50):
                summary["findings"].append(
                    f"向量化效率偏低：{vec_col} 平均约 {avg:.2f}"
                )

    if mem_col:
        values = col_values.get(mem_col, [])
        if values:
            vmax = max(values)
            v = vmax
            if is_percent_column(mem_col, values):
                v = vmax / 100.0
            if v >= thresholds.get("memory_bound_high", 0.60):
                summary["findings"].append(
                    f"内存相关指标偏高：{mem_col} 最大值约 {vmax:.2f}"
                )

    return summary


def guess_report_type(path: Path, header: List[str]) -> str:
    name = path.name.lower()
    for key in ["hotspots", "threading", "wait-time", "memory-access", "uarch", "top-down", "summary", "survey", "tripcounts", "dependencies"]:
        if key in name:
            return key
    for col in header:
        if "hotspot" in col.lower():
            return "hotspots"
    return "unknown"


def format_table_md(col: str, items: List[Tuple[str, float, Dict[str, str]]]) -> str:
    lines = [f"### Top by {col}", "| Item | Value |", "|---|---|"]
    for label, val, _ in items:
        label = label if label else "(n/a)"
        lines.append(f"| {label} | {val:.4g} |")
    return "\n".join(lines)


def generate_report(vtune_files: List[Path], advisor_files: List[Path], thresholds: Dict):
    report = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "thresholds": thresholds,
        "vtune": [],
        "advisor": [],
        "findings": [],
    }

    md_lines = ["# CPU Profiling Report", ""]

    def process_file(path: Path, kind: str):
        header, records = read_csv_table(path)
        summary = summarize_table(header, records, thresholds)
        summary["path"] = str(path)
        summary["report_type"] = guess_report_type(path, header)
        if summary.get("findings"):
            report["findings"].extend(summary["findings"])
        return summary

    if vtune_files:
        md_lines.append("## VTune Reports")
        md_lines.append("")
        for path in vtune_files:
            info = process_file(path, "vtune")
            report["vtune"].append(info)
            md_lines.append(f"### {Path(path).name}")
            md_lines.append(f"- Report type: {info.get('report_type')}")
            md_lines.append(f"- Rows: {info.get('rows')}")
            if info.get("findings"):
                md_lines.append("- Findings:")
                for f in info["findings"]:
                    md_lines.append(f"  - {f}")
            md_lines.append("")
            for col, items in info.get("top", {}).items():
                md_lines.append(format_table_md(col, items[:thresholds.get("top_n", 10)]))
                md_lines.append("")

    if advisor_files:
        md_lines.append("## Advisor Reports")
        md_lines.append("")
        for path in advisor_files:
            info = process_file(path, "advisor")
            report["advisor"].append(info)
            md_lines.append(f"### {Path(path).name}")
            md_lines.append(f"- Report type: {info.get('report_type')}")
            md_lines.append(f"- Rows: {info.get('rows')}")
            if info.get("findings"):
                md_lines.append("- Findings:")
                for f in info["findings"]:
                    md_lines.append(f"  - {f}")
            md_lines.append("")
            for col, items in info.get("top", {}).items():
                md_lines.append(format_table_md(col, items[:thresholds.get("top_n", 10)]))
                md_lines.append("")

    if report["findings"]:
        md_lines.append("## Consolidated Findings")
        for f in report["findings"]:
            md_lines.append(f"- {f}")

    return report, "\n".join(md_lines)


def collect_inputs(input_dir: Optional[str]) -> Tuple[List[Path], List[Path]]:
    vtune_files: List[Path] = []
    advisor_files: List[Path] = []
    if not input_dir:
        return vtune_files, advisor_files
    root = Path(input_dir)
    if not root.exists():
        return vtune_files, advisor_files
    for p in root.rglob("*.csv"):
        name = p.name.lower()
        if "vtune" in str(p.parent).lower() or "vtune" in name:
            vtune_files.append(p)
        elif "advisor" in str(p.parent).lower() or "advisor" in name:
            advisor_files.append(p)
        else:
            # heuristic: put survey/tripcounts/dependencies to advisor
            if any(k in name for k in ["survey", "tripcounts", "dependencies"]):
                advisor_files.append(p)
            else:
                vtune_files.append(p)
    return vtune_files, advisor_files


def main():
    parser = argparse.ArgumentParser(description="Parse VTune/Advisor CSV and generate report")
    parser.add_argument("--vtune", nargs="*", default=[], help="VTune CSV files")
    parser.add_argument("--advisor", nargs="*", default=[], help="Advisor CSV files")
    parser.add_argument("--input-dir", help="Directory containing vtune_reports/ and advisor_reports/")
    parser.add_argument("--out-md", required=True, help="Output Markdown report path")
    parser.add_argument("--out-json", required=True, help="Output JSON report path")
    parser.add_argument("--thresholds", help="Thresholds JSON path")

    args = parser.parse_args()

    thresholds = load_thresholds(args.thresholds)

    vtune_files = [Path(p) for p in args.vtune]
    advisor_files = [Path(p) for p in args.advisor]

    if args.input_dir:
        auto_vtune, auto_advisor = collect_inputs(args.input_dir)
        vtune_files.extend([p for p in auto_vtune if p not in vtune_files])
        advisor_files.extend([p for p in auto_advisor if p not in advisor_files])

    report, md = generate_report(vtune_files, advisor_files, thresholds)

    out_md = Path(args.out_md)
    out_json = Path(args.out_json)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    out_md.write_text(md, encoding="utf-8")
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Markdown report: {out_md}")
    print(f"JSON report: {out_json}")


if __name__ == "__main__":
    main()
