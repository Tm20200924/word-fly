"""
Text parsers: detect document type and extract structured data via regex.
Supports Russian-language descriptions of air tickets, hotels, and train tickets.
"""

from __future__ import annotations

import re

# Month numbers to IATA format
_MON: dict[str, str] = {
    "01": "JAN", "02": "FEB", "03": "MAR", "04": "APR",
    "05": "MAY", "06": "JUN", "07": "JUL", "08": "AUG",
    "09": "SEP", "10": "OCT", "11": "NOV", "12": "DEC",
}

# IATA code -> Russian city name
CITY_RU: dict[str, str] = {
    "OVB": "НОВОСИБИРСК",
    "IKT": "ИРКУТСК",
    "BTK": "БРАТСК",
    "SVO": "МОСКВА",
    "DME": "МОСКВА",
    "VKO": "МОСКВА",
    "ZIA": "МОСКВА",
    "LED": "САНКТ-ПЕТЕРБУРГ",
    "AER": "СОЧИ",
    "KJA": "КРАСНОЯРСК",
    "SVX": "ЕКАТЕРИНБУРГ",
    "KZN": "КАЗАНЬ",
    "UFA": "УФА",
    "ROV": "РОСТОВ-НА-ДОНУ",
    "KUF": "САМАРА",
    "GOJ": "НИЖНИЙ НОВГОРОД",
    "CEK": "ЧЕЛЯБИНСК",
    "OMS": "ОМСК",
    "PEE": "ПЕРМЬ",
    "VOZ": "ВОРОНЕЖ",
    "TJM": "ТЮМЕНЬ",
    "VVO": "ВЛАДИВОСТОК",
    "KHV": "ХАБАРОВСК",
    "BQS": "БЛАГОВЕЩЕНСК",
    "PKC": "ПЕТРОПАВЛОВСК-КАМ.",
    "UUS": "ЮЖНО-САХАЛИНСК",
    "NOZ": "НОВОКУЗНЕЦК",
    "HTA": "ЧИТА",
    "NJC": "НИЖНЕВАРТОВСК",
    "SGC": "СУРГУТ",
    "MMK": "МУРМАНСК",
    "ARH": "АРХАНГЕЛЬСК",
    "KGD": "КАЛИНИНГРАД",
    "STW": "СТАВРОПОЛЬ",
    "MRV": "МИНЕРАЛЬНЫЕ ВОДЫ",
    "NAL": "НАЛЬЧИК",
    "GRV": "ГРОЗНЫЙ",
    "MCX": "МАХАЧКАЛА",
    "ASF": "АСТРАХАНЬ",
    "VOG": "ВОЛГОГРАД",
    "KEJ": "КЕМЕРОВО",
}


def to_iata(s: str) -> str:
    """Convert '20.01.2026' -> '20JAN'."""
    m = re.match(r"(\d{1,2})\.(\d{2})\.(\d{2,4})", str(s).strip())
    if m:
        return f"{int(m.group(1)):02d}{_MON.get(m.group(2), m.group(2))}"
    return str(s).strip()


def rex(text: str, pat: str, default: str = "") -> str:
    """Return first capture group or default."""
    m = re.search(pat, text, re.IGNORECASE | re.DOTALL)
    return m.group(1).strip() if m else default


def norm(text: str) -> str:
    """Normalize all Unicode dash/hyphen variants to standard '-'."""
    return re.sub(r"[\u2010\u2011\u2012\u2013\u2014\u2015\u2212\u2013\u2014]", "-", text)


def pick(lst: list, i: int, fallback: str = "") -> str:
    """Safe list access: lst[i] or last element if out of range."""
    if not lst:
        return fallback
    return lst[i] if i < len(lst) else lst[-1]


def fmt_amount(s: str) -> str:
    """Format amount with thousand separators: '1234567' -> '1 234 567'."""
    s = str(s).strip()
    try:
        val = float(re.sub(r"[^\d.,]", "", s).replace(",", "."))
        return f"{val:,.0f}".replace(",", "\u00a0")
    except ValueError:
        return s


