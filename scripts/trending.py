#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抓取 GitHub Trending（今日/本周/本月）并按 stars 周期增量降序生成中文速览。

用法：
  python3 scripts/trending.py                      # 今日榜（默认）
  python3 scripts/trending.py --since weekly       # 本周榜
  python3 scripts/trending.py --since monthly      # 本月榜
  python3 scripts/trending.py --html f.html        # 用本地已保存页面解析，不联网
只用标准库，无第三方依赖。
"""

import argparse
import datetime
import html
import pathlib
import re
import sys
import urllib.request

BASE = "https://github.com/trending?since={}"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
LABEL = {"daily": "今日", "weekly": "本周", "monthly": "本月"}
ROOT = pathlib.Path(__file__).resolve().parents[1]
DIGESTS = ROOT / "digests"
TZ_CN = datetime.timezone(datetime.timedelta(hours=8))


def fetch(since: str) -> str:
    req = urllib.request.Request(
        BASE.format(since),
        headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def pick_repo(block: str):
    """仓库名只能从 <h2> 里取，且排掉 sponsors/ 之类链接。"""
    m = re.search(r"<h2[^>]*>(.*?)</h2>", block, re.S)
    if not m:
        return None
    for cand in re.findall(r'href="/([^"?#]+)"', m.group(1)):
        if cand.count("/") == 1 and not cand.startswith(
            ("sponsors/", "login", "signup", "topics/")
        ):
            return cand
    return None


def clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def parse(page: str) -> list:
    rows = []
    for block in re.split(r'<article class="Box-row">', page)[1:]:
        repo = pick_repo(block)
        if not repo:
            continue

        lang = "—"
        m = re.search(r'itemprop="programmingLanguage"[^>]*>(.*?)<', block, re.S)
        if m:
            lang = clean(m.group(1)) or "—"

        total = None
        m = re.search(r'/stargazers".*?</svg>\s*([\d,]+)</a>', block, re.S)
        if m:
            total = int(m.group(1).replace(",", ""))

        today = None
        m = re.search(r"([\d,]+)\s+stars\s+(?:today|this\s+week|this\s+month)", block)
        if m:
            today = int(m.group(1).replace(",", ""))

        desc = ""
        m = re.search(r'<p class="col-9[^"]*"[^>]*>(.*?)</p>', block, re.S)
        if m:
            desc = clean(m.group(1))

        rows.append(
            {
                "repo": repo,
                "url": "https://github.com/" + repo,
                "lang": lang,
                "total": total,
                "today": today,
                "desc": desc or "（页面无简介）",
            }
        )

    rows.sort(key=lambda r: (r["today"] is not None, r["today"] or 0), reverse=True)
    return rows


def fmt(n) -> str:
    return "—" if n is None else "{:,}".format(n)


def slug(day: datetime.date, since: str) -> str:
    if since == "daily":
        return day.isoformat()
    if since == "weekly":
        iso = day.isocalendar()
        return "{}-W{:02d}".format(iso[0], iso[1])
    return "{}-{:02d}".format(day.year, day.month)


def render(rows, day, since) -> str:
    word = LABEL[since]
    scope = {"daily": "Today", "weekly": "This week", "monthly": "This month"}[since]
    lines = [
        "# GitHub Trending {}速览 · {}".format(word, slug(day, since)),
        "",
        "> 数据：github.com/trending（Date range = {}，Language = Any），".format(scope)
        + "按 stars {}降序；本页共 {} 条。".format(word, len(rows)),
        "",
        "## {}前三".format(word),
        "",
    ]
    for i, r in enumerate(rows[:3], 1):
        lines += [
            "**{}. [{}]({})**｜{}｜+{}｜总 star {}".format(
                i, r["repo"], r["url"], r["lang"], fmt(r["today"]), fmt(r["total"])
            ),
            "",
            r["desc"],
            "",
        ]

    lines += [
        "## 全量榜单",
        "",
        "| # | 仓库 | 语言 | {}涨星 | 总 star | 简介 |".format(word),
        "|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(rows, 1):
        lines.append(
            "| {} | [{}]({}) | {} | +{} | {} | {} |".format(
                i,
                r["repo"],
                r["url"],
                r["lang"],
                fmt(r["today"]),
                fmt(r["total"]),
                r["desc"].replace("|", "·"),
            )
        )

    lines += [
        "",
        "## 说明",
        "",
        "- 数字均取自已渲染的 trending 页面，页面没给的字段留「—」，不推算、不补齐。",
        "- 条目数会浮动（正常 25 条），少几条属源站行为，不代表这些项目没上榜。",
        "- 榜单里可能出现成人内容、渗透测试、破解类项目，本仓库一律不背书。",
        "",
    ]
    return "\n".join(lines)


def update_index():
    files = sorted(DIGESTS.glob("20*.md"), reverse=True)
    out = ["# 日报索引", "", "按日期倒序（日更 / 周更 / 月更混排）。", ""]
    for f in files:
        out.append("- [{}](./{})".format(f.stem, f.name))
    (DIGESTS / "INDEX.md").write_text("\n".join(out) + "\n", encoding="utf-8")


def update_readme_latest(rows, day):
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    block = [
        "### [{}](./digests/{}.md)".format(day.isoformat(), day.isoformat()),
        "",
        "| # | 仓库 | 语言 | 今日涨星 | 总 star |",
        "|---|---|---|---|---|",
    ]
    for i, r in enumerate(rows[:10], 1):
        block.append(
            "| {} | [{}]({}) | {} | +{} | {} |".format(
                i, r["repo"], r["url"], r["lang"], fmt(r["today"]), fmt(r["total"])
            )
        )
    new = "\n".join(block)
    text = re.sub(
        r"(<!-- LATEST:START -->\n).*?(\n<!-- LATEST:END -->)",
        lambda m: m.group(1) + new + m.group(2),
        text,
        flags=re.S,
    )
    readme.write_text(text, encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", choices=["daily", "weekly", "monthly"], default="daily")
    ap.add_argument("--html", help="用本地保存的 trending 页面解析，不联网")
    args = ap.parse_args()

    if args.html:
        page = pathlib.Path(args.html).read_text(encoding="utf-8", errors="replace")
    else:
        try:
            page = fetch(args.since)
        except Exception as e:  # noqa: BLE001
            print("抓取失败：{}".format(e), file=sys.stderr)
            return 1

    rows = parse(page)
    if not rows:
        print("解析结果为 0 条，页面结构可能变了，未写入日报。", file=sys.stderr)
        return 2

    day = datetime.datetime.now(TZ_CN).date()
    DIGESTS.mkdir(exist_ok=True)
    out = DIGESTS / (slug(day, args.since) + ".md")
    out.write_text(render(rows, day, args.since), encoding="utf-8")
    update_index()
    if args.since == "daily":
        update_readme_latest(rows, day)
    print("{}（{}）：{} 条，前三 {}".format(
        slug(day, args.since),
        LABEL[args.since],
        len(rows),
        ", ".join(r["repo"] for r in rows[:3]),
    ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
