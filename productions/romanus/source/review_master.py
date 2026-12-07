"""Sample the native encoded master at phone scale and preserve the action order."""

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from render import FPS, MASTER, ROOT, WORK, load_edit


def sheet(groups, folder, target, tile):
    width, height = tile
    count = max(len(items) for _, items in groups)
    canvas = Image.new("RGB", (count*(width+5), len(groups)*(height+26)), "#1a1817")
    draw = ImageDraw.Draw(canvas)
    for row, (label, items) in enumerate(groups):
        for col, frame in enumerate(items):
            x, y = col * (width+5), row * (height+26)
            with Image.open(folder / f"frame-{frame:04}.jpg") as image:
                canvas.paste(image.resize(tile, Image.Resampling.LANCZOS), (x,y))
            draw.text((x+3,y+height+5), f"{label}  {frame}", fill="#eee0ce")
    canvas.save(target, quality=88, optimize=True)


def main():
    _, groups, _, shots = load_edit()
    shot_by_id = {item["id"]: item for item in shots}
    cue_time = {item["id"]: item["in"] for item in groups}
    panels = []
    for index in range(0, len(shots), 5):
        for part in (.14, .50, .86):
            panels.append((f"{index//5+1}.{part:.2f}", [
                shot["start"] + round((shot["end"]-shot["start"]-1)*part)
                for shot in shots[index:index+5]
            ]))

    relative = {
        "02-timbers": (0, 9, 18, 29, 41),
        "05-offering": (2, 10, 20, 29, 41),
        "07-confession": (0, 5, 13, 25, 41),
        "08-arrest": (1, 5, 13, 25, 40),
        "11-lamp": (6, 18, 25, 30, 49),
        "13-syriac": (1, 6, 12, 17, 23),
    }
    action = [(name, [shot_by_id[name]["start"]+offset for offset in offsets])
              for name, offsets in relative.items()]
    cell = round(cue_time["17"] * FPS)
    action.append(("14-gate", [cell+delta for delta in (-3, 8, 18, 29, 42)]))
    all_frames = sorted({0, *(n for _, items in panels+action for n in items)})
    expression = "+".join(f"eq(n,{frame})" for frame in all_frames)
    folder = WORK / "final-samples"
    folder.mkdir(parents=True, exist_ok=True)
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-xerror", "-threads", "3", "-i", str(MASTER),
        "-an", "-filter_threads", "2", "-vf", f"select='{expression}',scale=360:640",
        "-fps_mode", "passthrough", "-c:v", "rawvideo", "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
    ]
    data = subprocess.check_output(command)
    stride = 360*640*3
    if len(data) != len(all_frames)*stride:
        raise ValueError("Encoded frame samples are incomplete")
    for index, frame in enumerate(all_frames):
        image = Image.frombytes("RGB", (360,640), data[index*stride:(index+1)*stride])
        image.save(folder / f"frame-{frame:04}.jpg", quality=94)
    sheet(panels, folder, ROOT / "Verification-Frames.jpg", (126,224))
    sheet(action, folder, ROOT / "Verification-Actions.jpg", (144,256))
    print(f"{len(all_frames)} decoded samples, including 3 per shot and 7 action strips")


if __name__ == "__main__":
    main()
