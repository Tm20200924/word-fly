"""
PDF generators for air tickets, hotel vouchers, and train tickets.
Uses ReportLab with DejaVu fonts for Cyrillic text support.
"""

from __future__ import annotations

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from .fonts import MONO, MONO_B, SANS, SANS_B


def _g(d: dict, k: str) -> str:
    """Safe dict getter with string conversion."""
    return str(d.get(k, "") or "").strip()


def gen_ticket_pdf(ticket: dict, segs: list[dict], path: str) -> None:
    """Generate air ticket PDF (e-ticket itinerary receipt)."""
    cv = canvas.Canvas(path, pagesize=A4)
    W, H = A4

    FS_TITLE = 13
    FS_SUB = 9
    FS_LABEL = 10
    FS_VALUE = 11
    FS_HDR = 9.5
    FS_DATA = 11
    FS_INFO = 9
    FS_TOTAL = 13

    LH = 6.5 * mm
    LM = 15 * mm
    y = H - 20 * mm

    def nl(n: float = 1.0) -> None:
        nonlocal y
        y -= LH * n

    def sv(seg: dict, k: str) -> str:
        return _g(seg, k)

    # ---- Title ----
    title = "ЭЛЕКТРОННЫЙ БИЛЕТ  (МАРШРУТ / КВИТАНЦИЯ ДЛЯ ПАССАЖИРА)"
    cv.setFont(MONO_B, FS_TITLE)
    cv.drawString((W - cv.stringWidth(title, MONO_B, FS_TITLE)) / 2, y, title)
    nl()

    cv.setFont(MONO, FS_SUB)
    sub = "ТА NDC"
    cv.drawString((W - cv.stringWidth(sub, MONO, FS_SUB)) / 2, y, sub)
    nl(2)

    # ---- Agency / Passenger block ----
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "ВИПСЕРВИС / VIPSERVICE")
    cv.drawString(110 * mm, y, "ФАМИЛИЯ:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(135 * mm, y, _g(ticket, "Surname"))
    nl()

    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "МОСКВА, РОССИЯ")
    cv.drawString(110 * mm, y, "ОТПРВ/НАЗН:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(135 * mm, y, _g(ticket, "DEP_ARR"))
    nl(1.6)

    # ---- Issue / Booking block ----
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "ВЫДАН ОТ     :")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(55 * mm, y, _g(ticket, "IssuedOn"))
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(110 * mm, y, "ДАННЫЕ БРОН :")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(142 * mm, y, _g(ticket, "ResData"))
    nl()

    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "НОМЕР БИЛЕТА :")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(55 * mm, y, _g(ticket, "TicketNumber"))
    nl(1.8)

    # ---- Segment table header ----
    COLS = [
        (LM, "ОТ / ДО"),
        (62 * mm, "РЕЙС"),
        (86 * mm, "КЛ"),
        (96 * mm, "ДАТА"),
        (116 * mm, "ОТП."),
        (129 * mm, "ПРБ."),
        (142 * mm, "СТАТУС"),
        (163 * mm, "БАГАЖ"),
    ]

    cv.setFont(MONO_B, FS_HDR)
    for xm, lbl in COLS:
        cv.drawString(xm, y, lbl)
    nl(0.8)

    cv.setLineWidth(0.7)
    cv.line(LM, y, W - LM, y)
    nl(1.5)

    # ---- Segment rows ----
    for i, seg in enumerate(segs):
        if i > 0:
            nl(0.6)
            cv.setLineWidth(0.3)
            cv.setDash(2, 3)
            cv.line(LM, y + LH * 0.3, W - LM, y + LH * 0.3)
            cv.setDash()
            nl(0.4)

        cv.setFont(MONO_B, FS_DATA)
        cv.drawString(COLS[0][0], y, sv(seg, "FromCity"))
        cv.setFont(MONO, FS_DATA)
        cv.drawString(COLS[1][0], y, sv(seg, "Flight"))
        cv.drawString(COLS[2][0], y, sv(seg, "Class"))
        cv.drawString(COLS[3][0], y, sv(seg, "Date"))
        cv.drawString(COLS[4][0], y, sv(seg, "DepTime"))
        cv.drawString(COLS[5][0], y, sv(seg, "ArrTime"))
        cv.setFont(MONO_B, FS_DATA)
        cv.drawString(COLS[6][0], y, sv(seg, "Status"))
        cv.setFont(MONO, FS_DATA)
        cv.drawString(COLS[7][0], y, sv(seg, "Baggage"))
        nl()

        # Airport / terminal detail line
        from_detail = f"{sv(seg, 'FromCode')} {sv(seg, 'FromAirport')}"
        if sv(seg, "FromTerminal"):
            from_detail += f" Терм.{sv(seg, 'FromTerminal')}"
        to_detail = f"{sv(seg, 'ToCode')} {sv(seg, 'ToAirport')}"
        if sv(seg, "ToTerminal"):
            to_detail += f" Терм.{sv(seg, 'ToTerminal')}"

        cv.setFont(MONO, FS_INFO)
        cv.drawString(COLS[0][0], y, f"{from_detail}  →  {to_detail}")
        nl()

    nl(1.5)

    # ---- Total ----
    cv.setFont(MONO_B, FS_TOTAL)
    cv.drawString(LM, y, "ИТОГО СТОИМОСТЬ:")
    cv.drawString(110 * mm, y, f"РУБ {_g(ticket, 'TotalAmount')}")

    cv.save()