# ============================================================================
#  TYPE DETECTION
# ============================================================================

def detect_type(text: str) -> str:
    """Determine document type: 'ticket' | 'hotel' | 'train' | 'unknown'."""
    t = text.lower()
    if any(k in t for k in [
        "авиабилет", "авиа билет", "авиа-билет",
        "электронный билет", "eticket", "e-ticket",
    ]):
        return "ticket"
    if any(k in t for k in [
        "бронирование", "гостиниц", "отель",
        "ваучер", "voucher", "проживание",
    ]):
        return "hotel"
    if any(k in t for k in [
        "железнодорожный билет", "жд билет", "ж/д билет",
        "ж.д. билет", "поезд №", "вагон",
    ]):
        return "train"
    return "unknown"


# ============================================================================
#  TICKET PARSING (AIR)
# ============================================================================

def parse_city(s: str) -> dict:
    """Parse city token like 'Novosibirsk (OVB)' or 'Moscow (SVO, Terminal D)'.
    Looks up Russian name from CITY_RU if IATA code is known."""
    s = s.strip()
    m = re.match(r"(.+?)\s*\(\s*([A-Za-z]{3})\s*(?:,\s*(.*?))?\s*\)\s*$", s)
    if not m:
        return {"city": s.upper(), "code": "", "terminal": "", "airport": ""}
    city_raw, code = m.group(1).strip(), m.group(2).upper()
    extra = (m.group(3) or "").strip()
    terminal = ""
    airport = ""
    if extra:
        tm = re.match(r"терминал\s*(\S+)", extra, re.IGNORECASE)
        if tm:
            terminal = tm.group(1)
        else:
            airport = extra
    city = CITY_RU.get(code, city_raw.upper())
    return {"city": city, "code": code, "terminal": terminal, "airport": airport}

def extract_classes(text: str) -> list[str]:
    """Extract booking class codes from text."""
    m = re.search(
        r"экономическ\w+\s*\(([A-Z][A-Z0-9]*(?:\s*/\s*[A-Z][A-Z0-9]*)*)\)",
        text, re.IGNORECASE,
    )
    if m:
        return [c.strip()[0] for c in m.group(1).split("/") if c.strip()]
    sec = rex(
        text,
        r"класс\s*(?:обслуживания)?\s*:\s*(.+?)"
        r"(?=,\s*(?:рейс|без\s*багажа|багаж|время)|$)",
    )
    if sec:
        res = []
        if re.search(r"бизнес", sec, re.IGNORECASE):
            res.append("C")
        if re.search(r"эконом", sec, re.IGNORECASE):
            res.append("Y")
        if res:
            return res
    if re.search(r"бизнес.класс", text, re.IGNORECASE):
        return ["C"]
    return ["Y"]


