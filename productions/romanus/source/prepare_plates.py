"""Develop compact production plates from the locally retained originals."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT / "media"
ORIGINALS = MEDIA / "originals"
SHEETS = {
    "a": ("street", "shrine", "wall", "book"),
    "b": ("witness", "confession", "arrest", "prison"),
    "c": ("offering", "grip", "timbers", "memory"),
}


def save(plate, name):
    plate.convert("RGB").save(MEDIA / f"{name}.webp", quality=93, method=6)


def main():
    for sheet, names in SHEETS.items():
        with Image.open(ORIGINALS / f"plates-{sheet}.png") as sheet_image:
            w, h = sheet_image.width // 2, sheet_image.height // 2
            for index, name in enumerate(names):
                x, y = w * (index % 2), h * (index // 2)
                individual = ORIGINALS / f"{name}.png"
                if individual.is_file():
                    with Image.open(individual) as plate:
                        save(plate, name)
                else:
                    save(sheet_image.crop((x + 3, y + 3, x + w - 3, y + h - 3)), name)
    for name in ("pyre", "lamp"):
        with Image.open(ORIGINALS / f"{name}.png") as plate:
            save(plate, name)

    with Image.open(ORIGINALS / "character.png") as reference:
        reference.thumbnail((1440, 920), Image.Resampling.LANCZOS)
        sheet = Image.new("RGB", (reference.width, reference.height + 76), "#211912")
        sheet.paste(reference)
        draw = ImageDraw.Draw(sheet)
        font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 23)
        draw.text((23, reference.height + 8), "ROMANUS OF ANTIOCH  /  CHARACTER REFERENCE", "#f4e5d1", font)
        draw.text((23, reference.height + 42), "Interpretive likeness · flax tunic, madder wool mantle, leather sandals", "#cfbfaa", font)
        sheet.save(ROOT / "Character-Reference.jpg", quality=94, subsampling=0)


if __name__ == "__main__":
    main()