def gen_hotel_pdf(hotel: dict, path: str) -> None:
    """Generate hotel voucher PDF."""
    cv = canvas.Canvas(path, pagesize=A4)
    W, H = A4

    FS_TITLE = 14
    FS_LABEL = 10
    FS_VALUE = 11
    FS_HDR = 12
    FS_TOTAL = 13

    LH = 7 * mm
    LM = 15 * mm
    y = H - 20 * mm

    def nl(n: float = 1.0) -> None:
        nonlocal y
        y -= LH * n

    # ---- Title ----
    cv.setFont(MONO_B, FS_TITLE)
    title = "ВАУЧЕР НА ПРОЖИВАНИЕ  (HOTEL VOUCHER)"
    cv.drawString((W - cv.stringWidth(title, MONO_B, FS_TITLE)) / 2, y, title)
    nl(2)

    # ---- Provider ----
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "ВИПСЕРВИС / VIPSERVICE")
    cv.drawString(110 * mm, y, "МОСКВА, РОССИЯ")
    nl(1.5)

    # ---- Confirmation ----
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "НОМЕР ПОДТВЕРЖДЕНИЯ:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(65 * mm, y, _g(hotel, "HotelConfirmation"))
    nl(2)

    # ---- Hotel info ----
    cv.setFont(MONO_B, FS_HDR)
    cv.drawString(LM, y, _g(hotel, "HotelName"))
    nl()
    cv.setFont(MONO, FS_VALUE)
    addr_text = _g(hotel, "City")
    if _g(hotel, "Address"):
        addr_text += f"  |  {_g(hotel, 'Address')}"
    cv.drawString(LM, y, addr_text)
    nl(2)

    # ---- Dates ----
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "ЗАЕЗД:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(35 * mm, y, _g(hotel, "Arrival"))
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(80 * mm, y, "ВЫЕЗД:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(100 * mm, y, _g(hotel, "Departure"))
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(145 * mm, y, "НОЧЕЙ:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(165 * mm, y, _g(hotel, "Nights"))
    nl(1.5)

    # ---- Room & meal ----
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "НОМЕР:")
    cv.setFont(MONO, FS_VALUE)
    cv.drawString(35 * mm, y, _g(hotel, "Room1"))
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(110 * mm, y, "ПИТАНИЕ:")
    cv.setFont(MONO, FS_VALUE)
    cv.drawString(140 * mm, y, _g(hotel, "Meal"))
    nl()

    # ---- Check-in/out times ----
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "ВРЕМЯ ЗАЕЗДА:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(50 * mm, y, _g(hotel, "CheckIn"))
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(110 * mm, y, "ВРЕМЯ ВЫЕЗДА:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(160 * mm, y, _g(hotel, "CheckOut"))
    nl(2)

    # ---- Guests ----
    cv.setFont(MONO_B, FS_HDR)
    cv.drawString(LM, y, "ГОСТИ:")
    nl()
    cv.setFont(MONO, FS_VALUE)
    cv.drawString(LM, y, _g(hotel, "Guests"))
    nl(3)

    # ---- Total ----
    cv.line(LM, y, W - LM, y)
    nl()
    cv.setFont(MONO_B, FS_TOTAL)
    cv.drawString(LM, y, "ИТОГО СТОИМОСТЬ:")
    cv.drawString(110 * mm, y, f"РУБ {_g(hotel, 'TotalAmount')}")

    cv.save()

def gen_train_pdf(train: dict, path: str) -> None:
    """Generate train ticket PDF."""
    cv = canvas.Canvas(path, pagesize=A4)
    W, H = A4

    FS_TITLE = 14
    FS_LABEL = 10
    FS_VALUE = 11
    FS_HDR = 12
    FS_TOTAL = 13

    LH = 7 * mm
    LM = 15 * mm
    y = H - 20 * mm

    def nl(n: float = 1.0) -> None:
        nonlocal y
        y -= LH * n

    # ---- Title ----
    cv.setFont(MONO_B, FS_TITLE)
    title = "ЖЕЛЕЗНОДОРОЖНЫЙ БИЛЕТ  (RAILWAY TICKET)"
    cv.drawString((W - cv.stringWidth(title, MONO_B, FS_TITLE)) / 2, y, title)
    nl(2)

    # ---- Provider ----
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "ВИПСЕРВИС / VIPSERVICE")
    cv.drawString(110 * mm, y, "МОСКВА, РОССИЯ")
    nl(1.5)

    # ---- Ticket number ----
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "НОМЕР БИЛЕТА:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(60 * mm, y, _g(train, "TicketNumber"))
    nl(2)

    # ---- Passenger ----
    cv.setFont(MONO_B, FS_HDR)
    cv.drawString(LM, y, "ПАССАЖИР:")
    nl()
    cv.setFont(MONO, FS_VALUE)
    cv.drawString(LM, y, _g(train, "Passenger"))
    nl(2)

    # ---- Route ----
    cv.setFont(MONO_B, FS_HDR)
    cv.drawString(LM, y, "МАРШРУТ:")
    nl()
    cv.setFont(MONO, FS_VALUE)
    cv.drawString(LM, y, f"{_g(train, 'FromStation')}  ->  {_g(train, 'ToStation')}")
    nl(1.5)

    # ---- Train info row ----
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "ПОЕЗД:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(35 * mm, y, _g(train, "TrainNum"))
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(75 * mm, y, "ДАТА:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(95 * mm, y, _g(train, "Date"))
    nl()

    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "ВАГОН:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(35 * mm, y, _g(train, "Wagon"))
    if _g(train, "WagonType"):
        cv.drawString(48 * mm, y, f"({_g(train, 'WagonType')})")
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(75 * mm, y, "МЕСТО:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(95 * mm, y, _g(train, "Seat"))
    if _g(train, "SeatInfo"):
        cv.drawString(108 * mm, y, f"({_g(train, 'SeatInfo')})")
    nl(1.5)

    # ---- Times ----
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "ОТПРАВЛЕНИЕ:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(50 * mm, y, _g(train, "DepTime"))
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(80 * mm, y, "ПРИБЫТИЕ:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(110 * mm, y, _g(train, "ArrTime"))
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(140 * mm, y, "В ПУТИ:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(160 * mm, y, _g(train, "Duration"))
    nl(2)

    # ---- Tariff ----
    cv.setFont(MONO, FS_LABEL)
    cv.drawString(LM, y, "ТАРИФ:")
    cv.setFont(MONO_B, FS_VALUE)
    cv.drawString(40 * mm, y, _g(train, "Tariff"))
    nl(3)

    # ---- Total ----
    cv.line(LM, y, W - LM, y)
    nl()
    cv.setFont(MONO_B, FS_TOTAL)
    cv.drawString(LM, y, "ИТОГО СТОИМОСТЬ:")
    cv.drawString(110 * mm, y, f"РУБ {_g(train, 'TotalAmount')}")

    cv.save()
