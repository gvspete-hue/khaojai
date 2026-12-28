#!/usr/bin/env python3
"""Analyze a document image from the command line and print the action card.

Usage (from projects/khaojai/):

    python scripts/demo_cli.py samples/sample_90day_receipt.png
    python scripts/demo_cli.py my_bill.jpg --lang ko --ics reminder.ics
    python scripts/demo_cli.py samples/sample_mea_bill.png --json

Without NEBIUS_API_KEY the bundled samples are served from the mock fixtures.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import Settings  # noqa: E402
from app.ics import build_ics  # noqa: E402
from app.nebius_client import NebiusError  # noqa: E402
from app.pipeline import ImageValidationError, Pipeline  # noqa: E402


def render_text(result) -> str:
    lines: list[str] = []
    lines.append(f"== {result.doc_type_label}  [{result.risk_level.upper()}]  confidence {result.confidence:.0%}")
    if result.issuer:
        lines.append(f"   {result.issuer}")
    lines.append("")
    lines.append(result.summary)
    if result.next_due:
        days = result.next_due_days or 0
        phrase = f"in {days} days" if days > 0 else ("today" if days == 0 else f"{-days} days ago")
        lines.append("")
        lines.append(f"Next deadline: {result.next_due} ({phrase})")
    if result.actions:
        lines.append("")
        lines.append("Do this next:")
        for i, action in enumerate(result.actions, start=1):
            due = f" — due {action.due_date} ({action.urgency})" if action.due_date else ""
            lines.append(f"  {i}. {action.action}{due}")
            if action.where:
                lines.append(f"     where: {action.where}")
            if action.bring:
                lines.append(f"     bring: {', '.join(action.bring)}")
            if action.if_missed:
                lines.append(f"     if missed: {action.if_missed}")
    if result.dates:
        lines.append("")
        lines.append("Dates:")
        for d in result.dates:
            flag = "  [CORRECTED]" if d.corrected else ("  [B.E.]" if d.is_be else "")
            lines.append(f"  - {d.raw:<28} -> {d.ce or '?':<12} ({d.meaning}){flag}")
    if result.money:
        lines.append("")
        lines.append("Amounts:")
        for m in result.money:
            amount = f"{m.amount_thb:,.2f} THB" if m.amount_thb is not None else (m.raw or "?")
            lines.append(f"  - {m.label}: {amount}")
    v = result.verification
    lines.append("")
    lines.append(f"Verification: ran={v.ran} agree={v.agree} corrections={sum(1 for c in v.corrections if c.get('applied'))}")
    for c in v.corrections:
        lines.append(f"  * {c.get('path')}: {c.get('extracted')!r} -> {c.get('correct')!r} (applied={c.get('applied')})")
    rc = result.rule_check
    lines.append(f"Rule check: {rc.status}" + (f" ({len(rc.sources)} sources)" if rc.sources else ""))
    for n in rc.notes:
        lines.append(f"  * {n.note} [{n.source_url}]")
    if not rc.notes:
        for n in rc.static_notes[:2]:
            lines.append(f"  - {n}")
    if result.uncertainty:
        lines.append("")
        lines.append("Check by eye:")
        for u in result.uncertainty:
            lines.append(f"  - [{u.severity}] {u.field}: {u.issue}")
    lines.append("")
    lines.append(f"provider={result.provider} calls={result.usage.calls} cost=${result.usage.estimated_cost_usd or 0}")
    return "\n".join(lines)


async def main_async(args: argparse.Namespace) -> int:
    settings = Settings.from_env()
    pipeline = Pipeline(settings)
    try:
        path = Path(args.image)
        try:
            data = path.read_bytes()
            result = await pipeline.analyze(data, "", language=args.lang, note=args.note)
        except FileNotFoundError:
            print(f"file not found: {path}", file=sys.stderr)
            return 2
        except ImageValidationError as exc:
            print(f"invalid image: {exc}", file=sys.stderr)
            return 2
        except NebiusError as exc:
            print(f"Nebius error: {exc}", file=sys.stderr)
            return 1

        if args.json:
            print(json.dumps(result.model_dump(), ensure_ascii=False, indent=2))
        else:
            print(render_text(result))

        if args.ics:
            events = [
                {"date": a.due_date, "summary": a.action, "description": result.summary[:240], "uid": f"{result.id}-a{i}"}
                for i, a in enumerate(result.actions)
                if a.due_date
            ]
            if not events and result.next_due:
                events.append({"date": result.next_due, "summary": f"{result.doc_type_label} deadline", "uid": f"{result.id}-due"})
            Path(args.ics).write_text(build_ics(events), encoding="utf-8")
            print(f"\nwrote {args.ics}")
        return 0
    finally:
        await pipeline.aclose()


def main() -> None:
    parser = argparse.ArgumentParser(description="KhaoJai CLI — analyze a Thai document photo")
    parser.add_argument("image", help="path to a JPEG/PNG/WebP photo")
    parser.add_argument("--lang", choices=["en", "ko"], default="en")
    parser.add_argument("--note", default=None, help="optional context for the model")
    parser.add_argument("--ics", default=None, help="write an .ics reminder file to this path")
    parser.add_argument("--json", action="store_true", help="print the full result JSON")
    args = parser.parse_args()
    raise SystemExit(asyncio.run(main_async(args)))


if __name__ == "__main__":
    main()