def parse_ticket(raw: str, amount) -> tuple[dict, list[dict]]:
    """Parse air ticket text. Returns (ticket_dict, segments_list)."""
    text = norm(raw)

    # Ticket number
    m_num = re.search(
        r"авиабилет\s*[№N#]\s*([\d][\d\s\-]*?)(?=,\s*[А-ЯЁA-Zа-яёa-z])",
        text, re.IGNORECASE,
    )
    ticket_num = m_num.group(1).strip() if m_num else ""

    # Passenger
    m_pas = re.search(
        r"авиабилет\s*[№N#]\s*[\d][\d\s\-]*?,\s*(.+?)(?=,\s*маршрут)",
        text, re.IGNORECASE,
    )
    passenger = m_pas.group(1).strip() if m_pas else ""

    route_str = rex(text, r"маршрут:\s*(.+?)(?=,\s*дат[аы])")
    dates_raw = rex(text, r"дат[аы]\s+вылета\s+(.+?)(?=,\s*класс)")
    dates = [to_iata(d) for d in re.findall(r"\d{1,2}\.\d{2}\.\d{2,4}", dates_raw)]
    classes = extract_classes(text)

    flights_raw = rex(
        text,
        r"рейс[ы]?\s+(.+?)(?=,\s*(?:без\s*багажа|багаж[а]?\s*:|время\s+перелёт|перевозчик))",
    )
    flights_clean = re.sub(r"\bрейс\s+", "", flights_raw, flags=re.IGNORECASE)
    flights = [f.strip() for f in re.split(r"\s*/\s*|\s+и\s+", flights_clean) if f.strip()]

    time_raw = rex(
        text,
        r"время\s+перелёт\w*\s+(.+?)(?=,\s*(?:багаж|перевозчик)|\.\s*$)",
    )
    dep_times: list[str] = []
    arr_times: list[str] = []
    for pt in re.split(r"\s+и\s+", time_raw):
        tm = re.match(r"(\d{1,2}:\d{2})\s*[-]\s*(\d{1,2}:\d{2})", pt.strip())
        if tm:
            dep_times.append(tm.group(1))
            arr_times.append(tm.group(2))

    # Baggage
    bg = re.search(
        r"багаж[а]?:\s*(.+?)(?=,\s*(?:перевозчик|время)|\.\s*$)",
        text, re.IGNORECASE,
    )
    if bg:
        baggage = bg.group(1).strip()
    elif re.search(r"без\s+багажа", text, re.IGNORECASE):
        baggage = "NO BAG"
    else:
        baggage = ""

    carrier = rex(text, r"перевозчик:\s*(.+?)(?=,\s*(?:д[оo]?к|dok)|\.\s*$)")
    doc = rex(text, r"(?:д[оo]?к|dok)[.:\s]+([A-Z0-9]{4,10})", "N/A")

    city_parts = [p.strip() for p in re.split(r"\s*-\s*", route_str) if p.strip()]
    cities = [parse_city(p) for p in city_parts]
    n_seg = max(len(cities) - 1, 1)

    pn = passenger.strip().upper().split()
    surname_fmt = f"{pn[0]}/{' '.join(pn[1:])}" if len(pn) >= 2 else passenger.upper()
    dep_arr = f"{cities[0]['code']}-{cities[-1]['code']}" if len(cities) >= 2 else ""

    ticket = {
        "TicketNumber": ticket_num,
        "Surname": surname_fmt,
        "DEP_ARR": dep_arr,
        "IssuedOn": carrier.upper(),
        "ResData": doc,
        "TotalAmount": fmt_amount(str(amount)),
    }

    segments = []
    for i in range(n_seg):
        fr = cities[i] if i < len(cities) else cities[-1]
        to = cities[i + 1] if i + 1 < len(cities) else cities[-1]
        segments.append({
            "FromCity": fr["city"],
            "FromCode": fr["code"],
            "FromAirport": fr["airport"],
            "FromTerminal": fr["terminal"],
            "ToCity": to["city"],
            "ToCode": to["code"],
            "ToAirport": to["airport"],
            "ToTerminal": to["terminal"],
            "Flight": pick(flights, i),
            "Class": pick(classes, i),
            "Date": pick(dates, i) if dates else "",
            "DepTime": pick(dep_times, i) if dep_times else "",
            "ArrTime": pick(arr_times, i) if arr_times else "",
            "Status": "OK",
            "Baggage": baggage,
        })

    return ticket, segments

# ============================================================================
#  HOTEL PARSING
# ============================================================================

