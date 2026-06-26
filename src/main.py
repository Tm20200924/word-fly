"""
Main entry point: reads Excel, detects document type per row,
and generates corresponding PDF (air ticket / hotel / train).

Usage:
    python src/main.py                         # uses data.xlsx in project root
    python src/main.py mydata.xlsx out/        # custom paths
"""

from __future__ import annotations

import os
import re
import sys
import traceback

import pandas as pd

from .fonts import setup_fonts
from .parsers import detect_type, parse_ticket, parse_hotel, parse_train
from .generators import gen_ticket_pdf, gen_hotel_pdf, gen_train_pdf


def run(excel: str = "data.xlsx", out_dir: str = "output_pdfs") -> None:
    """Read Excel and generate PDF for each recognized row."""
    setup_fonts()

    print(f"\n{'=' * 55}")
    print(f"  WORD FLY - Travel Document Generator")
    print(f"  Input : {excel}")
    print(f"  Output: {out_dir}")
    print(f"{'=' * 55}")

    try:
        df = pd.read_excel(excel, header=0, dtype=str).fillna("")
    except Exception as exc:
        print(f"  Error reading file: {exc}")
        return

    col_desc = df.columns[0]
    col_amt = df.columns[1] if len(df.columns) > 1 else None
    print(f"  Description col: [{col_desc}]   Amount col: [{col_amt}]   Rows: {len(df)}")
    print()

    os.makedirs(out_dir, exist_ok=True)
    ok_t = ok_h = ok_r = errors = skipped_empty = skipped_unknown = 0

    for idx, row_data in df.iterrows():
        text = str(row_data[col_desc]).strip()
        amount = str(row_data[col_amt]).strip() if col_amt else "0"
        row_n = idx + 2  # +2: row 1 = header, idx is 0-based

        if not text or text.lower() in ("description", "описание", "nan", ""):
            skipped_empty += 1
            continue

        doc_type = detect_type(text)

        if doc_type == "ticket":
            try:
                t, segs = parse_ticket(text, amount)
                sid = re.sub(r"[^\w\-]", "_", t["TicketNumber"]).strip("_") or f"row{row_n}"
                path = os.path.join(out_dir, f"ticket_{sid}.pdf")
                gen_ticket_pdf(t, segs, path)
                print(f"  [ticket] row {row_n:>3} | {t['Surname']:<20} | {t['DEP_ARR']:<10} | {amount} RUB")
                ok_t += 1
            except Exception as exc:
                traceback.print_exc()
                print(f"  [ERROR]  row {row_n:>3} ticket: {exc}")
                errors += 1

        elif doc_type == "hotel":
            try:
                h = parse_hotel(text, amount)
                sid = re.sub(r"[^\w\-]", "_", h["HotelConfirmation"]).strip("_") or f"row{row_n}"
                path = os.path.join(out_dir, f"hotel_{sid}.pdf")
                gen_hotel_pdf(h, path)
                print(f"  [hotel]  row {row_n:>3} | {h['Guests']:<20} | {h['HotelName']:<30} | {amount} RUB")
                ok_h += 1
            except Exception as exc:
                traceback.print_exc()
                print(f"  [ERROR]  row {row_n:>3} hotel: {exc}")
                errors += 1

        elif doc_type == "train":
            try:
                tr = parse_train(text, amount)
                sid = re.sub(r"\s+", "_", tr["TicketNumber"].strip()) or f"row{row_n}"
                path = os.path.join(out_dir, f"train_{sid}.pdf")
                gen_train_pdf(tr, path)
                print(f"  [train]  row {row_n:>3} | {tr['Passenger']:<20} | {tr['FromStation']} -> {tr['ToStation']} | {amount} RUB")
                ok_r += 1
            except Exception as exc:
                traceback.print_exc()
                print(f"  [ERROR]  row {row_n:>3} train: {exc}")
                errors += 1

        else:
            snippet = text[:80].replace("\n", " ")
            print(f"  [skip]   row {row_n:>3} unknown type: {snippet}")
            skipped_unknown += 1

    print(f"\n{'=' * 55}")
    print(f"  Air tickets    : {ok_t}")
    print(f"  Hotels         : {ok_h}")
    print(f"  Train tickets  : {ok_r}")
    print(f"  Errors         : {errors}")
    print(f"  Skipped unknown: {skipped_unknown}")
    print(f"  Skipped empty  : {skipped_empty}")
    print(f"  Total PDFs     : {ok_t + ok_h + ok_r} / {len(df) - skipped_empty} rows")
    print(f"  Output folder  : {os.path.abspath(out_dir)}")
    print()


def main():
    """CLI entry point."""
    excel_path = sys.argv[1] if len(sys.argv) > 1 else "data.xlsx"
    out_path = sys.argv[2] if len(sys.argv) > 2 else "output_pdfs"
    run(excel_path, out_path)


if __name__ == "__main__":
    main()
