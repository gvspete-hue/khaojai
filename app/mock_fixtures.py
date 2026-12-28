"""Canned model outputs for offline (mock) mode.

Each bundled sample in ``samples/`` has a fixture that mirrors what
Nemotron 3.5 Super VL returns in live mode, in English and Korean. The
deterministic Thai-date layer, verification-correction logic, deadline
engine and .ics builder all run unchanged on top of these fixtures.

The fixtures deliberately include one model slip on the MEA bill (a B.E.
year left unconverted) and one on the school invoice (a misread total) so
the correction paths are visible in the demo.
"""

from __future__ import annotations

SAMPLE_FILES: dict[str, str] = {
    "90day": "sample_90day_receipt.png",
    "mea": "sample_mea_bill.png",
    "school": "sample_school_invoice.png",
}

FIXTURES: dict[str, dict] = {
    "90day": {
        "extract_base": {
            "doc_type": "immigration_90day_receipt",
            "title_th": "ใบรับแจ้งการพักอาศัยของคนต่างด้าวในราชอาณาจักรเกินกว่าสามเดือน (ตม.47)",
            "issuer": "Immigration Bureau, Division 1 (Chaeng Watthana)",
            "language_mix": "th",
            "confidence": 0.93,
            "transcription": (
                "สำนักงานตรวจคนเข้าเมือง\n"
                "กองบังคับการตรวจคนเข้าเมือง 1\n"
                "ใบรับแจ้งการพักอาศัยของคนต่างด้าวในราชอาณาจักรเกินกว่าสามเดือน (ตม.47)\n"
                "ได้รับแจ้งการพักอาศัยของคนต่างด้าว ตามมาตรา 37(5) แห่งพระราชบัญญัติคนเข้าเมือง พ.ศ. 2522\n"
                "ชื่อผู้แจ้ง: MR. YUNG JO\n"
                "เลขที่หนังสือเดินทาง: M12345678\n"
                "สัญชาติ: KOREA\n"
                "ที่อยู่: 123/45 ซอยสุขุมวิท 71 แขวงคลองตันเหนือ เขตวัฒนา กรุงเทพมหานคร 10110\n"
                "วันที่แจ้ง: 15 ตุลาคม 2569\n"
                "ครบกำหนดแจ้งครั้งต่อไป: 13 มกราคม 2570\n"
                "เลขที่รับแจ้ง: ตม.47/69-045123\n"
                "หมายเหตุ: ต้องแจ้งครั้งต่อไปภายใน 15 วันก่อนหรือ 7 วันหลังวันครบกำหนด"
            ),
            "fields": {
                "holder_or_recipient": "MR. YUNG JO",
                "id_number": "M12345678",
                "reference_number": "ตม.47/69-045123",
                "address": "123/45 Soi Sukhumvit 71, Khlong Tan Nuea, Watthana, Bangkok 10110",
                "issue_date_raw": "15 ตุลาคม 2569",
                "due_date_raw": "13 มกราคม 2570",
                "valid_until_raw": None,
                "period_start_raw": None,
                "period_end_raw": None,
                "total_raw": None,
            },
            "dates": [
                {"raw": "15 ตุลาคม 2569", "meaning": "issue", "ce": "2026-10-15"},
                {"raw": "13 มกราคม 2570", "meaning": "due", "ce": "2027-01-13"},
            ],
            "money": [],
            "risk_level": "action_soon",
        },
        "text": {
            "en": {
                "summary": (
                    "This is the Immigration Bureau receipt confirming that your 90-day residence notification (TM.47) "
                    "was filed on 15 October 2026 (B.E. 2569). Your next notification is due on 13 January 2027 "
                    "(B.E. 2570). The receipt notes that the next report may be filed from 15 days before to 7 days "
                    "after the due date — so the filing window opens on 29 December 2026."
                ),
                "key_points": [
                    "TM.47 90-day residence notification receipt issued by Immigration Bureau, Division 1.",
                    "Filed on 15 October 2026 (B.E. 2569); next report due 13 January 2027 (B.E. 2570).",
                    "Next report window: 15 days before to 7 days after the due date.",
                    "Holder MR. YUNG JO, passport M12345678, receipt no. ตม.47/69-045123.",
                ],
                "what_to_do": [
                    {
                        "action": "File the next 90-day notification (TM.47)",
                        "due_date_ce": "2027-01-13",
                        "where": "Immigration Bureau e-service online, or Immigration Division 1, Chaeng Watthana",
                        "bring": [
                            "Passport",
                            "This TM.47 receipt",
                            "TM.6 arrival card (if you kept it)",
                            "TM.30 residence notification receipt or lease",
                        ],
                        "if_missed": "A late 90-day report can be fined; filing within the 7-day grace window after the due date is normally accepted.",
                    },
                    {
                        "action": "Keep this receipt inside your passport until the next report",
                        "due_date_ce": None,
                        "where": None,
                        "bring": [],
                        "if_missed": "You may be asked to show it at the airport or at your next extension.",
                    },
                ],
                "uncertainty": [],
            },
            "ko": {
                "summary": (
                    "이민국이 2026년 10월 15일(불기 2569년) 접수한 90일 체류신고(ตม.47) 영수증입니다. 다음 신고 기한은 "
                    "2027년 1월 13일(불기 2570년)이고, 영수증에는 기한 기준 15일 전부터 7일 후까지 신고할 수 있다고 "
                    "적혀 있습니다 — 즉 신고 가능 기간은 2026년 12월 29일부터 열립니다."
                ),
                "key_points": [
                    "이민국 1관할(짜엥왓타나)이 발급한 ตม.47 90일 체류신고 영수증.",
                    "2026년 10월 15일(불기 2569) 신고, 다음 신고 기한은 2027년 1월 13일(불기 2570).",
                    "다음 신고 가능 기간: 기한 15일 전 ~ 7일 후.",
                    "성명 MR. YUNG JO, 여권 M12345678, 접수번호 ตม.47/69-045123.",
                ],
                "what_to_do": [
                    {
                        "action": "다음 90일 체류신고(ตม.47) 접수하기",
                        "due_date_ce": "2027-01-13",
                        "where": "이민국 온라인 전자서비스 또는 이민국 1관할(짜엥왓타나)",
                        "bring": [
                            "여권",
                            "이 ตม.47 영수증",
                            "TM.6 입국 카드(보관 중이면)",
                            "ตม.30 체류지 신고 영수증 또는 임대계약서",
                        ],
                        "if_missed": "90일 신고를 늦게 하면 과태료가 붙을 수 있고, 기한 후 7일 이내 접수는 보통 인정됩니다.",
                    },
                    {
                        "action": "이 영수증을 다음 신고 때까지 여권에 보관하기",
                        "due_date_ce": None,
                        "where": None,
                        "bring": [],
                        "if_missed": "공항이나 다음 연장 심사 때 제시를 요구받을 수 있습니다.",
                    },
                ],
                "uncertainty": [],
            },
        },
        "verify": {
            "agree": True,
            "confidence": 0.95,
            "corrections": [],
            "missing": [],
            "notes": {
                "en": [
                    "The receipt number and passport number match the printed text.",
                    "Next report date reads 13 มกราคม 2570 = 13 January 2027.",
                ],
                "ko": [
                    "접수번호와 여권번호가 인쇄된 글자와 일치합니다.",
                    "다음 신고일은 13 มกราคม 2570 = 2027년 1월 13일입니다.",
                ],
            },
        },
    },
    "mea": {
        "extract_base": {
            "doc_type": "electricity_bill",
            "title_th": "ใบแจ้งค่าไฟฟ้า การไฟฟ้านครหลวง",
            "issuer": "Metropolitan Electricity Authority (MEA)",
            "language_mix": "mixed",
            "confidence": 0.91,
            "transcription": (
                "การไฟฟ้านครหลวง METROPOLITAN ELECTRICITY AUTHORITY\n"
                "ใบแจ้งค่าไฟฟ้า / ELECTRICITY BILL\n"
                "เลขที่ใบแจ้งหนี้ Invoice No.: 6901-2345-6789\n"
                "รหัสผู้ใช้ไฟ CA/Ref No.: 0201-556677\n"
                "ชื่อผู้ใช้ไฟ: MR. YUNG JO\n"
                "สถานที่ใช้ไฟ: 123/45 ซอยสุขุมวิท 71 เขตวัฒนา กรุงเทพมหานคร 10110\n"
                "รอบบิล Billing period: 28 พฤศจิกายน 2569 – 27 ธันวาคม 2569\n"
                "วันที่ออกใบแจ้งหนี้ Issue date: 29 ธันวาคม 2569\n"
                "กำหนดชำระ Due date: 12 มกราคม 2570\n"
                "จำนวนหน่วย Units: 412 kWh\n"
                "ค่าไฟฟ้ารวมทั้งสิ้น Total amount: 1,284.50 บาท\n"
                "กรุณาชำระเงินภายในวันที่ 12 มกราคม 2570 หากพ้นกำหนดจะต้องเสียค่าปรับ"
            ),
            "fields": {
                "holder_or_recipient": "MR. YUNG JO",
                "id_number": "0201-556677",
                "reference_number": "6901-2345-6789",
                "address": "123/45 Soi Sukhumvit 71, Watthana, Bangkok 10110",
                "issue_date_raw": "29 ธันวาคม 2569",
                "due_date_raw": "12 มกราคม 2570",
                "valid_until_raw": None,
                "period_start_raw": "28 พฤศจิกายน 2569",
                "period_end_raw": "27 ธันวาคม 2569",
                "total_raw": "1,284.50 บาท",
            },
            # Deliberate model slip: the issue date's CE value was left in B.E.
            "dates": [
                {"raw": "28 พฤศจิกายน 2569", "meaning": "period_start", "ce": "2026-11-28"},
                {"raw": "27 ธันวาคม 2569", "meaning": "period_end", "ce": "2026-12-27"},
                {"raw": "29 ธันวาคม 2569", "meaning": "issue", "ce": "2569-12-29"},
                {"raw": "12 มกราคม 2570", "meaning": "due", "ce": "2027-01-12"},
            ],
            "money": [
                {"label": "Electricity charge, 412 kWh", "raw": "1,284.50 บาท", "amount_thb": 1284.5}
            ],
            "risk_level": "action_soon",
        },
        "text": {
            "en": {
                "summary": (
                    "An MEA (Bangkok) electricity bill for the 28 November – 27 December 2026 billing period, "
                    "412 kWh used. The total is 1,284.50 THB and it is due on 12 January 2027 (B.E. 2570). "
                    "Paying after the due date adds a late-payment charge."
                ),
                "key_points": [
                    "Issued 29 December 2026 (B.E. 2569) by the Metropolitan Electricity Authority.",
                    "Billing period 28 Nov – 27 Dec 2026; 412 kWh used.",
                    "Total 1,284.50 THB, due 12 January 2027 (B.E. 2570).",
                    "Invoice 6901-2345-6789 · user code 0201-556677.",
                ],
                "what_to_do": [
                    {
                        "action": "Pay the electricity bill",
                        "due_date_ce": "2027-01-12",
                        "where": "MEA Smart Life app, 7-Eleven, an MEA counter, or a Thai bank app",
                        "bring": [
                            "This bill — invoice no. 6901-2345-6789",
                            "User code 0201-556677",
                        ],
                        "if_missed": "A late-payment charge is added, and power can be disconnected if the bill stays unpaid.",
                    }
                ],
                "uncertainty": [],
            },
            "ko": {
                "summary": (
                    "MEA(방콕 전기청)의 2026년 11월 28일~12월 27일 사용분 전기요금 고지서입니다. 사용량은 412kWh, "
                    "총액은 1,284.50밧이며 납부 기한은 2027년 1월 12일(불기 2570년)입니다. 기한이 지나면 연체료가 붙습니다."
                ),
                "key_points": [
                    "2026년 12월 29일(불기 2569) MEA 발행.",
                    "청구 기간 2026년 11월 28일 ~ 12월 27일, 사용량 412kWh.",
                    "총액 1,284.50밧, 납부 기한 2027년 1월 12일(불기 2570).",
                    "고지서 번호 6901-2345-6789 · 사용자 코드 0201-556677.",
                ],
                "what_to_do": [
                    {
                        "action": "전기요금 납부하기",
                        "due_date_ce": "2027-01-12",
                        "where": "MEA Smart Life 앱, 세븐일레븐, MEA 창구, 또는 태국 은행 앱",
                        "bring": [
                            "이 고지서 — 고지서 번호 6901-2345-6789",
                            "사용자 코드 0201-556677",
                        ],
                        "if_missed": "연체료가 붙고, 오래 납부하지 않으면 전기가 끊길 수 있습니다.",
                    }
                ],
                "uncertainty": [],
            },
        },
        "verify": {
            "agree": True,
            "confidence": 0.9,
            "corrections": [],
            "missing": [],
            "notes": {
                "en": [
                    "The total reads 1,284.50 บาท for 412 units.",
                    "The issue date is printed in the Buddhist Era (2569); it is 29 December 2026 in the Gregorian calendar.",
                ],
                "ko": [
                    "총액은 412kWh 기준 1,284.50밧으로 읽힙니다.",
                    "발행일은 불기 2569년으로 인쇄되어 있으며 서기로는 2026년 12월 29일입니다.",
                ],
            },
        },
    },
    "school": {
        "extract_base": {
            "doc_type": "school_invoice",
            "title_th": "ใบแจ้งหนี้ค่าธรรมเนียมการศึกษา",
            "issuer": "Siam Horizon International School (demo school)",
            "language_mix": "mixed",
            "confidence": 0.9,
            "transcription": (
                "SIAM HORIZON INTERNATIONAL SCHOOL (SAMPLE)\n"
                "INVOICE / ใบแจ้งหนี้ค่าธรรมเนียมการศึกษา\n"
                "Invoice No.: SHIS-2027-0148\n"
                "Issue date: 18 ธันวาคม 2569\n"
                "Due date: 8 มกราคม 2570\n"
                "Student: ARA JO    Grade: Year 4\n"
                "Parent: MR. YUNG JO\n"
                "Term 2 Tuition (Jan-Apr 2027): 92,000.00 THB\n"
                "School bus service: 12,500.00 THB\n"
                "TOTAL DUE: 104,500.00 THB\n"
                "Please pay by bank transfer to: Siam Horizon International School, Bangkok Bank, Acc 123-456-7890"
            ),
            "fields": {
                "holder_or_recipient": "ARA JO",
                "id_number": "SHIS-2027-0148",
                "reference_number": "SHIS-2027-0148",
                "address": None,
                "issue_date_raw": "18 ธันวาคม 2569",
                "due_date_raw": "8 มกราคม 2570",
                "valid_until_raw": None,
                "period_start_raw": None,
                "period_end_raw": None,
                "total_raw": "104,000.00 THB",
            },
            "dates": [
                {"raw": "18 ธันวาคม 2569", "meaning": "issue", "ce": "2026-12-18"},
                {"raw": "8 มกราคม 2570", "meaning": "due", "ce": "2027-01-08"},
            ],
            # Deliberate model slip: the total was misread — the verification pass fixes it.
            "money": [
                {"label": "Term 2 tuition (Jan–Apr 2027)", "raw": "92,000.00 THB", "amount_thb": 92000.0},
                {"label": "School bus service", "raw": "12,500.00 THB", "amount_thb": 12500.0},
                {"label": "Total due", "raw": "104,000.00 THB", "amount_thb": 104000.0},
            ],
            "risk_level": "action_soon",
        },
        "text": {
            "en": {
                "summary": (
                    "A Term 2 tuition invoice from Siam Horizon International School (demo) for student ARA JO, "
                    "Year 4: tuition 92,000.00 THB plus school bus 12,500.00 THB, total 104,500.00 THB, due "
                    "8 January 2027 (B.E. 2570). Pay by bank transfer to the account printed on the invoice."
                ),
                "key_points": [
                    "Invoice SHIS-2027-0148, issued 18 December 2026 (B.E. 2569).",
                    "Student ARA JO (Year 4), parent MR. YUNG JO.",
                    "Tuition 92,000.00 THB + school bus 12,500.00 THB = 104,500.00 THB.",
                    "Due 8 January 2027 (B.E. 2570); pay by transfer to Bangkok Bank 123-456-7890.",
                ],
                "what_to_do": [
                    {
                        "action": "Pay Term 2 tuition and bus fee by bank transfer",
                        "due_date_ce": "2027-01-08",
                        "where": "Bank transfer to Siam Horizon International School, Bangkok Bank 123-456-7890",
                        "bring": [
                            "This invoice — reference SHIS-2027-0148",
                            "Transfer slip to send to the school finance office",
                        ],
                        "if_missed": "Contact the school finance office; late payment may delay the term booking or bus seat.",
                    },
                    {
                        "action": "Ask the school finance office for the receipt (ใบเสร็จ)",
                        "due_date_ce": None,
                        "where": "School finance office",
                        "bring": ["Transfer slip"],
                        "if_missed": None,
                    },
                ],
                "uncertainty": [],
            },
            "ko": {
                "summary": (
                    "시암 호라이즌 국제학교(데모)가 학생 ARA JO(Year 4) 학부모에게 보낸 2학기 학비 고지서입니다. "
                    "학비 92,000.00밧 + 스쿨버스 12,500.00밧, 합계 104,500.00밧이며 납부 기한은 2027년 1월 8일"
                    "(불기 2570년)입니다. 고지서에 적힌 계좌로 송금하면 됩니다."
                ),
                "key_points": [
                    "고지서 SHIS-2027-0148, 발행일 2026년 12월 18일(불기 2569).",
                    "학생 ARA JO(Year 4), 학부모 MR. YUNG JO.",
                    "학비 92,000.00밧 + 스쿨버스 12,500.00밧 = 104,500.00밧.",
                    "납부 기한 2027년 1월 8일(불기 2570), 방콕은행 123-456-7890 계좌로 송금.",
                ],
                "what_to_do": [
                    {
                        "action": "2학기 학비·버스비 계좌이체로 납부하기",
                        "due_date_ce": "2027-01-08",
                        "where": "시암 호라이즌 국제학교 방콕은행 123-456-7890 계좌",
                        "bring": [
                            "이 고지서 — 참조번호 SHIS-2027-0148",
                            "학교 재무실에 보낼 이체 영수증",
                        ],
                        "if_missed": "학교 재무실에 연락하세요. 납부가 늦어지면 학기 자리나 버스 좌석이 밀릴 수 있습니다.",
                    },
                    {
                        "action": "학교 재무실에서 영수증(ใบเสร็จ) 받기",
                        "due_date_ce": None,
                        "where": "학교 재무실",
                        "bring": ["이체 영수증"],
                        "if_missed": None,
                    },
                ],
                "uncertainty": [],
            },
        },
        "verify": {
            "agree": False,
            "confidence": 0.9,
            "corrections": [
                {
                    "path": "fields.total_raw",
                    "extracted": "104,000.00 THB",
                    "correct": "104,500.00 THB",
                    "reason": "92,000.00 + 12,500.00 = 104,500.00, and the TOTAL DUE line reads 104,500.00 THB.",
                },
                {
                    "path": "money.2.amount_thb",
                    "extracted": 104000.0,
                    "correct": 104500.0,
                    "reason": "The total due is 104,500.00 THB.",
                },
            ],
            "missing": [],
            "notes": {
                "en": ["The total was misread in the first pass; corrected to 104,500.00 THB."],
                "ko": ["첫 판독에서 합계를 잘못 읽어 104,500.00밧으로 정정했습니다."],
            },
        },
    },
    "generic": {
        "extract_base": {
            "doc_type": "other",
            "title_th": None,
            "issuer": None,
            "language_mix": "mixed",
            "confidence": 0.3,
            "transcription": "",
            "fields": {
                "holder_or_recipient": None,
                "id_number": None,
                "reference_number": None,
                "address": None,
                "issue_date_raw": None,
                "due_date_raw": None,
                "valid_until_raw": None,
                "period_start_raw": None,
                "period_end_raw": None,
                "total_raw": None,
            },
            "dates": [],
            "money": [],
            "risk_level": "info",
        },
        "text": {
            "en": {
                "summary": (
                    "This image is not one of the bundled demo samples. Demo (mock) mode only knows the three "
                    "samples under samples/. Run the app with NEBIUS_API_KEY set to read any real document."
                ),
                "key_points": ["Mock mode — no model was called."],
                "what_to_do": [],
                "uncertainty": [
                    {
                        "field": "image",
                        "issue": "No fixture matches this image in demo mode.",
                    }
                ],
            },
            "ko": {
                "summary": (
                    "이 이미지는 데모에 포함된 샘플이 아닙니다. 데모(모의) 모드는 samples/ 폴더의 세 샘플만 "
                    "인식합니다. 실제 서류를 읽으려면 NEBIUS_API_KEY를 설정하고 실행하세요."
                ),
                "key_points": ["모의 모드 — 모델을 호출하지 않았습니다."],
                "what_to_do": [],
                "uncertainty": [
                    {"field": "image", "issue": "데모 모드에서 이 이미지와 맞는 픽스처가 없습니다."}
                ],
            },
        },
        "verify": {
            "agree": True,
            "confidence": 0.3,
            "corrections": [],
            "missing": [],
            "notes": {"en": [], "ko": []},
        },
    },
}
