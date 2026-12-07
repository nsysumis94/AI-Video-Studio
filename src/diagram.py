"""Declarative technical illustrations, timed against the recorded narration."""

import math
import re
from bisect import bisect_right

import numpy as np
from PIL import ImageColor, ImageDraw

# Numeric properties may reference shared tracks. Coordinates are canvas pixels.
COMMON = {"x", "y", "weight"}
FIELDS = {
    "box": {"w", "h", "radius"},
    "oval": {"w", "h"},
    "polygon": set(),
    "path": {"progress", "dot"},
    "text": {"size"},
    "wave": {"w", "progress", "dot"},
}
TERMS = {"amplitude", "cycles", "phase", "speed"}


def number(value):
    return type(value) in (float, int) and math.isfinite(value)


def validate_diagram(board):
    count = len(board["lines"])
    tracks = board.get("tracks", {})
    if not board.get("layers") or not isinstance(tracks, dict):
        raise ValueError("diagram 需要 layers，tracks 必須是物件")
    for key in ("background", "ink"):
        if key in board:
            ImageColor.getrgb(board[key])
    for name, keys in tracks.items():
        if not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]*", name) or not keys:
            raise ValueError(f"無效動畫軌 {name}")
        previous = -1
        for line, fraction, value in keys:
            if (
                type(line) is not int
                or not 1 <= line <= count
                or not number(fraction)
                or not 0 <= fraction <= 1
                or not number(value)
                or line + fraction <= previous
            ):
                raise ValueError(f"{name} 關鍵影格須依時間遞增，並對應有效字幕")
            previous = line + fraction

    def bounds(value):
        if number(value):
            return [value]
        if isinstance(value, str) and value.startswith("$") and value[1:] in tracks:
            return [k[2] for k in tracks[value[1:]]]
        raise ValueError(f"無效數值或找不到動畫軌 {value}")

    for layer in board["layers"]:
        kind = layer.get("type")
        if kind not in FIELDS:
            raise ValueError(f"未知圖層 {kind}")
        start, stop = layer.get("start", 1), layer.get("stop", count + 1)
        if (
            type(start) is not int
            or type(stop) is not int
            or not 1 <= start < stop <= count + 1
        ):
            raise ValueError("圖層 start / stop 超出字幕範圍")
        allowed = {"type", "start", "stop", "color", "fill"} | COMMON | FIELDS[kind]
        if kind in ("path", "polygon"):
            allowed.add("points")
            points = layer.get("points", [])
            if len(points) < (3 if kind == "polygon" else 2):
                raise ValueError("路徑至少兩點，多邊形至少三點")
            for x, y in points:
                bounds(x)
                bounds(y)
        if kind == "wave":
            allowed.add("terms")
            if not layer.get("terms"):
                raise ValueError("wave 需要至少一個波形成分")
            for term in layer["terms"]:
                if set(term) - TERMS or "amplitude" not in term:
                    raise ValueError("檢查波形的 amplitude、cycles、phase、speed")
                for value in term.values():
                    bounds(value)
        if kind == "text":
            allowed.update(("text", "align"))
            if not layer.get("text") or layer.get("align", "center") not in (
                "left",
                "center",
                "right",
            ):
                raise ValueError("文字層需要 text 和有效的 align")
        if set(layer) - allowed:
            raise ValueError(f"{kind} 多餘欄位 {set(layer) - allowed}")
        for name in ("color", "fill"):
            if layer.get(name):
                ImageColor.getrgb(layer[name])
        for name in (COMMON | FIELDS[kind]) & layer.keys():
            values = bounds(layer[name])
            if name == "progress" and not (0 <= min(values) <= max(values) <= 1):
                raise ValueError("progress 範圍為 0 到 1")
            if name in ("w", "h", "radius", "dot", "weight") and min(values) < 0:
                raise ValueError(f"{name} 不可為負")
            if name == "size" and not (12 <= min(values) <= max(values) <= 300):
                raise ValueError("文字大小範圍為 12 到 300")
        for name in {"w", "h"} & FIELDS[kind]:
            if name not in layer:
                raise ValueError(f"{kind} 缺少 {name}")


