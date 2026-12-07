"""Second Gate Pillow compositor with Romanus plates and practical motion."""

import math
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

MEDIA = Path(__file__).resolve().parents[1] / "media"
FONTS = Path(os.environ.get("ROMANUS_FONTS", "C:/Windows/Fonts"))
FPS = 24


def smooth(x):
    x = max(0., min(1., x))
    return x * x * (3 - 2 * x)


def crop(image, size, zoom, aim_x, aim_y):
    w, h = image.size
    ratio = size[0] / size[1]
    crop_w = min(w, h * ratio) / zoom
    crop_h = crop_w / ratio
    x = min(max(w * aim_x - crop_w / 2, 0), w - crop_w)
    y = min(max(h * aim_y - crop_h / 2, 0), h - crop_h)
    return image.transform(size, Image.Transform.EXTENT, (x, y, x + crop_w, y + crop_h),
                           Image.Resampling.BICUBIC)


@lru_cache(maxsize=36)
def light_mask(w, h, x, y, spread_x, spread_y):
    yy, xx = np.ogrid[:h, :w]
    distance = ((xx / w - x) / spread_x) ** 2 + ((yy / h - y) / spread_y) ** 2
    return Image.fromarray(np.uint8(255 * np.exp(-distance * 1.9)))


def light(image, color, amount, x, y, spread_x, spread_y):
    mask = light_mask(*image.size, x, y, spread_x, spread_y)
    alpha = mask.point([round(max(0., min(1., amount)) * c) for c in range(256)])
    return Image.composite(Image.new("RGB", image.size, color), image, alpha)


@lru_cache
def iron_leaf():
    w, h = 560, 820
    rng = np.random.default_rng(95)
    alpha = Image.new("L", (w, h))
    d = ImageDraw.Draw(alpha)
    for x in (15, 101, 191, 280, 369, 459, 545):
        d.polygon([(x - 11, 2), (x + 10, 0), (x + 10, h - 2), (x - 10, h)], fill=255)
    for y in (9, 197, 556, 805):
        d.rectangle((0, y, w - 1, min(h, y + 14)), 255)
    d.rounded_rectangle((w - 63, 347, w - 2, 438), 6, fill=255)
    d.ellipse((w - 36, 379, w - 24, 397), 0)
    texture = np.zeros((h, w, 4), dtype=np.uint8)
    rough = rng.uniform(0., 9., (h, w))
    for channel, level in enumerate((28, 29, 31)):
        texture[:, :, channel] = np.uint8(rough + level)
    texture[:, :, 3] = np.asarray(alpha)
    gate = Image.fromarray(texture)
    d = ImageDraw.Draw(gate)
    for x in (15, 101, 191, 280, 369, 459, 545):
        d.line((x + 8, 6, x + 7, h - 4), (96, 90, 77, 255), 2)
        d.line((x - 8, 8, x - 8, h - 4), (17, 17, 18, 255), 2)
        for y in (16, 203, 562, 811):
            d.ellipse((x - 4, y - 4, x + 4, y + 4), (62, 57, 51, 255))
            d.point((x - 2, y - 2), (151, 133, 101, 255))
    for y in (9, 197, 556, 805):
        d.line((1, y, w - 2, y), (109, 98, 76, 255), 2)
    return gate


def warp(source, size, quad):
    # Pillow's inverse projective map maps each image point back into the leaf.
    w, h = source.size
    sw, sh = size
    points = [(x * sw, y * sh) for x, y in quad]
    rows, dst = [], []
    for (x, y), (u, v) in zip(points, [(0, 0), (w, 0), (w, h), (0, h)], strict=True):
        rows.extend(((x, y, 1, 0, 0, 0, -x * u, -y * u),
                     (0, 0, 0, x, y, 1, -x * v, -y * v)))
        dst.extend((u, v))
    coeffs = np.linalg.solve(rows, dst)
    return source.transform(size, Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.BICUBIC)


