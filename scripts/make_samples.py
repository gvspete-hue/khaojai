#!/usr/bin/env python3
"""Render the three bundled sample documents to PNG with headless Chromium.

Chromium shapes Thai text correctly (HarfBuzz), so the samples look like
real paperwork instead of PIL's unshaped Thai. Each page carries a clear
"SAMPLE — NOT A REAL DOCUMENT" watermark.

Usage (from projects/khaojai/):

    python scripts/make_samples.py
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "samples"


def _first_existing(*candidates: Path) -> Path | None:
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


THAI_FONT = _first_existing(
    ROOT / "web" / "fonts" / "NotoSansThai.ttf",
    Path("/workspace/.fonts/NotoSansThai.ttf"),
    Path.home() / ".fonts" / "NotoSansThai.ttf",
)
KR_FONT = _first_existing(
    Path(os.environ.get("KHAOJAI_KR_FONT", "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf")),
)
if THAI_FONT is None:
    raise SystemExit("NotoSansThai.ttf not found (expected at web/fonts/NotoSansThai.ttf)")

_KR_FACE = (
    f'@font-face {{ font-family: "NotoKR"; src: url("file://{KR_FONT}") format("truetype"); }}'
    if KR_FONT is not None
    else ""
)

BASE_CSS = f"""
@font-face {{ font-family: "NotoThai"; src: url("file://{THAI_FONT}") format("truetype"); }}
{_KR_FACE}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; background: #e9e4d8; }}
.doc {{
  width: 1000px; height: 1414px; background: #fffdf7; position: relative; overflow: hidden;
  padding: 56px 68px; font-family: "NotoThai", "NotoKR", sans-serif; color: #1b1b1b;
  font-size: 21px; line-height: 1.5;
}}
.watermark {{
  position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
  transform: rotate(-27deg); font-family: "NotoThai", sans-serif; font-size: 58px; font-weight: 700;
  color: rgba(178, 34, 34, 0.10); letter-spacing: 4px; white-space: nowrap; pointer-events: none;
  z-index: 5;
}}
.header {{ display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 3px solid #1b1b1b; padding-bottom: 18px; }}
.org {{ font-size: 30px; font-weight: 700; line-height: 1.25; }}
.org small {{ display:block; font-size: 17px; font-weight: 400; color:#444; margin-top:4px; letter-spacing: .5px; }}
.badge {{
  width: 92px; height: 92px; border: 3px solid #14524a; border-radius: 50%; color:#14524a;
  display:flex; align-items:center; justify-content:center; font-size: 30px; font-weight:700;
  font-family: "NotoThai"; flex: none; margin-left: 20px; text-align:center; line-height:1.1;
}}
.doc-title {{ font-size: 25px; font-weight: 700; margin-top: 26px; line-height: 1.35; }}
.doc-sub {{ font-size: 17px; color: #555; margin-top: 4px; }}
.kv {{ width: 100%; border-collapse: collapse; margin-top: 22px; }}
.kv td {{ padding: 7px 10px; border-bottom: 1px solid #d8d2c4; vertical-align: top; }}
.kv td.k {{ width: 38%; color: #444; font-size: 19px; }}
.kv td.v {{ font-size: 22px; font-weight: 600; }}
.hl {{
  margin-top: 22px; border: 2px solid #8a1c1c; background: #fbf1ec; border-radius: 6px; padding: 16px 20px;
}}
.hl .label {{ font-size: 17px; color: #6b2020; }}
.hl .value {{ font-size: 27px; font-weight: 700; color: #7c1616; }}
.note {{ margin-top: 20px; font-size: 18px; color: #333; }}
.fine {{ margin-top: 26px; font-size: 15px; color: #777; border-top: 1px dashed #bbb; padding-top: 12px; }}
.stamp {{
  position: absolute; right: 86px; bottom: 190px; width: 190px; height: 190px; border: 5px double #a32222;
  border-radius: 50%; color: #a32222; transform: rotate(-14deg); display:flex; flex-direction:column;
  align-items:center; justify-content:center; font-weight:700; font-size: 20px; opacity: .82; text-align:center;
}}
.stamp b {{ font-size: 24px; }}
.grid2 {{ display:flex; gap: 30px; }}
.grid2 > div {{ flex: 1; }}
table.items {{ width: 100%; border-collapse: collapse; margin-top: 24px; font-size: 20px; }}
table.items th {{ background: #14524a; color: #fff; text-align: left; padding: 10px 12px; font-weight: 600; }}
table.items td {{ padding: 10px 12px; border-bottom: 1px solid #cfc9bb; }}
table.items td.num, table.items th.num {{ text-align: right; white-space: nowrap; }}
.total-box {{ margin-top: 20px; background: #14524a; color: #fff; padding: 18px 24px; border-radius: 6px; display:flex; justify-content: space-between; align-items:center; }}
.total-box .t1 {{ font-size: 19px; }}
.total-box .t2 {{ font-size: 34px; font-weight: 700; }}
.barcode {{ margin-top: 26px; height: 54px; background: repeating-linear-gradient(90deg, #1b1b1b 0 3px, transparent 3px 6px, #1b1b1b 6px 7px, transparent 7px 11px, #1b1b1b 11px 15px, transparent 15px 17px); }}
"""

WATERMARK = '<div class="watermark">SAMPLE — NOT A REAL DOCUMENT</div>'


def doc_90day() -> str:
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
<div class="doc">
  {WATERMARK}
  <div class="header">
    <div class="org">สำนักงานตรวจคนเข้าเมือง<br><small>IMMIGRATION BUREAU</small><small>กองบังคับการตรวจคนเข้าเมือง 1 · IMMIGRATION DIVISION 1</small></div>
    <div class="badge">ตม.<br>47</div>
  </div>

  <div class="doc-title">ใบรับแจ้งการพักอาศัยของคนต่างด้าวในราชอาณาจักรเกินกว่าสามเดือน (ตม.47)</div>
  <div class="doc-sub">Receipt for Notification of Residence of an Alien in the Kingdom Exceeding Ninety Days (TM.47)</div>

  <p style="margin-top:18px; font-size:19px; color:#333;">ได้รับแจ้งการพักอาศัยของคนต่างด้าว ตามมาตรา 37(5) แห่งพระราชบัญญัติคนเข้าเมือง พ.ศ. 2522<br>
  <span style="font-size:16px; color:#666;">Notification received under Section 37(5), Immigration Act B.E. 2522</span></p>

  <table class="kv">
    <tr><td class="k">ชื่อผู้แจ้ง / Name</td><td class="v">MR. YUNG JO</td></tr>
    <tr><td class="k">เลขที่หนังสือเดินทาง / Passport No.</td><td class="v">M12345678</td></tr>
    <tr><td class="k">สัญชาติ / Nationality</td><td class="v">KOREA (대한민국)</td></tr>
    <tr><td class="k">ที่อยู่ / Address</td><td class="v" style="font-size:20px;">123/45 ซอยสุขุมวิท 71 แขวงคลองตันเหนือ เขตวัฒนา<br>กรุงเทพมหานคร 10110</td></tr>
  </table>

  <div class="grid2" style="margin-top:22px;">
    <div class="hl" style="margin-top:0;">
      <div class="label">วันที่แจ้ง / Report date</div>
      <div class="value">15 ตุลาคม 2569</div>
    </div>
    <div class="hl" style="margin-top:0;">
      <div class="label">ครบกำหนดแจ้งครั้งต่อไป / Next report due</div>
      <div class="value">13 มกราคม 2570</div>
    </div>
  </div>

  <table class="kv">
    <tr><td class="k">เลขที่รับแจ้ง / Receipt No.</td><td class="v">ตม.47/69-045123</td></tr>
  </table>

  <div class="note">หมายเหตุ: ต้องแจ้งครั้งต่อไปภายใน 15 วันก่อนหรือ 7 วันหลังวันครบกำหนด<br>
  <span style="font-size:15px; color:#666;">Note: the next notification may be filed from 15 days before to 7 days after the due date.</span></div>

  <div class="stamp"><b>รับแจ้งแล้ว</b>RECEIVED<br>15 ต.ค. 2569</div>

  <div class="fine">เอกสารตัวอย่างเพื่อสาธิต · SAMPLE ONLY — not a real Immigration Bureau document. Names, passport and numbers are fictional.</div>
</div></body></html>"""


def doc_mea() -> str:
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
<div class="doc">
  {WATERMARK}
  <div class="header">
    <div class="org">การไฟฟ้านครหลวง<br><small>METROPOLITAN ELECTRICITY AUTHORITY</small><small>ฝ่ายบริการลูกค้า · CUSTOMER SERVICE</small></div>
    <div class="badge" style="border-color:#0e4d8a; color:#0e4d8a;">MEA</div>
  </div>

  <div class="doc-title">ใบแจ้งค่าไฟฟ้า / ELECTRICITY BILL</div>
  <div class="doc-sub">รอบบิล Billing period: 28 พฤศจิกายน 2569 – 27 ธันวาคม 2569</div>

  <table class="kv">
    <tr><td class="k">เลขที่ใบแจ้งหนี้ Invoice No.</td><td class="v">6901-2345-6789</td></tr>
    <tr><td class="k">รหัสผู้ใช้ไฟ CA / Ref No.</td><td class="v">0201-556677</td></tr>
    <tr><td class="k">ชื่อผู้ใช้ไฟ / Customer</td><td class="v">MR. YUNG JO</td></tr>
    <tr><td class="k">สถานที่ใช้ไฟ / Service address</td><td class="v" style="font-size:20px;">123/45 ซอยสุขุมวิท 71 เขตวัฒนา กรุงเทพมหานคร 10110</td></tr>
    <tr><td class="k">วันที่ออกใบแจ้งหนี้ / Issue date</td><td class="v">29 ธันวาคม 2569</td></tr>
    <tr><td class="k">กำหนดชำระ / Due date</td><td class="v" style="color:#8a1c1c;">12 มกราคม 2570</td></tr>
    <tr><td class="k">จำนวนหน่วย / Units</td><td class="v">412 kWh</td></tr>
  </table>

  <table class="items">
    <tr><th>รายการ / Description</th><th class="num">จำนวนเงิน / Amount</th></tr>
    <tr><td>ค่าไฟฟ้า Electricity charge — 412 kWh</td><td class="num">1,284.50 บาท</td></tr>
  </table>

  <div class="total-box">
    <div class="t1">ค่าไฟฟ้ารวมทั้งสิ้น / TOTAL AMOUNT<br><span style="font-size:15px; opacity:.85;">กรุณาชำระเงินภายในวันที่ 12 มกราคม 2570 · Pay by 12 มกราคม 2570</span></div>
    <div class="t2">1,284.50 บาท</div>
  </div>

  <div class="note">หากพ้นกำหนดจะต้องเสียค่าปรับ — a late-payment charge applies after the due date.</div>
  <div class="barcode"></div>

  <div class="fine">เอกสารตัวอย่างเพื่อสาธิต · SAMPLE ONLY — not a real MEA bill. Account and amounts are fictional.</div>
</div></body></html>"""


def doc_school() -> str:
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
<div class="doc">
  {WATERMARK}
  <div class="header">
    <div class="org">SIAM HORIZON INTERNATIONAL SCHOOL<br><small>(DEMO SCHOOL — SAMPLE INVOICE)</small><small>Bang Kapi, Bangkok · +66 2 000 0000</small></div>
    <div class="badge" style="border-color:#77500c; color:#77500c;">SHIS</div>
  </div>

  <div class="doc-title">INVOICE / ใบแจ้งหนี้ค่าธรรมเนียมการศึกษา</div>
  <div class="doc-sub">Term 2 · January – April 2027</div>

  <table class="kv">
    <tr><td class="k">Invoice No.</td><td class="v">SHIS-2027-0148</td></tr>
    <tr><td class="k">Issue date</td><td class="v">18 ธันวาคม 2569</td></tr>
    <tr><td class="k">Due date</td><td class="v" style="color:#8a1c1c;">8 มกราคม 2570</td></tr>
    <tr><td class="k">Student / Grade</td><td class="v">ARA JO · Year 4</td></tr>
    <tr><td class="k">Parent / Guardian</td><td class="v">MR. YUNG JO</td></tr>
  </table>

  <table class="items">
    <tr><th>รายการ / Description</th><th class="num">จำนวนเงิน / Amount</th></tr>
    <tr><td>Term 2 Tuition (Jan–Apr 2027)</td><td class="num">92,000.00 THB</td></tr>
    <tr><td>School bus service</td><td class="num">12,500.00 THB</td></tr>
  </table>

  <div class="total-box" style="background:#77500c;">
    <div class="t1">TOTAL DUE / รวมทั้งสิ้น<br><span style="font-size:15px; opacity:.9;">Please pay by 8 January 2027</span></div>
    <div class="t2">104,500.00 THB</div>
  </div>

  <div class="note">Please pay by bank transfer to: <b>Siam Horizon International School</b><br>
  Bangkok Bank · Account 123-456-7890 · Reference: SHIS-2027-0148</div>

  <div class="fine">เอกสารตัวอย่างเพื่อสาธิต · SAMPLE ONLY — demo school, fictional student and amounts.</div>
</div></body></html>"""


SCREENS = {
    "sample_90day_receipt.png": doc_90day,
    "sample_mea_bill.png": doc_mea,
    "sample_school_invoice.png": doc_school,
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir, sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1000, "height": 1414}, device_scale_factor=1)
        for filename, builder in SCREENS.items():
            html_path = Path(tmpdir) / (filename + ".html")
            html_path.write_text(builder(), encoding="utf-8")
            page.goto(html_path.as_uri())
            page.wait_for_timeout(300)
            page.screenshot(path=str(OUT / filename), full_page=False)
            print("wrote", OUT / filename)
        browser.close()


if __name__ == "__main__":
    main()