def parse_hotel(raw: str, amount) -> dict:
    """Parse hotel booking text."""
    text = norm(raw)

    conf = rex(text, r"подтверждения\s*[№N#]\s*(\w+)")
    guest = rex(
        text,
        r"(?:заказчик|клиент|постоян?лец|гость)\s*[№N#]\s*\d+,\s*(.+?)(?=,\s*проживание)",
    )
    loc = rex(text, r"проживание:\s*(.+?)(?=,\s*дат)")

    dm = re.search(r"(\d{2}\.\d{2}\.\d{4})\s*[-]\s*(\d{2}\.\d{2}\.\d{4})", text)
    arrival = dm.group(1) if dm else ""
    departure = dm.group(2) if dm else ""

    nights = rex(text, r"\((\d+)\s*ноч")
    room = rex(text, r"тип\s+(?:номера|размещения):\s*(.+?)(?=,\s*питание)")
    meal = rex(text, r"питание:\s*(.+?)(?=,\s*время\s+заезда)")
    checkin = rex(text, r"время\s+заезда\s+(\d{1,2}:\d{2})")
    chkout = rex(text, r"время\s+вы[её]?зда\s+(\d{1,2}:\d{2})")
    address = rex(text, r"адрес:\s*(.+?)(?:\.?\s*$)")

    loc_c = re.sub(r'[«»"''„"ʼ]', "", loc).strip()
    hm = re.match(r"гостиниц[аы]\s+(.+?)(?:\s*\((.+?)\))?\s*$", loc_c, re.IGNORECASE)
    if hm:
        hotel_name = hm.group(1).strip()
        city_extra = (hm.group(2) or "").strip()
    else:
        cm = re.match(r"(.+?)\s*\(([^)]+)\)\s*$", loc_c)
        if cm:
            hotel_name = cm.group(1).strip()
            city_extra = cm.group(2).strip()
        else:
            hotel_name = loc_c
            city_extra = ""

    city = city_extra.split(",")[0].strip()

    return {
        "HotelConfirmation": conf or "N/A",
        "HotelName": hotel_name or loc_c,
        "City": city,
        "Address": address,
        "Arrival": arrival,
        "Departure": departure,
        "Nights": nights,
        "CheckIn": checkin,
        "CheckOut": chkout,
        "Room1": room,
        "Meal": meal,
        "Guests": guest.upper(),
        "TotalAmount": fmt_amount(str(amount)),
    }


# ============================================================================
#  TRAIN TICKET PARSING
# ============================================================================

def parse_train(raw: str, amount) -> dict:
    """Parse train ticket text."""
    text = norm(raw)

    ticket_num = rex(text, r"билет\s*[№N#]\s*([\d][\d\s]*?)(?=,\s*[А-ЯЁA-Z])")
    passenger = rex(text, r"билет\s*[№N#]\s*[\d][\d\s]*?,\s*(.+?)(?=,\s*маршрут)")
    route_str = rex(text, r"маршрут:\s*(.+?)(?=,\s*дата\s+поездки)")
    date_raw = rex(text, r"дата\s+поездки\s+(\d{2}\.\d{2}\.\d{4})")
    train_num = rex(text, r"поезд\s*[№N#]\s*([\d]+(?:\s*«[^»]+»)?)")
    wagon = rex(text, r"вагон\s+(\d+)")
    wagon_type = rex(text, r"вагон\s+\d+\s*\(([^)]+)\)")
    seat = rex(text, r"место\s+(\d+)")
    seat_info = rex(text, r"место\s+\d+\s*\(([^)]+)\)")
    dep_time = rex(text, r"время\s+отправления\s+(\d{1,2}:\d{2})")
    arr_time = rex(text, r"время\s+прибытия\s+(\d{1,2}:\d{2})")
    duration = rex(text, r"время\s+в\s+пути\s+(.+?)(?=,\s*тариф|\.?\s*$)")
    tariff = rex(text, r"тариф\w*\s*[«\"]([^»\"]+)[»\"]")

    parts = re.split(r"\s*-\s*", route_str)
    from_st = parts[0].strip() if len(parts) > 0 else ""
    to_st = parts[1].strip() if len(parts) > 1 else ""

    pn = passenger.strip().upper().split()
    pax_fmt = f"{pn[0]}/{' '.join(pn[1:])} MR" if len(pn) >= 2 else passenger.upper()

    return {
        "TicketNumber": ticket_num.strip(),
        "Passenger": pax_fmt,
        "FromStation": from_st,
        "ToStation": to_st,
        "Date": date_raw,
        "TrainNum": train_num.strip(),
        "Wagon": wagon,
        "WagonType": wagon_type,
        "Seat": seat,
        "SeatInfo": seat_info,
        "DepTime": dep_time,
        "ArrTime": arr_time,
        "Duration": duration,
        "Tariff": tariff,
        "TotalAmount": fmt_amount(str(amount)),
    }