@lru_cache(maxsize=130)
def text_image(rows, width, y, kind):
    specs = {
        "caption": ("segoeuib.ttf", 52, "#fff6e5", 3, 61),
        "series": ("segoeuib.ttf", 32, "#f2dab0", 1, 43),
        "credit": ("segoeui.ttf", 36, "#efdbb8", 1, 49),
        "title": ("georgia.ttf", 86, "#f6e8cb", 1, 101),
        "cover": ("georgia.ttf", 98, "#f6e8cb", 1, 112),
        "ink-label": ("segoeuib.ttf", 32, "#392929", 0, 44),
        "ink-reading": ("georgia.ttf", 65, "#241d26", 0, 78),
    }
    family, pixels, ink, stroke, leading = specs[kind]
    s = width / 1080
    canvas = Image.new("RGBA", (width, round((len(rows) * leading + 24) * s)))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(str(FONTS / family), round(pixels * s))
    for i, line in enumerate(rows):
        x = width * .455
        line_y = round((leading * (i + .5) + 12) * s)
        left, _, right, _ = draw.textbbox((x, line_y), line, anchor="mm", font=font)
        if left < width * .065 or right > width * .855:
            raise ValueError(f"Out of safe width: {line}")
        draw.text((x, line_y + 2 * s), line, anchor="mm", font=font, fill=ink,
                  stroke_width=round(stroke * s), stroke_fill="#16110f")
    return canvas, round(y * s)


def title(frame, rows, y, kind, opacity=1.):
    layer, pos = text_image(tuple(rows), frame.width, y, kind)
    mask = layer.getchannel("A")
    if opacity < 1:
        mask = mask.point([round(x * opacity) for x in range(256)])
    frame.paste(layer, (0, pos), mask)


@lru_cache(maxsize=2)
def caption_shadow(size):
    w, h = size
    yy, xx = np.ogrid[:h, :w]
    mask = (np.exp(-1.6 * ((yy / h - .719) / .13) ** 2)
            * np.exp(-.40 * ((xx / w - .47) / .58) ** 6))
    return Image.fromarray(np.uint8(185 * mask))


@lru_cache
def plate(name):
    with Image.open(MEDIA / f"{name}.webp") as source:
        image = source.convert("RGB")
    grade = {
        "pyre": (1.01, 1.03, 1.06),
        "prison": (.98, 1.03, 1.13),
        "book": (.96, 1.02, 1.14),
        "memory": (.97, 1.04, 1.13),
        "street": (1.00, 1.03, 1.05),
    }.get(name, (1.00, 1.02, 1.05))
    return image.point([min(255, round((v / 255) ** .965 * 255 * gain))
                        for gain in grade for v in range(256)])


def page_turn(frame, source, progress):
    """Reuse the Second Gate hinged-plane warp for a leaf lit parallel to its fold."""
    if not 0 < progress < 1:
        return frame
    p = smooth(progress)
    angle = math.pi * p
    fore = math.cos(angle)
    lift = math.sin(angle)
    x = .512 + .43 * fore / (1 + .20 * lift)
    w, h = source.size
    leaf = source.crop((round(w*.58), round(h*.31), round(w*.91), round(h*.71)))
    lift_color = 1 + .24 * lift
    leaf = leaf.point([min(255, round(v * lift_color)) for v in range(256)] * 3).convert("RGBA")
    if abs(x - .512) > .006:
        layer = warp(leaf, frame.size, ((.512, .289), (x, .286 - .11 * lift),
                    (x, .707 - .072 * lift), (.512, .748)))
        frame.paste(layer, mask=layer.getchannel("A"))
    return frame


