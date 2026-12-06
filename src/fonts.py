"""Select a Traditional Chinese font without depending on a specific macOS release."""

import glob
import os
from functools import lru_cache
from pathlib import Path

from PIL import ImageFont


@lru_cache(None)
def select():
    custom = os.environ.get("VIDEO_FONT")
    if custom:
        return str(Path(custom).expanduser()), int(os.getenv("VIDEO_FONT_INDEX", "0"))
    candidates = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/AssetsV2/com_apple_MobileAsset_Font8/*/AssetData/PingFang.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
    ]
    for pattern in candidates:
        for path in glob.glob(pattern):
            faces = {}
            for index in range(64):
                try:
                    name = ImageFont.truetype(path, 32, index=index).getname()
                except OSError:
                    break
                faces[name] = index
            for family, weight in [
                ("PingFang TC", "Semibold"),
                ("PingFang TC", "Medium"),
                ("Noto Sans CJK TC", "Bold"),
                ("Heiti TC", "Medium"),
            ]:
                if (family, weight) in faces:
                    return path, faces[family, weight]
            if faces and "STHeiti" in path:
                return path, 0
    raise SystemExit(
        "找不到繁中字型。請依 docs/INSTALL.md 設定 VIDEO_FONT 與 VIDEO_FONT_INDEX。"
    )


@lru_cache(None)
def font(size, bold=True):
    path, index = select()
    return ImageFont.truetype(path, size, index=index)
