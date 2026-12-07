"""Render data-driven scenes. All drawing coordinates use the 1080p canvas."""

from bisect import bisect_right
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageOps

from diagram import draw_diagram

SIZE = (1920, 1080)
WHITE = "#f6faff"
TEAL = "#57f1d1"
GOLD = "#ffbf79"
MUTED = "#b5cbd7"
NAVY = "#091923"
EDGE = "#426370"


def ease(value):
    p = min(1, max(0, value))
    return p * p * (3 - 2 * p)


def make_renderer(folder, story, times, lines, font):
    scenes = story["boards"]
    cuts = [0] + [times[s["first"]] for s in scenes[1:]]
    y, x = np.ogrid[:1080, :1920]
    dark = Image.new("RGB", SIZE, "#040b14")
    masks = {}
    for hero in (True, False):
        opacity = np.maximum(
            np.clip((1110 - x) / 1140, 0.08, 0.88)
            if hero
            else np.full_like(x, 0.67, dtype=float),
            np.clip((y - 760) / 320, 0, 0.95),
        )
        masks[hero] = Image.fromarray(np.uint8(255 * opacity))

    @lru_cache(4)
    def photo(name):
        with Image.open(folder / name) as img:
            return ImageOps.fit(
                ImageOps.exif_transpose(img).convert("RGB"), (2180, 1227)
            )

    def scene(index, t):
        board = scenes[index]
        end = cuts[index + 1] if index + 1 < len(cuts) else story["seconds"]
        layout = board["layout"]
        hero = layout == "hero"
        accent = board.get("accent", TEAL)
        if layout == "diagram" and "background" in board:
            image = Image.new("RGB", SIZE, board["background"])
        else:
            progress = ease((t - cuts[index]) / (end - cuts[index]))
            movement = progress if index % 2 else 1 - progress
            width = 2000 + 160 * movement
            left = (2180 - width) * 0.5
            top = (1227 - width * 9 / 16) * 0.5
            image = photo(board["asset"]).resize(
                SIZE,
                Image.Resampling.BILINEAR,
                box=(left, top, left + width, top + width * 9 / 16),
            )
            image.paste(dark, mask=masks[hero])
        draw = ImageDraw.Draw(image)

        def text(x, y, value, size, color=WHITE, anchor="mm", limit=1690):
            face = font(size, True)
            width = face.getlength(value)
            if width > limit:
                size = int(size * limit / width)
                if size < 28:
                    raise ValueError(f"請縮短畫面文字 {value}")
                face = font(size, True)
            draw.text(
                (round(x), round(y)),
                value,
                color,
                font=face,
                anchor=anchor,
                stroke_width=1,
                stroke_fill=NAVY,
            )

        def line(points, color=TEAL, width=5):
            draw.line(points, color, width, joint="curve")

        def panel(x, y, w, h, active):
            draw.rounded_rectangle(
                (x, y, x + w, y + h),
                22,
                "#103036" if active else NAVY,
                TEAL if active else EDGE,
                3,
            )

        def pulse(x, y):
            draw.ellipse((x - 10, y - 10, x + 10, y + 10), fill=GOLD)

        enter = ease((t - cuts[index]) / 0.55)
        if layout == "diagram":
            ink = board.get("ink", WHITE)
            first = board["first"]
            boundaries = times[first : first + len(board["lines"]) + 1]
            draw_diagram(image, board, boundaries, t, font)
            draw.text((106, 80), story["series"], ink, font=font(32, True), anchor="lm")
            draw.text(
                (1810, 80),
                board.get("label", ""),
                ink,
                font=font(32, True),
                anchor="rm",
            )
            if board.get("show_title", True):
                face = font(70, True)
                if face.getlength(board["title"]) > 1690:
                    raise ValueError("請縮短圖解標題")
                draw.text((106, 208), board["title"], ink, font=face, anchor="lm")
            return image
        text(109, 83, story["series"], 34, accent, "lm", 800)
        text(1810, 83, board.get("label", ""), 32, MUTED, "rm", 780)
        if hero:
            text(108, 428 + 24 * (1 - enter), board["title"], 104, WHITE, "lm", 980)
            text(108, 578, board.get("detail", ""), 96, accent, "lm", 980)
            line([(110, 702), (110 + 640 * enter, 702)], accent)
            return image
        text(108, 241 + 20 * (1 - enter), board["title"], 76, WHITE, "lm")
        items = board["items"]
        triggers = [times[board["first"] + item[0] - 1] for item in items]
        current = bisect_right(triggers, t) - 1
        for j, (_, name, detail) in enumerate(items):
            if j > current:
                break
            reveal = ease((t - triggers[j]) / 0.52)
            active = j == current
            color = TEAL if active else WHITE
            if layout == "steps":
                row = 352 + 165 * j
                offset = round(80 * (1 - reveal))
                panel(118 + offset, row, 1580, 134, active)
                text(193 + offset, row + 65, name, 54, color, "lm", 500)
                text(785 + offset, row + 65, detail, 43, WHITE, "lm", 845)
                line(
                    [
                        (142 + offset, row + 128),
                        (142 + offset + 1510 * reveal, row + 128),
                    ],
                    TEAL,
                    4,
                )
                continue
            if layout == "branch":
                cx, cy = (440, 594) if j == 0 else (1450, 433 + 316 * (j - 1))
                if j:
                    path = [(715, 594), (960, 594), (960, cy), (1175, cy)]
                    line(path, EDGE, 7)
                    for leg, (a, b) in enumerate(zip(path, path[1:])):
                        part = max(0, min(1, reveal * 3 - leg))
                        if part <= 0:
                            break
                        point = (
                            a[0] + (b[0] - a[0]) * part,
                            a[1] + (b[1] - a[1]) * part,
                        )
                        line([a, point])
                        if part < 1:
                            pulse(*point)
            else:
                cx = 960 + (j - (len(items) - 1) / 2) * 598
                cy = 588
                if j and layout in ("flow", "timeline"):
                    start = cx - 368
                    dest = cx - 230
                    point = start + (dest - start) * reveal
                    line([(start, cy), (point, cy)])
                    pulse(point, cy)
                    if reveal == 1:
                        line([(dest - 18, cy - 12), (dest, cy), (dest - 18, cy + 12)])
            if layout == "timeline":
                line([(200, 722), (1720, 722)], EDGE, 2)
                line([(cx, 650), (cx, 722)], color)
                pulse(cx, 722)
                text(cx, 514, name, 58, color, limit=515)
                text(cx, 605, detail, 39, limit=515)
            else:
                width = 550 if layout == "branch" else 460
                cy += round(27 * (1 - reveal))
                panel(cx - width / 2, cy - 118, width, 236, active)
                text(cx, cy - 34, name, 56, color, limit=width - 42)
                text(cx, cy + 49, detail, 36, MUTED, limit=width - 42)
        return image

    def render(t, cover=False):
        index = bisect_right(cuts, t) - 1
        accent_color = scenes[index].get("accent", TEAL)
        image = scene(index, t)
        if cover:
            return image
        elapsed = t - cuts[index]
        transition = scenes[index].get("transition", "auto")
        if transition == "auto":
            transition = "fade" if index % 2 else "wipe"
        if index and elapsed < 0.36 and transition != "cut":
            previous = scene(index - 1, cuts[index] - 0.001)
            ratio = ease(elapsed / 0.36)
            if transition == "fade":
                image = Image.blend(previous, image, ratio)
            else:
                edge = round(1920 * ratio)
                previous.paste(image.crop((0, 0, edge, 1080)), (0, 0))
                ImageDraw.Draw(previous).line(
                    [(edge, 0), (edge, 1080)], accent_color, 5
                )
                image = previous
        draw = ImageDraw.Draw(image)
        i = bisect_right(times, t) - 1
        if 0 <= i < len(lines):
            face = font(52, True)
            width = face.getlength(lines[i]) + 80
            if width > 1760:
                raise ValueError("字幕過長，請拆句 " + lines[i])
            draw.rounded_rectangle(
                (960 - width / 2, 910, 960 + width / 2, 1005), 14, "#030a12"
            )
            draw.text((960, 957), lines[i], WHITE, font=face, anchor="mm")
        draw.line([(106, 1038), (1814, 1038)], EDGE, 4)
        draw.line(
            [(106, 1038), (106 + 1708 * t / story["seconds"], 1038)], accent_color, 4
        )
        return image

    return render