def gate_closes(frame, p):
    """Second Gate's iron leaf, hung just beyond the near jamb for this shot."""
    angle = 1.49 * (1 - smooth(p))
    width = 1.03 * math.cos(angle) / (1 + .24 * math.sin(angle))
    lift = .10 * math.sin(angle)
    gate = warp(iron_leaf(), frame.size, ((.053, -.085), (.053 + width, -.085 + lift),
                (.053 + width, 1.13 - lift), (.053, 1.13)))
    frame.paste(gate, mask=gate.getchannel("A"))
    return frame


def deformed(image, center, span, movement):
    """A local inverse mesh keeps fingers, sleeve and the joint in the same painting."""
    w, h = image.size
    cx, cy = center
    sx, sy = span
    dx, dy = movement
    if abs(dx) + abs(dy) < .00015:
        return image
    left = max(0, round((cx - sx) * w))
    right = min(w, round((cx + sx) * w))
    top = max(0, round((cy - sy) * h))
    bottom = min(h, round((cy + sy) * h))
    step = max(7, w // 34)

    def pull(x, y):
        distance = ((x / w - cx) / sx) ** 2 + ((y / h - cy) / sy) ** 2
        weight = smooth(1 - distance)
        if x in (0, w) or y in (0, h):
            weight = 0
        return x - dx * w * weight, y - dy * h * weight

    mesh = []
    for y in range(top, bottom, step):
        for x in range(left, right, step):
            xx, yy = min(x + step, right), min(y + step, bottom)
            quad = (*pull(x, y), *pull(x, yy), *pull(xx, yy), *pull(xx, y))
            mesh.append(((x - left, y - top, xx - left, yy - top), quad))
    moved = image.transform((right - left, bottom - top), Image.Transform.MESH, mesh,
                            Image.Resampling.BICUBIC)
    result = image.copy()
    result.paste(moved, (left, top))
    return result


def offering(source, moment):
    w, h = source.size
    layer = Image.new("RGBA", source.size)
    draw = ImageDraw.Draw(layer)
    # The bronze lip, landing point and stone basin are authored in source-plate space.
    lip_x, lip_y, basin_y = .566, .316, .474
    strength = smooth((moment - .28) / .38) * (1 - smooth((moment - 1.16) / .57))
    last = smooth((moment - .28) / .22)
    if h > w and h / w > 1.5:
        lip_x, lip_y, basin_y = OFFERING_POINTS
    if strength > .001:
        x, y, basin = lip_x*w, lip_y*h, basin_y*h
        drift = .005*w * math.sin(moment * 24)
        line = [(x, y), (x - .003*w, y + (basin-y)*.23),
                (x - .013*w + drift, y + (basin-y)*.58*last),
                (x - .023*w + drift, y + (basin-y)*last)]
        draw.line(line, fill=(199, 151, 96, round(198*strength)), width=max(2, round(.010*w*strength)))
        draw.line(line, fill=(252, 224, 166, round(236*strength)), width=max(1, round(.003*w*strength)))
        for index in range(11):
            cycle = (8.4*moment + index*.171) % 1
            spread = (index % 5 - 2) * cycle
            dx = x - .023*w + spread*.015*w
            dy = basin - 4 * cycle * (1-cycle)*.033*h
            alpha = round(170*strength*(1-cycle)*last)
            radius = max(1, w*.0018)
            draw.ellipse((dx-radius, dy-radius, dx+radius, dy+radius), fill=(246,216,174,alpha))
    output = source.copy()
    output.paste(layer, mask=layer.getchannel("A"))
    return output


# Set from the inspected portrait insert. The alternative contact-sheet points are above.
OFFERING_POINTS = (.754, .432, .546)


@lru_cache(maxsize=128)
def attenuation(level, cool):
    units = (level * (.77 if cool else 1), level * (.91 if cool else 1), level)
    return [round(v * gain + (1 - gain) * 9) for gain in units for v in range(256)]


def lamp_in_motion(source, elapsed):
    w, h = source.size
    fade = smooth((elapsed - .88) / .27)
    frame = source.point(attenuation(round((1 - .69*fade)*80)/80, True))
    x, y = .626*w, .595*h
    if elapsed < 1.15:
        force = 1 - fade
        sway = (math.sin(elapsed*15)*.006 + .034*smooth((elapsed-.65)/.36))*w
        height = (.058 + .005*math.sin(elapsed*19))*h*force
        fire = Image.new("RGBA", (round(.14*w), round(.11*h)))
        fw, fh = fire.size
        base = fw*.42, fh*.94
        a, b = base
        d = ImageDraw.Draw(fire)
        d.polygon(((a-6*w/940,b), (a-.011*w,b-height*.30), (a+sway*.45-.006*w,b-height*.70),
                   (a+sway,b-height), (a+sway*.70+.010*w,b-height*.48), (a+.010*w,b-height*.19),
                   (a+.004*w,b)), fill=(248,149,43,round(243*force)))
        d.polygon(((a-.004*w,b), (a-.003*w,b-height*.34), (a+.67*sway,b-height*.70),
                   (a+.006*w+sway*.40,b-height*.28), (a+.004*w,b)), fill=(255,241,177,round(245*force)))
        fire = fire.filter(ImageFilter.GaussianBlur(.0017*w))
        frame.paste(fire, (round(x-a), round(y-b)), fire.getchannel("A"))
        return light(frame, (246, 149, 55), .10 * force, .626, .595, .29, .19)
    smoke_age = elapsed - 1.15
    if smoke_age < 1.55:
        vapor = Image.new("L", source.size)
        draw = ImageDraw.Draw(vapor)
        points = []
        for step in range(15):
            k = step / 14
            points.append((x + w*smoke_age*(.026*k+.026*math.sin(4*k+smoke_age)*k),
                           y - h*smoke_age*(.035+.10*k)))
        draw.line(points, round(79*(1-smooth(smoke_age/1.55))), max(2, round(.003*w)))
        frame.paste((144,135,130), (0,0,*frame.size), vapor.filter(ImageFilter.GaussianBlur(.005*w)))
    return frame


@lru_cache(maxsize=24)
def shadow_mask(size, phase):
    w, h = size
    image = Image.new("L", size)
    d = ImageDraw.Draw(image)
    x = (-.25 + .70 * phase)*w
    d.ellipse((x-.13*w,.23*h,x+.16*w,.46*h), 191)
    d.polygon(((x-.09*w,.40*h),(x+.16*w,.41*h),(x+.32*w,.62*h),
               (x+.38*w,h),(x-.37*w,h),(x-.21*w,.63*h)), fill=191)
    return image.filter(ImageFilter.GaussianBlur(.033*w))


def film_frame(index, size, cues, shot, timing):
    when = index / FPS
    elapsed = (index - shot["start"]) / FPS
    progress = (index - shot["start"]) / (shot["end"] - shot["start"])
    name = shot["id"]
    p = .67 * progress + .33 * smooth(progress)
    a, b = shot["lens"]
    lens = [x + (y - x) * p for x, y in zip(a, b, strict=True)]
    source = plate(shot["plate"])

    if name == "01-pyre":
        breath = smooth(elapsed/.5) * math.sin(elapsed*2.0)
        source = deformed(source, (.55,.31), (.23,.23), (.003*breath,-.004*breath))
    elif name == "03-street":
        source = deformed(source, (.30,.35), (.32,.17), (.005*math.sin(elapsed*2.4),.009*math.sin(elapsed*2.9)))
        source = deformed(source, (.44,.56), (.13,.19), (.005*smooth(elapsed/.72),-.005*smooth(elapsed/.72)))
    elif name == "04-shrine":
        source = deformed(source, (.74,.53), (.21,.14), (.008*smooth(elapsed/.79),.012*smooth(elapsed/.91)))
    elif name == "05-offering":
        source = offering(source, elapsed)
    elif name == "06-witness":
        turn = smooth((elapsed-.2)/1.1)
        source = deformed(source, (.372,.185), (.16,.15), (.018*turn,-.004*turn))
        source = deformed(source, (.93,.38), (.25,.31), (.019*turn,-.006*turn))
    elif name == "07-confession":
        # Knees and elbow stay pinned. Drive the lifted wrist and the breath from the face.
        gesture = smooth((elapsed-.12)/.50) - .60*smooth((elapsed-1.12)/.83)
        source = deformed(source, (.544,.562), (.25,.29), (.027*gesture,-.033*gesture))
        speech = math.sin(elapsed*12) * smooth(elapsed/.24) * (1-smooth((elapsed-1.9)/.45))
        source = deformed(source, (.444,.305), (.09,.065), (.002*speech,.006*speech))
    elif name == "08-arrest":
        hold = smooth((elapsed-.10)/.39) - .19*smooth((elapsed-.68)/.59)
        source = deformed(source, (.625,.666), (.32,.40), (-.032*hold,.012*hold))
        source = deformed(source, (.745,.154), (.235,.165), (-.011*hold,-.008*hold))
    elif name == "11-lamp":
        source = lamp_in_motion(source, elapsed)

    frame = crop(source, size, *lens)
    if name == "09-return":
        frame = frame.point(attenuation(1 - .10*round(smooth(progress)*16)/16, True))
    if name == "10-wall":
        phase = round(smooth((elapsed-.08)/1.23)*26)/26
        frame.paste((22,16,14), (0,0,*size), shadow_mask(size, phase))
    if name == "12-greek":
        wipe = smooth(elapsed/.31)
        dark = crop(lamp_in_motion(plate("lamp"), 3.0), size, 1, .52, .52)
        frame = Image.blend(dark, frame, wipe)
        alpha = smooth((elapsed-.20)/.50)
        title(frame, ("EUSEBIUS",), 601, "ink-label", alpha)
        title(frame, ("Shorter Greek", "account"), 666, "ink-reading", alpha)
    if name == "13-syriac":
        frame = page_turn(frame, source, elapsed/.82)
        alpha = smooth((elapsed-.67)/.60)
        title(frame, ("EUSEBIUS",), 601, "ink-label", alpha)
        title(frame, ("Longer account", "in Syriac"), 666, "ink-reading", alpha)
        gift = smooth((when - timing["14"])/.48)
        if gift > 0:
            title(frame, ("Speech as God’s gift",), 894, "ink-label", gift)
    if name in ("12-greek", "13-syriac"):
        title(frame, ("MODERN PARCHMENT ILLUSTRATION",), 219, "series", smooth(elapsed/.48))
    if name == "14-prison":
        close = smooth((when-timing["17"]+.09)/1.72)
        frame = frame.point(attenuation(1 - .28*round(close*32)/32, True))
        frame = gate_closes(frame, close)
    if name == "15-remembrance":
        opacity = smooth((when - timing["19"] + .26)/.60)
        title(frame, ("Romanus", "of Antioch"), 692, "ink-reading", opacity)
        frame = Image.blend(frame, Image.new("RGB", size, (16,23,28)), .42*smooth((progress-.61)/.30))
        title(frame, ("Interpretive art · synthetic narration",), 1057, "credit", smooth((progress-.61)/.20))
    cue = next((words for start, end, words in cues if start <= index < end), None)
    if cue:
        rows = tuple(cue.splitlines())
        frame.paste((13,10,9), (0,0,*size), caption_shadow(size))
        baseline = 1470 if name == "08-arrest" else 1375
        title(frame, rows, baseline - (len(rows)-1)*60, "caption")
    return frame


def cover(size):
    frame = crop(plate("pyre"), size, 1, .5, .5)
    title(frame, ("ANTIOCH  ·  C. AD 303",), 132, "series")
    title(frame, ("THE UNLIT", "FIRE"), 1167, "cover")
    title(frame, ("ROMANUS OF ANTIOCH",), 1430, "series")
    return frame
