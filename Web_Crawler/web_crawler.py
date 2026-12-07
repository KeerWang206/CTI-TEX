"""Run site crawlers in sequence so they do not overwrite shared JSON files."""

import argparse
import re
import subprocess
import sys
import time
from pathlib import Path


WEBSITE_DIR = Path(__file__).resolve().parent / "Website"
COUNT_PATTERN = re.compile(r"本次爬取到的新报告个数为[:：]?\s*(\d+)")


def run_script(script: str) -> tuple[int, int | None]:
    try:
        result = subprocess.run(
            [sys.executable, script],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=WEBSITE_DIR,
            check=False,
        )
    except OSError as exc:
        print(f"脚本 {script} 无法启动: {exc}", file=sys.stderr)
        return 1, None
    match = COUNT_PATTERN.search(result.stdout)
    count = int(match.group(1)) if match else None

    if result.returncode != 0:
        print(f"脚本 {script} 失败，退出码 {result.returncode}。", file=sys.stderr)
        if result.stdout.strip():
            print(result.stdout[-2000:].strip(), file=sys.stderr)
        if result.stderr.strip():
            print(result.stderr[-4000:].strip(), file=sys.stderr)
    elif count is None:
        print(f"脚本 {script} 未输出新报告数量，请单独检查。", file=sys.stderr)

    return result.returncode, count


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="运行 CTI-TEX 网站爬虫")
    parser.add_argument("--site", action="append", help="只运行指定的 Website 脚本文件名，可重复传入")
    args = parser.parse_args(argv)

    available = {path.name for path in WEBSITE_DIR.glob("*.py")}
    scripts = args.site or sorted(available)
    invalid = [script for script in scripts if script not in available]
    if invalid:
        parser.error(f"未知脚本: {', '.join(invalid)}")

    total = 0
    failed = []
    for script in scripts:
        returncode, count = run_script(script)
        if returncode != 0:
            failed.append(script)
        else:
            total += count or 0
        suffix = "（失败，未计入总数）" if returncode != 0 else ""
        print(f"脚本 {script} 获取到的新报告数量: {count if count is not None else '未知'}{suffix}")

    print(f"\n已知新报告总数: {total}")
    print("当前时间:", time.strftime("%Y-%m-%d %H:%M:%S"))
    if failed:
        print(f"失败脚本: {', '.join(failed)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