def track_value(keys, boundaries, time):
    # Fraction is relative to the actual duration of one caption.
    def at(key):
        line, fraction, _ = key
        return boundaries[line - 1] + fraction * (
            boundaries[line] - boundaries[line - 1]
        )

    if time <= at(keys[0]):
        return keys[0][2]
    for a, b in zip(keys, keys[1:]):
        if time < at(b):
            p = (time - at(a)) / (at(b) - at(a))
            p = p * p * (3 - 2 * p)
            return a[2] + p * (b[2] - a[2])
    return keys[-1][2]


def trace(points, progress):
    """Clip a polyline by arc length, including the moving tip."""
    if progress >= 1:
        return points
    lengths = [math.dist(a, b) for a, b in zip(points, points[1:])]
    remaining = progress * sum(lengths)
    result = [points[0]]
    for a, b, length in zip(points, points[1:], lengths):
        if remaining < length:
            fraction = remaining / length
            result.append(tuple(u + (v - u) * fraction for u, v in zip(a, b)))
            break
        result.append(b)
        remaining -= length
    return result


def waveform(samples, terms, elapsed):
    total = np.zeros_like(samples, dtype=float)
    for term in terms:
        turns = (
            samples * term.get("cycles", 1)
            - elapsed * term.get("speed", 0)
            + term.get("phase", 0)
        )
        total += term["amplitude"] * np.sin(2 * np.pi * turns)
    return total


def draw_diagram(image, board, boundaries, time, font):
    draw = ImageDraw.Draw(image)
    current = max(1, bisect_right(boundaries[:-1], time))
    tracks = {
        "$" + name: track_value(keys, boundaries, time)
        for name, keys in board.get("tracks", {}).items()
    }

    def resolve(value):
        return tracks.get(value, value)

    for layer in board["layers"]:
        if not layer.get("start", 1) <= current < layer.get("stop", len(boundaries)):
            continue
        kind = layer["type"]
        color = layer.get("color", board.get("ink", "#ffffff"))
        fill = layer.get("fill")
        weight = max(1, round(resolve(layer.get("weight", 4))))
        x, y = resolve(layer.get("x", 0)), resolve(layer.get("y", 0))
        if kind == "text":
            face = font(round(resolve(layer.get("size", 44))), True)
            anchor = {"left": "lm", "center": "mm", "right": "rm"}[
                layer.get("align", "center")
            ]
            draw.text((x, y), layer["text"], color, font=face, anchor=anchor)
            continue
        if kind in ("oval", "box"):
            w, h = resolve(layer["w"]), resolve(layer["h"])
            if min(w, h) < 1:
                continue
            box = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
            if kind == "oval":
                draw.ellipse(box, fill, color, weight)
            else:
                draw.rounded_rectangle(
                    box, resolve(layer.get("radius", 0)), fill, color, weight
                )
            continue
        progress = resolve(layer.get("progress", 1))
        if progress <= 0:
            continue
        if kind == "wave":
            width = resolve(layer["w"])
            samples = np.linspace(
                0, progress, max(2, min(3841, int(width * progress) + 1))
            )
            terms = [
                {k: resolve(v) for k, v in term.items()} for term in layer["terms"]
            ]
            values = waveform(samples, terms, time - boundaries[0])
            points = list(zip((x + width * samples).tolist(), (y - values).tolist()))
        else:
            points = [(x + resolve(px), y + resolve(py)) for px, py in layer["points"]]
            if kind == "polygon":
                draw.polygon(points, fill, color, weight)
                continue
            points = trace(points, progress)
        draw.line(points, color, width=weight, joint="curve")
        radius = resolve(layer.get("dot", 0))
        if radius:
            px, py = points[-1]
            draw.ellipse(
                (px - radius, py - radius, px + radius, py + radius), fill=color
            )
