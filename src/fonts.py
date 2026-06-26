"""
Font management: auto-download and register DejaVu fonts for Cyrillic support.
"""

import os
import urllib.request
import zipfile
import shutil

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

MONO = "Courier"
MONO_B = "Courier-Bold"
SANS = "Helvetica"
SANS_B = "Helvetica-Bold"


def setup_fonts() -> None:
    """
    Forces registration of DejaVu fonts from the script directory.
    Downloads them automatically if missing.
    """
    global MONO, MONO_B, SANS, SANS_B

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    font_dir = os.path.join(os.path.dirname(BASE_DIR), "resources")

    req_fonts = [
        "DejaVuSans.ttf",
        "DejaVuSans-Bold.ttf",
        "DejaVuSansMono.ttf",
        "DejaVuSansMono-Bold.ttf",
    ]

    # 1. Download fonts if not present
    if not all(os.path.exists(os.path.join(font_dir, f)) for f in req_fonts):
        os.makedirs(font_dir, exist_ok=True)
        print("Downloading DejaVu fonts...")
        try:
            url = "https://github.com/dejavu-fonts/dejavu-fonts/releases/download/version_2_37/dejavu-fonts-ttf-2.37.zip"
            zip_path = os.path.join(font_dir, "fonts_temp.zip")
            urllib.request.urlretrieve(url, zip_path)
            with zipfile.ZipFile(zip_path) as z:
                for f in z.namelist():
                    for target in req_fonts:
                        if f.endswith(target):
                            with z.open(f) as source, open(
                                os.path.join(font_dir, target), "wb"
                            ) as t:
                                shutil.copyfileobj(source, t)
            os.remove(zip_path)
            print("Fonts downloaded successfully.")
        except Exception as e:
            print(f"Font download failed: {e}")

    # 2. Register fonts
    try:
        pdfmetrics.registerFont(
            TTFont("DVM", os.path.join(font_dir, "DejaVuSansMono.ttf"))
        )
        pdfmetrics.registerFont(
            TTFont("DVMB", os.path.join(font_dir, "DejaVuSansMono-Bold.ttf"))
        )
        MONO, MONO_B = "DVM", "DVMB"

        pdfmetrics.registerFont(
            TTFont("DVS", os.path.join(font_dir, "DejaVuSans.ttf"))
        )
        pdfmetrics.registerFont(
            TTFont("DVSB", os.path.join(font_dir, "DejaVuSans-Bold.ttf"))
        )
        SANS, SANS_B = "DVS", "DVSB"

        print("DejaVu fonts registered (Cyrillic support enabled)")
    except Exception as e:
        print(f"Font registration warning: {e}")
