"""Generate a small synthetic accounts-payable intake batch."""
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent


def money(cents):
    return f"${cents // 100:,}.{cents % 100:02d}"


def fields(vendor, invoice, subtotal, tax, total):
    return (
        "INVOICE",
        f"Vendor: {vendor}",
        f"Invoice ID: {invoice}",
        f"Subtotal: {money(subtotal)}",
        f"Tax: {money(tax)}",
        f"Total: {money(total)}",
    )


def native(canvas, lines):
    for index, line in enumerate(lines):
        canvas.setFont("Helvetica-Bold" if index == 0 else "Helvetica", 24 if index == 0 else 15)
        canvas.drawString(52, 715 - 39 * index, line)


def raster(canvas, lines, image_path):
    # Rasterized invoice body embedded as an image, with no hidden text layer.
    image = Image.new("RGB", (1270, 1380), "#f9f8f5")
    draw = ImageDraw.Draw(image)
    draw.rectangle((45, 55, 1220, 1320), fill="white", outline="#aaa69d", width=3)
    for index, line in enumerate(lines):
        font = ImageFont.load_default(size=60 if index == 0 else 43)
        draw.text((87, 104 + 115 * index), line, font=font, fill="#242e35")
    image.save(image_path)
    canvas.drawImage(str(image_path), 38, 155, width=520, height=565)


def main():
    output = HERE / "fixtures"
    output.mkdir(exist_ok=True)
    duplicate = fields("Birch Courier", "BC-5016", 7275, 582, 7857)
    documents = (
        ("01-digital", "native", fields("Alder Supply", "AL-1042", 120000, 9600, 129600)),
        ("02-scan", "scan", fields("Harbor Print", "HP-2047", 8750, 700, 9450)),
        ("03-hybrid", "hybrid", fields("Cedar Office", "CO-3071", 250000, 20000, 270000)),
        ("04-mismatch", "native", fields("Beacon Parts", "BP-4072", 37500, 3000, 40499)),
        ("05-duplicate-digital", "native", duplicate),
        ("06-duplicate-scan", "scan", duplicate),
        ("07-cover-and-invoice", "cover", fields("North Lamp", "AL-1042", 42200, 3376, 45576)),
        ("08-incomplete-scan", "scan", (
            "INVOICE", "Department Copy", "Invoice ID: XX-9603", "Total: $92.56",
        )),
    )
    with TemporaryDirectory() as work:
        image_path = Path(work) / "body.png"
        for name, kind, lines in documents:
            canvas = Canvas(str(output / f"{name}.pdf"), pagesize=letter, invariant=1)
            if kind == "cover":
                native(canvas, ("Internal routing slip", "Operations intake batch"))
                canvas.showPage()
            if kind in {"native", "cover"}:
                native(canvas, lines)
            else:
                raster(canvas, lines, image_path)
            if kind == "hybrid":
                canvas.setFont("Helvetica", 11)
                canvas.drawString(52, 48, "Mailbox routing footer: Accounts Payable / Inbox 3")
            canvas.save()


if __name__ == "__main__":
    main()
