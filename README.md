# Word Fly - Travel Document PDF Generator

Generates professionally formatted PDF documents from an Excel file
containing travel expense descriptions (Russian language):

- Air tickets - e-ticket itinerary receipts
- Hotels - accommodation vouchers
- Train tickets - railway tickets

## Installation

```bash
git clone https://github.com/tangzhangpro/word-fly.git
cd word-fly
pip install -r requirements.txt
```

DejaVu fonts (for Cyrillic text) are downloaded automatically on first run.

## Usage

1. Place your Excel file `data.xlsx` in the project root.
   - Column A - description (text with ticket/hotel/train details)
   - Column B - amount (RUB)

2. Run:

```bash
python src/main.py
```

Or specify custom paths:

```bash
python src/main.py path/to/data.xlsx path/to/output/
```

Generated PDFs are saved to the `output_pdfs/` folder.

## Project Structure

```
word-fly/
  src/
    main.py         - Entry point, run logic
    parsers.py      - Regex text parsing for ticket/hotel/train
    generators.py   - PDF generation (ReportLab)
    fonts.py        - Auto-download and register DejaVu fonts
  requirements.txt
  README.md
```

## Dependencies

- **pandas** - Excel reading
- **reportlab** - PDF generation
- **openpyxl** - .xlsx support for pandas

## License

MIT
