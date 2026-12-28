"""Document-type catalogue, curated offline guidance, and Tavily search plans.

The static notes are deliberately short, evergreen and hedged. They give the
reader a safe starting point when no live search is available; when a Tavily
key is configured, ``pipeline`` runs the per-type query against the issuing
authority's domain and adds cited "rule notes" on top.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Guide:
    label_en: str
    label_ko: str
    query_en: str
    domains: tuple[str, ...]
    static_en: tuple[str, ...]
    static_ko: tuple[str, ...]


# Types without a guide still get a label; they simply skip the live search.
_LABELS: dict[str, tuple[str, str]] = {
    "immigration_90day_receipt": ("90-day notification receipt (TM.47)", "90일 체류신고 영수증 (ตม.47)"),
    "visa_extension_receipt": ("Visa extension receipt", "비자 연장 영수증"),
    "passport_stamp": ("Passport entry stamp", "여권 입국 도장"),
    "tm30_receipt": ("Residence notification receipt (TM.30)", "체류지 신고 영수증 (ตม.30)"),
    "tm47_form": ("90-day notification form (TM.47)", "90일 체류신고서 (ตม.47)"),
    "electricity_bill": ("Electricity bill (MEA/PEA)", "전기요금 고지서 (MEA/PEA)"),
    "water_bill": ("Water bill (MWA/PWA)", "수도요금 고지서 (MWA/PWA)"),
    "internet_bill": ("Internet / phone bill", "인터넷·휴대폰 고지서"),
    "bank_statement": ("Bank statement / passbook page", "은행 거래내역·통장 사본"),
    "school_invoice": ("School invoice", "학교 학비 고지서"),
    "hospital_bill": ("Hospital bill", "병원 진료비 영수증"),
    "rental_contract": ("Rental contract", "임대차 계약서"),
    "parcel_notice": ("Parcel / customs notice", "우편물·통관 안내문"),
    "work_permit": ("Work permit document", "취업허가 관련 서류"),
    "tax_document": ("Tax document", "세금 관련 서류"),
    "other": ("Other document", "기타 서류"),
    "unreadable": ("Unreadable image", "판독 불가 이미지"),
}

GUIDES: dict[str, Guide] = {
    "immigration_90day_receipt": Guide(
        label_en="90-day notification receipt (TM.47)",
        label_ko="90일 체류신고 영수증 (ตม.47)",
        query_en="Thailand 90-day notification of residence TM.47 next report due window online Immigration Bureau",
        domains=("immigration.go.th", "thaievisa.go.th", "mfa.go.th", "thaigov.go.th"),
        static_en=(
            "This is the receipt for your TM.47 90-day residence notification. The next report is due on the date printed on the slip; the Immigration Bureau's online portal usually accepts a report from 15 days before up to 7 days after that date.",
            "Reports are normally filed online through the Immigration Bureau e-service, by post, or in person at the office that covers your address.",
            "Keep this slip in your passport — carry it with the passport at the airport and at your next extension.",
            "Immigration rules and fees change: confirm on the official Immigration Bureau page before you rely on a date.",
        ),
        static_ko=(
            "ตม.47 90일 체류신고를 마쳤다는 영수증입니다. 다음 신고일은 영수증에 적힌 날짜이며, 이민국 온라인 신고는 보통 그 날짜 기준 15일 전부터 7일 후까지 받습니다.",
            "신고는 이민국 온라인 서비스, 우편, 또는 주소지를 관할하는 이민국 사무소 방문으로 합니다.",
            "공항과 다음 연장 심사 때 보여 달라고 할 수 있으니 여권과 함께 보관하세요.",
            "이민 규정과 수수료는 바뀝니다. 날짜를 확정하기 전에 이민국 공식 페이지에서 확인하세요.",
        ),
    ),
    "visa_extension_receipt": Guide(
        label_en="Visa extension receipt",
        label_ko="비자 연장 영수증",
        query_en="Thailand extension of stay receipt next extension when to apply Immigration Bureau TM.7 fee",
        domains=("immigration.go.th", "thaievisa.go.th", "mfa.go.th"),
        static_en=(
            "This receipt records an extension of stay. Your 'valid until' date is printed on it; many Immigration offices accept a new extension filing in the final days before it expires (often within the last 30 days — confirm with your office).",
            "A typical extension file includes the passport, TM.7 form, a 4×6 cm photo, the fee, and the proof of address and finances the office asked for.",
            "If you plan to leave Thailand and return before the next extension, ask about a re-entry permit so the extension is not lost.",
        ),
        static_ko=(
            "체류 연장을 마쳤다는 영수증입니다. 연장된 '유효기간 만료일'이 적혀 있고, 다음 연장은 보통 만료 전 마지막 며칠 안에(대개 30일 이내) 관할 이민국에 신청합니다 — 사무소에 확인하세요.",
            "연장 준비물은 보통 여권, TM.7 양식, 4×6cm 사진, 수수료, 그리고 사무소가 요구한 주소·재정 증빙입니다.",
            "다음 연장 전에 태국을 나갔다 돌아올 계획이면, 연장이 사라지지 않도록 재입국 허가(Re-entry permit)를 문의하세요.",
        ),
    ),
    "passport_stamp": Guide(
        label_en="Passport entry stamp",
        label_ko="여권 입국 도장",
        query_en="Thailand entry stamp admitted until date 30 days visa exemption extension 90 day report",
        domains=("immigration.go.th", "thaievisa.go.th", "mfa.go.th"),
        static_en=(
            "The stamp shows the date you entered and 'admitted until' — that is your permission-to-stay date, which can differ from any visa's expiry date.",
            "If you stay in Thailand continuously for 90 days, a TM.47 90-day notification is required.",
            "Check the stamp before you leave the counter: a wrong date or a missing stamp is much easier to fix at the airport.",
        ),
        static_ko=(
            "입국 도장에는 입국일과 '체류 허가 만료일(admitted until)'이 찍혀 있습니다. 비자 만료일과 다를 수 있으니 이 날짜가 기준입니다.",
            "태국에 90일 이상 계속 머무르면 ตม.47 90일 체류신고를 해야 합니다.",
            "카운터를 떠나기 전에 도장을 확인하세요. 날짜 오류나 누락은 공항에서 고치기가 훨씬 어렵습니다.",
        ),
    ),
    "tm30_receipt": Guide(
        label_en="Residence notification receipt (TM.30)",
        label_ko="체류지 신고 영수증 (ตม.30)",
        query_en="Thailand TM.30 notification of residence for foreigners landlord tenant 24 hours receipt",
        domains=("immigration.go.th", "thaievisa.go.th", "mfa.go.th"),
        static_en=(
            "TM.30 is the residence notification filed by the landlord, hotel or tenant after a foreigner stays at an address.",
            "Keep the receipt: it is often requested at visa extensions and 90-day reports, and when you move you may need to file again.",
        ),
        static_ko=(
            "ตม.30은 외국인이 주소에 머문 뒤 집주인·호텔·임차인이 제출하는 체류지 신고입니다.",
            "영수증을 보관하세요. 비자 연장과 90일 신고 때 자주 요구되며, 이사하면 다시 신고해야 할 수 있습니다.",
        ),
    ),
    "tm47_form": Guide(
        label_en="90-day notification form (TM.47)",
        label_ko="90일 체류신고서 (ตม.47)",
        query_en="Thailand TM.47 90-day notification form how to file online documents Immigration Bureau",
        domains=("immigration.go.th", "thaievisa.go.th", "mfa.go.th"),
        static_en=(
            "TM.47 is the 90-day notification form. It is normally filed when you have stayed in Thailand continuously for 90 days, and again every 90 days after that.",
            "The online e-service, postal filing and in-person filing each have their own document list — check the page before you go.",
        ),
        static_ko=(
            "ตม.47은 90일 체류신고서입니다. 태국에 90일 이상 계속 체류하면 신고하며, 이후 90일마다 다시 신고합니다.",
            "온라인·우편·방문 접수는 각각 준비물이 다르니 방문 전에 해당 페이지를 확인하세요.",
        ),
    ),
    "electricity_bill": Guide(
        label_en="Electricity bill (MEA/PEA)",
        label_ko="전기요금 고지서 (MEA/PEA)",
        query_en="MEA electricity bill due date late payment fee disconnection payment channels Thailand",
        domains=("mea.or.th", "pea.co.th"),
        static_en=(
            "The bill states the amount and the payment due date. Paying after the due date usually adds a late fee and can eventually lead to disconnection.",
            "Payment is usually possible through the MEA/PEA app, 7-Eleven, the authority's counter, or a Thai bank app — keep the receipt.",
            "If the meter reading looks wrong, contact the number printed on the bill before paying.",
        ),
        static_ko=(
            "고지서에는 청구 금액과 납부 기한이 적혀 있습니다. 기한을 넘기면 보통 연체료가 붙고, 오래 두면 전기가 끊길 수 있습니다.",
            "MEA/PEA 앱, 세븐일레븐, 해당 기관 창구, 태국 은행 앱에서 낼 수 있습니다 — 영수증을 보관하세요.",
            "계량기 숫자가 이상하면 납부 전에 고지서에 적힌 번호로 문의하세요.",
        ),
    ),
    "water_bill": Guide(
        label_en="Water bill (MWA/PWA)",
        label_ko="수도요금 고지서 (MWA/PWA)",
        query_en="MWA water bill due date payment channels late payment Thailand",
        domains=("mwa.co.th", "pwa.co.th"),
        static_en=(
            "The bill states the amount and the payment due date; paying late can add a fee.",
            "Keep the payment slip if you use the bill as proof of address.",
        ),
        static_ko=(
            "고지서에 금액과 납부 기한이 적혀 있고, 늦게 내면 수수료가 붙을 수 있습니다.",
            "주소 증빙으로 쓸 일이 있으니 납부 영수증을 보관하세요.",
        ),
    ),
    "internet_bill": Guide(
        label_en="Internet / phone bill",
        label_ko="인터넷·휴대폰 고지서",
        query_en="Thailand internet or mobile bill payment due date late payment",
        domains=(),
        static_en=(
            "Check the due date and the account number; the due date on the bill is the one that matters, not the statement date.",
        ),
        static_ko=(
            "납부 기한과 가입자 번호를 확인하세요. 기준이 되는 것은 고지서의 납부 기한이지 발행일이 아닙니다.",
        ),
    ),
    "bank_statement": Guide(
        label_en="Bank statement / passbook page",
        label_ko="은행 거래내역·통장 사본",
        query_en="Thailand bank account statement immigration extension proof of funds foreigner",
        domains=(),
        static_en=(
            "Check the period, the ending balance and the account holder's name spelled exactly as in the passport — immigration filings are strict about the name.",
            "If the statement is for an extension or visa file, ask the bank for a signed and stamped copy and a letter if requested.",
        ),
        static_ko=(
            "기간, 기말 잔액, 그리고 여권 표기와 정확히 같은 예금주 이름을 확인하세요. 이민국은 이름 표기에 엄격합니다.",
            "연장이나 비자 서류용이라면 은행에서 서명·직인 있는 사본과 필요 시 확인서를 받으세요.",
        ),
    ),
    "school_invoice": Guide(
        label_en="School invoice",
        label_ko="학교 학비 고지서",
        query_en="international school tuition invoice payment due date receipt Thailand",
        domains=(),
        static_en=(
            "The invoice names the student, the term, the amount and a due date. Pay through the bank account named on the invoice, not one sent by message, and keep the transfer slip.",
            "Ask the school's finance office for a receipt (ใบเสร็จ) — it is often needed for visa or tax paperwork.",
        ),
        static_ko=(
            "고지서에는 학생 이름, 학기, 금액, 납부 기한이 적혀 있습니다. 메시지로 받은 계좌가 아니라 고지서에 적힌 계좌로 내고 이체 영수증을 보관하세요.",
            "비자·세무 서류에 필요할 수 있으니 학교 재무실에서 영수증(ใบเสร็จ)을 받아 두세요.",
        ),
    ),
    "hospital_bill": Guide(
        label_en="Hospital bill",
        label_ko="병원 진료비 영수증",
        query_en="Thailand hospital bill receipt insurance claim reimbursement documents",
        domains=(),
        static_en=(
            "Check the patient name, the dates of service and the itemised amount. If you will claim insurance, ask for the full receipt and medical certificate before leaving.",
        ),
        static_ko=(
            "환자 이름, 진료일, 항목별 금액을 확인하세요. 보험 청구를 할 생각이라면 나가기 전에 영수증 전체와 진단서를 받아 두세요.",
        ),
    ),
    "rental_contract": Guide(
        label_en="Rental contract",
        label_ko="임대차 계약서",
        query_en="Thailand rental contract deposit lease terms TM.30 landlord foreigner",
        domains=(),
        static_en=(
            "Check the parties' names, the rent, the deposit, the start and end dates, the notice period for moving out, and who pays utilities.",
            "Ask the landlord to file the TM.30 residence notification after you move in.",
        ),
        static_ko=(
            "당사자 이름, 월세, 보증금, 시작·종료일, 이사 통보 기간, 공과금 부담 주체를 확인하세요.",
            "입주 후 집주인에게 ตม.30 체류지 신고를 해 달라고 요청하세요.",
        ),
    ),
    "parcel_notice": Guide(
        label_en="Parcel / customs notice",
        label_ko="우편물·통관 안내문",
        query_en="Thailand customs import duty parcel notice Thailand Post pay duty pickup",
        domains=("customs.go.th", "thailandpost.co.th"),
        static_en=(
            "The notice usually names the parcel, the reason it is held (duty or document required) and the deadline. Check the pickup location and the amount before paying.",
        ),
        static_ko=(
            "안내문에는 우편물 번호, 보류 사유(관세 또는 추가 서류)와 처리 기한이 적혀 있습니다. 납부 전에 수령 장소와 금액을 확인하세요.",
        ),
    ),
    "work_permit": Guide(
        label_en="Work permit document",
        label_ko="취업허가 관련 서류",
        query_en="Thailand work permit renewal documents deadline employer foreigner Department of Employment",
        domains=("doe.go.th", "mol.go.th"),
        static_en=(
            "Check the permit's expiry date and the employer named on it; renewals are usually handled through the employer at the Department of Employment.",
        ),
        static_ko=(
            "허가증 만료일과 적힌 고용주를 확인하세요. 갱신은 보통 고용주가 노동부(Department of Employment)에서 처리합니다.",
        ),
    ),
    "tax_document": Guide(
        label_en="Tax document",
        label_ko="세금 관련 서류",
        query_en="Thailand Revenue Department personal income tax filing deadline foreigner",
        domains=("rd.go.th",),
        static_en=(
            "Check the tax year, the amount and any reference number on the notice, and confirm the filing or payment deadline on the Revenue Department page.",
        ),
        static_ko=(
            "과세 연도, 금액, 안내문의 참조 번호를 확인하고, 신고·납부 기한은 국세청(Revenue Department) 페이지에서 확인하세요.",
        ),
    ),
}


def guide_for(doc_type: str | None) -> Guide | None:
    if not doc_type:
        return None
    return GUIDES.get(doc_type)


def label_for(doc_type: str | None, language: str = "en") -> str:
    key = doc_type if doc_type in _LABELS else "other"
    en, ko = _LABELS[key]
    return ko if language == "ko" else en


def is_known_type(doc_type: str | None) -> bool:
    return bool(doc_type) and doc_type in _LABELS and doc_type != "other"
