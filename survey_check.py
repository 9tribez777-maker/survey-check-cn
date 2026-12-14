"""Offline Likert-scale CSV checker. Python 3.9+."""
import argparse
import csv
import sys
from pathlib import Path


def check(stream, key, items, low=1, high=5):
    """Yield (CSV record, column, issue) without exposing response values."""
    if low > high or not items or key in items or len(set(items)) != len(items):
        raise ValueError("请检查分值范围、编号列和题目列是否正确且不重复")
    rows = csv.reader(stream, strict=True)
    header = [s.strip() for s in next(rows, [])]
    if not header or "" in header or len(set(header)) != len(header):
        raise ValueError("表头缺失、空白或重复")
    columns = {name: i for i, name in enumerate(header)}
    for name in [key, *items]:
        if name not in columns:
            raise ValueError(f"找不到列 {name}")
    seen = {}
    count = 0
    for record, row in enumerate(rows, 2):
        count += 1
        if len(row) != len(header):
            yield record, "-", "列数不符，跳过该记录"
            continue
        identity = row[columns[key]].strip()
        if not identity:
            yield record, key, "缺少编号"
        elif identity in seen:
            yield record, key, f"重复编号，首次出现于记录 {seen[identity]}"
        else:
            seen[identity] = record
        for item in items:
            value = row[columns[item]].strip()
            if not value:
                yield record, item, "漏答"
            elif not value.lstrip("-").isdecimal() or value.startswith("--") or len(value) > 100:
                yield record, item, "整数格式异常"
            elif not low <= int(value) <= high:
                yield record, item, "超出范围"
    if not count:
        raise ValueError("只有表头，没有答卷")


def main():
    parser = argparse.ArgumentParser(description="检查问卷编号与整数评分，原文件只读")
    parser.add_argument("file", type=Path)
    parser.add_argument("--id", default="id", help="编号列名")
    parser.add_argument("--items", nargs="+", required=True, help="题目列名，用空格分隔")
    parser.add_argument("--min", type=int, default=1)
    parser.add_argument("--max", type=int, default=5)
    args = parser.parse_args()
    try:
        with args.file.open(encoding="utf-8-sig", newline="") as source:
            issues = list(check(source, args.id, args.items, args.min, args.max))
    except (OSError, ValueError, csv.Error) as error:
        print(f"无法检查：{error}", file=sys.stderr)
        return 2
    for record, column, reason in issues:
        print(f"记录 {record} · {column} · {reason}")
    print(f"共发现 {len(issues)} 个待核查项")
    return int(bool(issues))


if __name__ == "__main__":
    sys.exit(main())
