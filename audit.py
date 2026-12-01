"""Create an HTML summary of Git activity for the current repository."""

from __future__ import annotations

import argparse
import html
import subprocess
from collections import Counter
from datetime import date, timedelta
from pathlib import Path


def git(*args: str, cwd: Path) -> str:
    return subprocess.check_output(["git", *args], cwd=cwd, text=True, encoding="utf-8").strip()


def collect_stats(root: Path, ref: str) -> dict:
    rows = git("log", ref, "--format=%H%x09%cs", cwd=root).splitlines()
    commits = [(sha, date.fromisoformat(day)) for sha, day in (row.split("\t", 1) for row in rows)]
    if not commits:
        raise SystemExit(f"No commits found for ref: {ref}")

    daily = Counter(day for _, day in commits)
    first, last = min(daily), max(daily)
    dates = [first + timedelta(days=offset) for offset in range((last - first).days + 1)]
    try:
        branch = git("branch", "--show-current", cwd=root) or ref
    except subprocess.CalledProcessError:
        branch = ref
    return {
        "branch": branch,
        "ref": ref,
        "head": commits[0][0][:7],
        "first": first,
        "last": last,
        "period_days": len(dates),
        "active_days": sum(1 for value in daily.values() if value),
        "commit_total": len(commits),
        "daily": [(day, daily[day]) for day in dates],
    }


def chart_svg(daily: list[tuple[date, int]]) -> str:
    width, height = 1120, 360
    left, right, top, bottom = 66, 20, 18, 52
    plot_w, plot_h = width - left - right, height - top - bottom
    max_value = max((count for _, count in daily), default=1)
    step = 10 ** max(0, len(str(max_value)) - 1)
    ceiling = ((max_value + step - 1) // step) * step
    ceiling = max(ceiling, step)
    slot = plot_w / max(len(daily), 1)
    bar_w = max(3.0, slot * 0.56)
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="일별 커밋 막대 그래프">']
    for tick in range(0, ceiling + 1, max(1, ceiling // 4)):
        y = top + plot_h * (1 - tick / ceiling)
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width-right}" y2="{y:.1f}" stroke="#dbe3ef"/>')
        parts.append(f'<text x="{left-12}" y="{y+5:.1f}" text-anchor="end" class="axis">{tick}</text>')
    for index, (day, count) in enumerate(daily):
        x = left + (index + 0.5) * slot
        bar_h = plot_h * count / ceiling
        y = top + plot_h - bar_h
        if count:
            parts.append(f'<rect x="{x-bar_w/2:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="3" fill="#3478d4"><title>{day.isoformat()}: {count}회</title></rect>')
            parts.append(f'<text x="{x:.1f}" y="{y-7:.1f}" text-anchor="middle" class="value">{count}</text>')
        if index % max(1, len(daily) // 6) == 0 or index == len(daily) - 1:
            parts.append(f'<text x="{x:.1f}" y="{height-17}" text-anchor="middle" class="axis">{day.strftime("%m/%d")}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def render_html(stats: dict) -> str:
    first = stats["first"].isoformat()
    last = stats["last"].isoformat()
    daily_rows = "\n".join(
        f"<tr><td>{day.isoformat()}</td><td>{count}</td></tr>"
        for day, count in stats["daily"] if count
    )
    return f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Chrono Detective Git 개발 활동 보고서</title>
<style>
:root{{color-scheme:light;--ink:#17243a;--muted:#617087;--blue:#3478d4;--line:#dfe6ef;--paper:#f4f7fc}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);font-family:"Malgun Gothic","Noto Sans KR",Arial,sans-serif;color:var(--ink)}}
main{{max-width:1240px;margin:36px auto;padding:0 24px}}.kicker{{font-size:13px;font-weight:700;letter-spacing:.14em;color:#355fc4;text-transform:uppercase}}
h1{{font-size:38px;margin:8px 0 6px}}.meta{{color:var(--muted);margin:0 0 26px}}
.metrics{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:0 0 22px}}.metric{{background:white;border:1px solid var(--line);border-radius:18px;padding:20px 22px;box-shadow:0 5px 18px #192e4d0b}}
.metric small{{display:block;color:var(--muted);font-size:13px;margin-bottom:8px}}.metric strong{{font-size:28px;letter-spacing:-.03em}}
.panel{{background:white;border:1px solid var(--line);border-radius:18px;padding:24px 26px;box-shadow:0 5px 18px #192e4d0b}}.panel h2{{font-size:20px;margin:0 0 8px}}.panel p{{color:var(--muted);margin:0 0 14px}}svg{{width:100%;height:auto;display:block}}.axis{{font:12px Arial,sans-serif;fill:#69788e}}.value{{font:12px Arial,sans-serif;font-weight:700;fill:#234c8d}}
details{{margin-top:16px;color:var(--muted)}}table{{border-collapse:collapse;margin-top:8px;min-width:280px}}td,th{{padding:7px 12px;border-bottom:1px solid var(--line);text-align:left}}.note{{font-size:12px;color:var(--muted);margin:16px 4px}}
@media(max-width:760px){{.metrics{{grid-template-columns:repeat(2,1fr)}}h1{{font-size:30px}}}}
</style></head><body><main>
<div class="kicker">Git Repository Audit</div><h1>Chrono Detective 개발 활동 보고서</h1>
<p class="meta">{html.escape(stats['branch'])} 브랜치 · 기준 커밋 {html.escape(stats['head'])} · 생성일 {date.today().isoformat()}</p>
<section class="metrics" aria-label="개발 통계">
<div class="metric"><small>개발 시작일</small><strong>{first}</strong></div>
<div class="metric"><small>개발 기간</small><strong>{stats['period_days']}일</strong></div>
<div class="metric"><small>전체 커밋</small><strong>{stats['commit_total']}회</strong></div>
<div class="metric"><small>커밋 활동일</small><strong>{stats['active_days']}일</strong></div>
</section>
<section class="panel"><h2>일별 커밋 추이</h2><p>{first}부터 {last}까지, 커밋이 없는 날짜는 0회로 표시합니다.</p>
{chart_svg(stats['daily'])}
<details><summary>커밋이 발생한 날짜별 수치</summary><table><thead><tr><th>날짜</th><th>커밋 수</th></tr></thead><tbody>{daily_rows}</tbody></table></details>
</section><p class="note">집계 기준: 저장소 {html.escape(str(stats['ref']))}에서 확인되는 커밋 기록. 병합 커밋을 포함합니다. 개발 기간은 시작일과 마지막 커밋일을 모두 포함해 계산합니다.</p>
</main></body></html>'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a standalone HTML Git activity report.")
    parser.add_argument("--ref", default="HEAD", help="Git branch, tag, or commit to audit (default: HEAD)")
    parser.add_argument("--output", default="git-audit-report.html", help="HTML output path")
    args = parser.parse_args()
    root = Path(git("rev-parse", "--show-toplevel", cwd=Path.cwd()))
    output = Path(args.output)
    if not output.is_absolute():
        output = root / output
    stats = collect_stats(root, args.ref)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_html(stats), encoding="utf-8")
    print(f"Saved {output}")
    print(f"{stats['first']}–{stats['last']} | {stats['period_days']} days | {stats['commit_total']} commits | {stats['active_days']} active days | {stats['head']}")


if __name__ == "__main__":
    main()
