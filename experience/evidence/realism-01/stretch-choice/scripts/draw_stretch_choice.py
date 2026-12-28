import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
DATA_FILE = HERE / "stretch-choice.json"
PICTURE_FILE = HERE / "stretch-choice.png"
PROOF_FILE = HERE / "layout-proof.json"

FONT_FILES = {
    "regular": "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
    "semibold": "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",
    "bold": "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
}

# 版面的硬性要求
MIN_TEXT_PX = 38
MIN_CONTRAST = 4.5
MIN_MARK_CONTRAST = 3.0
EDGE_MARGIN = 24
MIN_TEXT_GAP = 4
MARGIN = 48
LINE_FACTOR = 1.32
BLOCK_GAP = 104

# 字号：正文 42，说明 40，标题更大；没有小于 40 的字
STYLES = {
    "kicker": ("semibold", 40),
    "title": ("bold", 92),
    "lead": ("regular", 44),
    "h2": ("bold", 64),
    "h3": ("semibold", 48),
    "stat": ("bold", 54),
    "body": ("regular", 42),
    "strong": ("semibold", 42),
    "note": ("regular", 40),
    "note_strong": ("semibold", 40),
    "big": ("bold", 64),
    "chip": ("bold", 52),
    "chip_small": ("bold", 40),
    "dot": ("bold", 40),
}

COLOURS = {
    "page": (255, 255, 255),
    "ink": (17, 24, 39),
    "ink_soft": (55, 65, 81),
    "frame": (243, 244, 246),
    "between": (120, 127, 140),
    "white": (255, 255, 255),
    "A": (29, 78, 216),
    "A_tint": (238, 243, 255),
    "A_pale": (147, 197, 253),
    "B": (194, 65, 12),
    "B_tint": (255, 243, 233),
    "B_pale": (253, 186, 116),
}

PLACEHOLDER = re.compile(r"\{([A-Za-z0-9_.]+)\}")
WORD = re.compile(r"[A-Za-z0-9]+(?:[.,][0-9]+)*")
# 这些位置的空格不换行：数字与单位、分与秒、步骤号、许可证名、日期、字母与数字
TIE = "\u00a0"
GLUE = [
    re.compile(r"(?<=\d) (?=(?:m|cm|min|s)\b)"),
    re.compile(r"(?<=\bmin) (?=\d)"),
    re.compile(r"(?<=\bstep) (?=\d)"),
    re.compile(r"(?<=\bquestion) (?=\d)"),
    re.compile(r"(?<=\bCC) (?=BY)"),
    re.compile(r"(?<=\d) (?=Dec\b)"),
    re.compile(r"(?<=\bDec) (?=\d)"),
    re.compile(r"(?<=\b[AB]) (?=\d)"),
]


# ---------- 颜色计算 ----------

def linear(channel):
    value = channel / 255
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def luminance(colour):
    red, green, blue = (linear(channel) for channel in colour)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(first, second):
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def oklab(rgb_linear):
    red, green, blue = rgb_linear
    long = np.cbrt(0.4122214708 * red + 0.5363325363 * green + 0.0514459929 * blue)
    medium = np.cbrt(0.2119034982 * red + 0.6806995451 * green + 0.1073969566 * blue)
    short = np.cbrt(0.0883024619 * red + 0.2817188376 * green + 0.6299787005 * blue)
    return np.array([
        0.2104542553 * long + 0.7936177850 * medium - 0.0040720468 * short,
        1.9779984951 * long - 2.4285922050 * medium + 0.4505937099 * short,
        0.0259040371 * long + 0.7827717662 * medium - 0.8086757660 * short,
    ])


# 色觉缺陷模拟矩阵（Machado 等 2009，严重度 1.0），作用于线性 RGB；按记忆录入，只作补充核对
VISION = {
    "normal": np.eye(3),
    "protan": np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
    "deutan": np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
    "tritan": np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]),
}


for matrix in VISION.values():
    # 每行之和为一：白色经过模拟仍是白色
    assert np.allclose(matrix.sum(axis=1), 1.0, atol=1e-5)


def colour_distance(first, second, vision):
    points = []
    for colour in (first, second):
        seen = np.clip(VISION[vision] @ np.array([linear(channel) for channel in colour]), 0, 1)
        points.append(oklab(seen))
    return float(np.linalg.norm(points[0] - points[1]) * 100)


# ---------- 场景：登记每个方框、每个标记、每行文字 ----------

class Scene:
    def __init__(self, width, styles=None):
        self.width = width
        self.styles = styles or STYLES
        self.items = []
        self.lookup = {}
        self.fonts = {}
        self.probe = ImageDraw.Draw(Image.new("L", (16, 16)))

    def font(self, style):
        if style not in self.fonts:
            weight, size = self.styles[style]
            self.fonts[style] = ImageFont.truetype(FONT_FILES[weight], size)
        return self.fonts[style]

    def line_height(self, style):
        return round(self.styles[style][1] * LINE_FACTOR)

    def add(self, item):
        if item["id"] in self.lookup:
            raise ValueError(f"id used twice: {item['id']}")
        if item["parent"] is not None and item["parent"] not in self.lookup:
            raise ValueError(f"parent not drawn yet: {item['parent']} for {item['id']}")
        item["order"] = len(self.items)
        self.items.append(item)
        self.lookup[item["id"]] = item
        return item

    def shape(self, uid, kind, x0, y0, x1, y1, fill, parent, form="rect", outline=None, outline_width=0, group=None, role=None):
        return self.add({
            "id": uid, "kind": kind, "form": form,
            "x0": int(x0), "y0": int(y0), "x1": int(x1), "y1": int(y1),
            "fill": fill, "outline": outline, "outline_width": outline_width,
            "parent": parent, "group": group, "role": role,
        })

    def measure(self, text, style, x, baseline, anchor):
        box = self.probe.textbbox((x, baseline), text, font=self.font(style), anchor=anchor)
        return int(np.floor(box[0])), int(np.floor(box[1])), int(np.ceil(box[2])), int(np.ceil(box[3]))

    def put_text(self, uid, text, style, colour, parent, x, baseline, anchor):
        x0, y0, x1, y1 = self.measure(text, style, x, baseline, anchor)
        return self.add({
            "id": uid, "kind": "text", "form": "text", "text": text, "style": style,
            "size": self.styles[style][1], "fill": colour, "parent": parent, "group": None,
            "x": int(x), "baseline": int(baseline), "anchor": anchor,
            "x0": x0, "y0": y0, "x1": x1, "y1": y1,
        })

    def line(self, uid, text, style, colour, parent, x, top, align="left"):
        # 一行文字放进一个行框：基线按字体的上升与下降居中
        ascent, descent = self.font(style).getmetrics()
        height = self.line_height(style)
        baseline = top + (height - ascent - descent) // 2 + ascent
        anchor = {"left": "ls", "centre": "ms", "right": "rs"}[align]
        self.put_text(uid, text, style, colour, parent, x, baseline, anchor)
        return height

    def centred(self, uid, text, style, colour, holder):
        # 让字的墨迹框正好落在标记中央
        left, top, right, bottom = self.measure(text, style, 0, 0, "ls")
        x = round((holder["x0"] + holder["x1"]) / 2 - (left + right) / 2)
        baseline = round((holder["y0"] + holder["y1"]) / 2 - (top + bottom) / 2)
        return self.put_text(uid, text, style, colour, holder["id"], x, baseline, "ls")

    def wrap(self, text, style, width, balance=False):
        font = self.font(style)

        def length(piece):
            return font.getlength(piece.replace(TIE, " "))

        tied = text
        for pattern in GLUE:
            tied = pattern.sub(TIE, tied)
        words = tied.split(" ")
        # 最后两个词绑在一起：段末不留孤零零的一个词
        if len(words) >= 3:
            words[-2:] = [words[-2] + TIE + words[-1]]
        lines, current = [], ""
        for word in words:
            trial = word if not current else current + " " + word
            if length(trial) <= width:
                current = trial
                continue
            if not current or length(word) > width:
                raise ValueError(f"a word is wider than its line: {word!r} in {text!r}")
            lines.append(current)
            current = word
        if current:
            lines.append(current)
        if balance and len(lines) == 2:
            # 名称折成两行时，让两行尽量一样长
            best = None
            for cut in range(1, len(words)):
                first, second = " ".join(words[:cut]), " ".join(words[cut:])
                widest = max(length(first), length(second))
                if widest <= width and (best is None or widest < best[0]):
                    best = (widest, [first, second])
            lines = best[1]
        return [piece.replace(TIE, " ") for piece in lines]

    def paragraph(self, uid, text, style, colour, parent, x0, x1, top, balance=False):
        y = top
        for index, piece in enumerate(self.wrap(text, style, x1 - x0, balance)):
            y += self.line(f"{uid}#{index}", piece, style, colour, parent, x0, y)
        return y


# ---------- 绘制 ----------

def paint_ellipse(image, box, fill, factor=4):
    # 圆形先放大四倍画成蒙版再缩小，边缘才平滑
    width, height = box[2] - box[0], box[3] - box[1]
    mask = Image.new("L", (width * factor, height * factor), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, width * factor - 1, height * factor - 1), fill=255)
    image.paste(fill, (box[0], box[1]), mask.resize((width, height), Image.BOX))


def render(scene, height):
    image = Image.new("RGB", (scene.width, height), COLOURS["page"])
    draw = ImageDraw.Draw(image)
    for item in scene.items:
        if item["kind"] == "text":
            continue
        box = (item["x0"], item["y0"], item["x1"], item["y1"])
        if item["form"] == "ellipse":
            paint_ellipse(image, box, item["fill"])
        else:
            draw.rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill=item["fill"],
                           outline=item["outline"], width=item["outline_width"] or 1)
    # 文字全部最后画：此刻的画面就是每行字"背后的东西"
    base = image.copy()
    for item in scene.items:
        if item["kind"] == "text":
            draw.text((item["x"], item["baseline"]), item["text"], font=scene.font(item["style"]),
                      fill=item["fill"], anchor=item["anchor"])
    return base, image


# ---------- 核对 ----------

def ancestors(scene, item):
    chain = []
    parent = item["parent"]
    while parent is not None:
        holder = scene.lookup[parent]
        chain.append(holder)
        parent = holder["parent"]
    return chain


def overlap_area(first, second):
    width = min(first["x1"], second["x1"]) - max(first["x0"], second["x0"])
    height = min(first["y1"], second["y1"]) - max(first["y0"], second["y0"])
    return width * height if width > 0 and height > 0 else 0


def inside(holder, item, inset):
    if holder["form"] == "ellipse":
        centre_x = (holder["x0"] + holder["x1"]) / 2
        centre_y = (holder["y0"] + holder["y1"]) / 2
        radius_x = (holder["x1"] - holder["x0"]) / 2 - inset
        radius_y = (holder["y1"] - holder["y0"]) / 2 - inset
        item_radius_x = (item["x1"] - item["x0"]) / 2
        item_radius_y = (item["y1"] - item["y0"]) / 2
        if item["form"] == "ellipse" and radius_x == radius_y and item_radius_x == item_radius_y:
            # 圆在圆里：圆心距加小圆半径不超过大圆半径（小圆外接方框的四角本来就不属于小圆）
            offset = math.hypot((item["x0"] + item["x1"]) / 2 - centre_x, (item["y0"] + item["y1"]) / 2 - centre_y)
            return offset + item_radius_x <= radius_x
        corners = [(item["x0"], item["y0"]), (item["x1"], item["y0"]), (item["x0"], item["y1"]), (item["x1"], item["y1"])]
        return all(((x - centre_x) / radius_x) ** 2 + ((y - centre_y) / radius_y) ** 2 <= 1 for x, y in corners)
    return (item["x0"] >= holder["x0"] + inset and item["x1"] <= holder["x1"] - inset
            and item["y0"] >= holder["y0"] + inset and item["y1"] <= holder["y1"] - inset)


def overlap_allowed(scene, earlier, later):
    chain = ancestors(scene, later)
    # 一：后画的在自己的容器里面
    if earlier in chain:
        return True
    # 二：同一组的标记是有意叠在一起的（路线上的线段与圆点）
    if earlier["kind"] == "mark" and later["kind"] == "mark" and earlier["group"] and earlier["group"] == later["group"]:
        return True
    # 三：后画的东西整个落在某个标记里，而那个标记本来就可以盖住先画的东西
    for holder in chain:
        if (holder["kind"] == "mark" and earlier["kind"] == "mark" and holder["group"]
                and holder["group"] == earlier["group"] and earlier["order"] < holder["order"] and inside(holder, later, 0)):
            return True
    return False


def glyph_missing(scene, style, character):
    font = scene.font(style)
    size = scene.styles[style][1]

    def stamp(symbol):
        tile = Image.new("L", (size * 3, size * 3), 0)
        ImageDraw.Draw(tile).text((size, size * 2), symbol, font=font, fill=255, anchor="ls")
        return np.asarray(tile)

    drawn = stamp(character)
    return not drawn.any() or np.array_equal(drawn, stamp("\ufffe"))


def verify(scene, base, final, expected_height):
    results = {}

    def report(name, failures, detail):
        results[name] = {"pass": not failures, "detail": detail, "failures": failures[:40]}

    texts = [item for item in scene.items if item["kind"] == "text"]
    base_pixels = np.asarray(base)
    final_pixels = np.asarray(final)
    height, width = final_pixels.shape[:2]

    report("canvas", [] if (width, height) == (scene.width, expected_height) and height % 6 == 0 else [f"{width} x {height}"],
           f"picture is {width} x {height} pixels; the height is a multiple of 6, so a web page at pixel ratio 2 or 3 "
           "lays it out on whole pixels and does not resample it")

    sizes = sorted({item["size"] for item in texts})
    report("text_size", [f"{item['id']}: {item['size']} px" for item in texts if item["size"] < MIN_TEXT_PX],
           f"sizes used {sizes}; smallest {sizes[0] if sizes else None} px; floor {MIN_TEXT_PX} px")

    failures = []
    for item in scene.items:
        if not (0 <= item["x0"] < item["x1"] <= width and 0 <= item["y0"] < item["y1"] <= height):
            failures.append(f"{item['id']} leaves the canvas or is empty: {item['x0']},{item['y0']},{item['x1']},{item['y1']}")
        elif item["kind"] == "text" and (item["x0"] < EDGE_MARGIN or item["x1"] > width - EDGE_MARGIN
                                         or item["y0"] < EDGE_MARGIN or item["y1"] > height - EDGE_MARGIN):
            failures.append(f"{item['id']} is closer than {EDGE_MARGIN} px to the edge")
    report("inside_canvas", failures, f"{len(scene.items)} items inside the canvas; every text at least {EDGE_MARGIN} px from its edge")

    failures = []
    smallest_inset = None
    for item in scene.items:
        if item["parent"] is None:
            continue
        holder = scene.lookup[item["parent"]]
        if item["kind"] == "text":
            inset = 8 if holder["kind"] == "box" else 2
            margin = min(item["x0"] - holder["x0"], holder["x1"] - item["x1"], item["y0"] - holder["y0"], holder["y1"] - item["y1"])
            smallest_inset = margin if smallest_inset is None else min(smallest_inset, margin)
        else:
            inset = 0
        if not inside(holder, item, inset):
            failures.append(f"{item['id']} runs past {holder['id']}")
    report("inside_parent", failures, f"every item lies inside its container; the tightest text sits {smallest_inset} px inside its box")

    failures = []
    pairs = 0
    for index, later in enumerate(scene.items):
        for earlier in scene.items[:index]:
            if overlap_area(earlier, later) == 0:
                continue
            pairs += 1
            if not overlap_allowed(scene, earlier, later):
                failures.append(f"{later['id']} overlaps {earlier['id']}")
    report("no_overlap", failures, f"{pairs} overlapping pairs, each one an item inside its own container or a declared group of marks")

    failures = []
    weakest = None
    for item in scene.items:
        if item["kind"] != "mark" or item.get("role") == "separator":
            continue
        holder = scene.lookup[item["parent"]]
        ratio = contrast(item["outline"] or item["fill"], holder["fill"])
        if weakest is None or ratio < weakest[0]:
            weakest = (ratio, item["id"])
        if ratio < MIN_MARK_CONTRAST:
            failures.append(f"{item['id']}: {ratio:.2f} to 1 against {holder['id']}")
    report("marks_visible", failures,
           (f"every mark, by its outline or else its fill, stands out from the box it sits in; weakest {weakest[0]:.2f} to 1 "
            f"({weakest[1]}); floor {MIN_MARK_CONTRAST} to 1; the white rings that part a dot from the line are left out")
           if weakest else "no marks")

    def painted_colour(x, y):
        # 按绘制顺序找出盖在这个点上的最后一个图形；贴着圆边的点颜色是过渡色，不作判断
        colour, certain = None, True
        for item in scene.items:
            if item["kind"] == "text" or not (item["x0"] <= x < item["x1"] and item["y0"] <= y < item["y1"]):
                continue
            if item["form"] == "ellipse":
                radius_x = (item["x1"] - item["x0"]) / 2
                radius_y = (item["y1"] - item["y0"]) / 2
                reach = math.hypot((x + 0.5 - item["x0"] - radius_x) / radius_x, (y + 0.5 - item["y0"] - radius_y) / radius_y)
                edge = 2.5 / min(radius_x, radius_y)
                if reach > 1 + edge:
                    continue
                if reach > 1 - edge:
                    certain = False
                    continue
                colour, certain = item["fill"], True
            else:
                border = item["outline_width"] if item["outline"] else 0
                on_border = border and (x < item["x0"] + border or x >= item["x1"] - border
                                        or y < item["y0"] + border or y >= item["y1"] - border)
                colour, certain = (item["outline"] if on_border else item["fill"]), True
        return colour, certain

    failures = []
    sampled = 0
    for item in scene.items:
        if item["kind"] == "text":
            continue
        x, y = (item["x0"] + item["x1"]) // 2, (item["y0"] + item["y1"]) // 2
        if not (0 <= x < width and 0 <= y < height):
            continue
        colour, certain = painted_colour(x, y)
        if not certain:
            continue
        sampled += 1
        found = tuple(int(channel) for channel in base_pixels[y, x])
        if found != tuple(colour):
            failures.append(f"{item['id']}: pixel {x},{y} is {found}, the list says {tuple(colour)}")
    report("marks_painted", failures, f"{sampled} boxes and marks sampled at their centres: the pixel there is the colour the list of items says")

    failures = []
    tightest = None
    for index, first in enumerate(texts):
        for second in texts[index + 1:]:
            gap_x = max(first["x0"] - second["x1"], second["x0"] - first["x1"], 0)
            gap_y = max(first["y0"] - second["y1"], second["y0"] - first["y1"], 0)
            gap = max(gap_x, gap_y)
            if tightest is None or gap < tightest[0]:
                tightest = (gap, first["id"], second["id"])
            if gap < MIN_TEXT_GAP:
                failures.append(f"{first['id']} and {second['id']} are {gap} px apart")
    report("text_gap", failures, f"closest two texts: {tightest[0]} px apart ({tightest[1]}, {tightest[2]})" if tightest else "one text")

    changed = np.any(final_pixels != base_pixels, axis=2)
    cover = np.zeros(changed.shape, dtype=bool)
    failures = []
    for item in texts:
        region = (slice(max(item["y0"], 0), max(item["y1"], 0)), slice(max(item["x0"], 0), max(item["x1"], 0)))
        cover[region] = True
        if not changed[region].any():
            failures.append(f"{item['id']} left no ink")
    stray = int((changed & ~cover).sum())
    if stray:
        failures.append(f"{stray} text pixels lie outside every recorded text box")
    report("ink_inside_text_boxes", failures, f"{int(changed.sum())} pixels changed by text, {stray} of them outside the recorded text boxes")

    flat_failures, contrast_failures = [], []
    lowest = None
    for item in texts:
        behind = base_pixels[max(item["y0"], 0):max(item["y1"], 0), max(item["x0"], 0):max(item["x1"], 0)].reshape(-1, 3)
        shades = [tuple(int(channel) for channel in shade) for shade in np.unique(behind, axis=0)] if len(behind) else []
        if len(shades) != 1:
            flat_failures.append(f"{item['id']} has {len(shades)} colours behind it")
        ratio = min((contrast(item["fill"], shade) for shade in shades), default=0.0)
        item["behind"] = shades[0] if len(shades) == 1 else shades[:6]
        item["contrast"] = round(ratio, 2)
        if lowest is None or ratio < lowest[0]:
            lowest = (ratio, item["id"])
        if ratio < MIN_CONTRAST:
            contrast_failures.append(f"{item['id']}: {ratio:.2f} to 1")
    report("flat_background", flat_failures, "the pixels behind every text, read before the text was drawn, are one flat colour")
    report("contrast", contrast_failures,
           f"lowest contrast {lowest[0]:.2f} to 1 ({lowest[1]}); floor {MIN_CONTRAST} to 1" if lowest else "no text")

    failures = []
    seen = set()
    for item in texts:
        for character in item["text"]:
            if character == " " or (item["style"], character) in seen:
                continue
            seen.add((item["style"], character))
            if glyph_missing(scene, item["style"], character):
                failures.append(f"{item['id']}: no glyph for {character!r}")
    report("glyphs", failures, f"{len(seen)} style and character pairs, each with its own glyph in the font")
    return results


# ---------- 自检：故意画错，确认每项核对真的会报错 ----------

def guard_tests():
    styles = dict(STYLES, tiny=("regular", 30))
    grey = (160, 160, 160)
    ink = COLOURS["ink"]

    def blank():
        scene = Scene(600, styles)
        scene.shape("page", "box", 0, 0, 600, 300, COLOURS["page"], None)
        return scene

    def clean(scene):
        scene.shape("card", "box", 40, 40, 560, 260, COLOURS["frame"], "page")
        scene.line("card/line", "Plain text", "body", ink, "card", 60, 60)

    def past_box(scene):
        scene.shape("card", "box", 40, 40, 300, 260, COLOURS["frame"], "page")
        scene.line("card/line", "This line is far too long", "body", ink, "card", 60, 60)

    def two_texts(scene):
        scene.line("one", "First line", "body", ink, "page", 60, 60)
        scene.line("two", "Second line", "body", ink, "page", 90, 80)

    def off_canvas(scene):
        scene.line("one", "This line leaves the picture on the right", "body", ink, "page", 60, 60)

    def faint(scene):
        scene.line("one", "Faint text", "body", grey, "page", 60, 60)

    def busy_background(scene):
        scene.shape("bar", "mark", 100, 40, 140, 200, COLOURS["A"], "page")
        scene.line("one", "Text over a bar", "body", ink, "page", 60, 60)

    def small(scene):
        scene.line("one", "Small text", "tiny", ink, "page", 60, 60)

    def two_boxes(scene):
        scene.shape("first", "box", 40, 40, 300, 200, COLOURS["frame"], "page")
        scene.shape("second", "box", 250, 100, 560, 260, COLOURS["A_tint"], "page")

    def missing_glyph(scene):
        scene.line("one", "Kyoto \u4eac\u90fd", "body", ink, "page", 60, 60)

    def circle_out_of_ring(scene):
        scene.shape("ring", "mark", 100, 100, 164, 164, COLOURS["white"], "page", form="ellipse", role="separator")
        scene.shape("disc", "mark", 120, 120, 180, 180, ink, "ring", form="ellipse")

    def invisible_mark(scene):
        scene.shape("bar", "mark", 100, 100, 300, 140, COLOURS["page"], "page")

    # 每种故意画错的版面，应当恰好触发这些核对，不多也不少
    cases = [
        ("a clean layout", clean, []),
        ("a line longer than its box", past_box, ["flat_background", "inside_parent"]),
        ("two texts on top of each other", two_texts, ["no_overlap", "text_gap"]),
        ("a line that leaves the picture", off_canvas, ["inside_canvas", "inside_parent"]),
        ("grey text on white", faint, ["contrast"]),
        ("text across a coloured bar", busy_background, ["contrast", "flat_background", "no_overlap"]),
        ("text of 30 px", small, ["text_size"]),
        ("two boxes that cross", two_boxes, ["no_overlap"]),
        ("Japanese characters the font lacks", missing_glyph, ["glyphs"]),
        ("a dot that pokes out of its ring", circle_out_of_ring, ["inside_parent"]),
        ("a white bar on a white page", invisible_mark, ["marks_visible"]),
    ]
    outcomes = []
    for name, make, expected in cases:
        scene = blank()
        make(scene)
        base, final = render(scene, 300)
        results = verify(scene, base, final, 300)
        failed = sorted(key for key, value in results.items() if not value["pass"])
        outcomes.append({"fault": name, "checks_expected_to_fail": expected, "checks_that_failed": failed,
                         "as_expected": failed == sorted(expected)})
    return outcomes


# ---------- 数据里的文字与数字 ----------

def fill(template, numbers):
    return PLACEHOLDER.sub(lambda match: numbers[match.group(1)]["shown"], template)


def written_strings(data):
    strings = list(data["text"].values())
    for sight in data["sights"]:
        strings += [sight["name"], sight["where"], sight["note"]]
    for row in data["build_rows"]:
        strings += [row["label"], row["A"]["text"], row["B"]["text"]]
    for letter in ("A", "B"):
        strings += [data["stretches"][letter]["name"]] + data["case"][letter]["for"] + data["case"][letter]["against"]
    for family in data["licence_families"]:
        strings += [family["label"], family["review"]]
    return strings


def audit_numbers(data, scene):
    allowed_words = set(data["literal_words_with_digits"])
    failures = []
    # 一：模板里直接写出的带数字的词，只能是声明过的那几个（日期、步骤号、LOD2 之类）
    for template in written_strings(data):
        for word in WORD.findall(PLACEHOLDER.sub(" ", template)):
            if any(character.isdigit() for character in word) and word not in allowed_words:
                failures.append(f"a number typed into the wording instead of taken from numbers: {word!r} in {template!r}")
    # 二：图上实际画出的每个带数字的词，都能在 numbers 的显示值里找到
    known = set(allowed_words) | {str(sight["n"]) for sight in data["sights"]}
    for row in data["numbers"].values():
        known.update(WORD.findall(row["shown"]))
    drawn = 0
    for item in scene.items:
        if item["kind"] != "text":
            continue
        for word in WORD.findall(item["text"]):
            if any(character.isdigit() for character in word):
                drawn += 1
                if word not in known:
                    failures.append(f"{item['id']} shows {word!r}, which is not in stretch-choice.json")
    # 三：每个数的显示写法要与它的数值一致，防止手工改数时只改了一半
    for key, row in data["numbers"].items():
        written, number = row["shown"], row["value"]
        clock = re.fullmatch(r"(\d+) min (\d+) s", written)
        if clock:
            agrees = abs(int(clock.group(1)) * 60 + int(clock.group(2)) - number) <= 0.5
        else:
            places = len(written.split(".")[1]) if "." in written else 0
            agrees = abs(float(written.replace(",", "")) - number) <= 0.5 * 10 ** -places + 1e-9
        if not agrees:
            failures.append(f"number {key}: shown {written!r} does not agree with value {number!r}")
    return {"pass": not failures, "failures": failures[:40],
            "detail": f"{drawn} number words drawn; each is a value from numbers or one of {len(allowed_words)} declared words; "
                      f"all {len(data['numbers'])} shown forms agree with their values"}


# ---------- 版面 ----------

def build_scene(data):
    numbers = data["numbers"]
    words = data["text"]
    setup = data["picture"]
    scene = Scene(setup["width_px"])
    width = scene.width
    left, right = MARGIN, width - MARGIN
    ink, soft, white = COLOURS["ink"], COLOURS["ink_soft"], COLOURS["white"]
    families = data["licence_families"]

    def shown(template):
        return fill(template, numbers)

    def value(key):
        return numbers[key]["value"]

    page = scene.shape("page", "box", 0, 0, width, 0, COLOURS["page"], None)

    def chip(uid, letter, x, top, size, parent, style):
        mark = scene.shape(uid, "mark", x, top, x + size, top + size, COLOURS[letter], parent)
        scene.centred(f"{uid}/letter", letter, style, white, mark)
        return mark

    def dot(uid, number, centre_x, centre_y, parent, group):
        # 白圈把圆点和底下的线分开；数字写在圆点里
        ring = scene.shape(f"{uid}/ring", "mark", centre_x - 32, centre_y - 32, centre_x + 32, centre_y + 32,
                           white, parent, form="ellipse", group=group, role="separator")
        disc = scene.shape(f"{uid}/disc", "mark", centre_x - 28, centre_y - 28, centre_x + 28, centre_y + 28,
                           ink, ring["id"], form="ellipse", group=group)
        scene.centred(f"{uid}/number", str(number), "dot", white, disc)

    def heading(uid, key, top):
        return top + scene.line(uid, shown(words[key]), "h2", ink, "page", left, top)

    def state_mark(uid, state, x, top):
        # 实心：有，且来源称其开放；半实心：只能看；空心：没有
        if state == "full":
            scene.shape(uid, "mark", x, top, x + 40, top + 40, ink, "page")
            return
        mark = scene.shape(uid, "mark", x, top, x + 40, top + 40, COLOURS["page"], "page", outline=ink, outline_width=5)
        if state == "half":
            scene.shape(f"{uid}/half", "mark", x, top, x + 20, top + 40, ink, mark["id"])

    def panel_open(uid, letter, top):
        box = scene.shape(uid, "box", left, top, right, top, COLOURS[f"{letter}_tint"], "page")
        stripe = scene.shape(f"{uid}/stripe", "mark", left, top, left + 20, top, COLOURS[letter], uid)
        return box, stripe

    def panel_close(box, stripe, bottom):
        box["y1"] = bottom
        stripe["y1"] = bottom
        return bottom

    def panel_title(uid, letter, top, chip_size):
        # 字母方块在左，名称在右；名称只有一行时与方块上下居中
        inner_left, inner_right = left + 48, right - 28
        chip(f"{uid}/chip", letter, inner_left, top, chip_size, uid, "chip")
        name = data["stretches"][letter]["name"]
        text_left = inner_left + chip_size + 24
        lines = scene.wrap(name, "h3", inner_right - text_left, balance=True)
        text_height = len(lines) * scene.line_height("h3")
        text_top = top + max(0, (chip_size - text_height) // 2)
        bottom = scene.paragraph(f"{uid}/name", name, "h3", ink, uid, text_left, inner_right, text_top, balance=True)
        return max(bottom, top + chip_size)

    # ----- 页首：两段候选 -----
    y = 64
    y += scene.line("header/kicker", shown(words["kicker"]), "kicker", soft, "page", left, y)
    y += 8
    y = scene.paragraph("header/title", shown(words["title"]), "title", ink, "page", left, right, y)
    y += 16
    y = scene.paragraph("header/lead", shown(words["lead"]), "lead", ink, "page", left, right, y)
    y += 40
    def mini_route(uid, letter, top):
        # 整条路线缩成一条细线：本段按真实位置和长度加粗上色，本段的景点画成小圆点
        x0, x1 = left + 48, right - 28
        per_metre = (x1 - x0) / value("route.length_m")
        group = f"mini{letter}"
        scene.shape(f"{uid}/mini/track", "mark", x0, top + 10, x1, top + 18, COLOURS["between"], uid, group=group)
        scene.shape(f"{uid}/mini/part", "mark", x0 + round(value(f"{letter}.start_m") * per_metre), top + 4,
                    x0 + round(value(f"{letter}.end_m") * per_metre), top + 24, COLOURS[letter], uid, group=group)
        for sight in data["sights"]:
            if sight["stretch"] == letter:
                centre = x0 + round(value(sight["pos"]) * per_metre)
                ring = scene.shape(f"{uid}/mini/sight{sight['n']}/ring", "mark", centre - 14, top, centre + 14, top + 28,
                                   white, uid, form="ellipse", group=group, role="separator")
                scene.shape(f"{uid}/mini/sight{sight['n']}/disc", "mark", centre - 10, top + 4, centre + 10, top + 24,
                            ink, ring["id"], form="ellipse", group=group)
        return top + 28

    for letter in ("A", "B"):
        uid = f"header/{letter}"
        box, stripe = panel_open(uid, letter, y)
        cursor = panel_title(uid, letter, y + 28, 84) + 14
        cursor = scene.paragraph(f"{uid}/stats", shown(words[f"stats_{letter}"]), "stat", ink, uid, left + 48, right - 28, cursor)
        cursor = mini_route(uid, letter, cursor + 18)
        y = panel_close(box, stripe, cursor + 32) + 24
    y += 4
    y = scene.paragraph("header/mini", shown(words["header_mini"]), "note", soft, "page", left, right, y) + 20
    y = scene.paragraph("header/pace", shown(words["pace_note"]), "note", soft, "page", left, right, y)

    # ----- 路线：竖着画，按真实比例 -----
    y += BLOCK_GAP
    y = heading("map/heading", "map_heading", y) + 6
    y = scene.paragraph("map/note", shown(words["map_note"]), "note", soft, "page", left, right, y) + 30
    scale = setup["route_px_per_m"]
    frame = scene.shape("map/frame", "box", left, y, right, y, COLOURS["frame"], "page")
    origin = y + 76
    axis = left + 148
    label_left, label_right = axis + 60, right - 24

    def at(metres):
        return origin + round(metres * scale)

    route = "route"
    a_end, b_start, b_end = value("A.end_m"), value("B.start_m"), value("B.end_m")
    scene.shape("map/line/between", "mark", axis - 6, at(a_end), axis + 6, at(b_start), COLOURS["between"], frame["id"], group=route)
    scene.shape("map/line/A/first", "mark", axis - 16, at(0), axis + 16, at(value("A.hollow_from_m")), COLOURS["A"], frame["id"], group=route)
    scene.shape("map/line/A/hollow", "mark", axis - 16, at(value("A.hollow_from_m")), axis + 16, at(value("A.hollow_to_m")),
                COLOURS["page"], frame["id"], outline=COLOURS["A"], outline_width=5, group=route)
    scene.shape("map/line/A/last", "mark", axis - 16, at(value("A.hollow_to_m")), axis + 16, at(a_end), COLOURS["A"], frame["id"], group=route)
    scene.shape("map/line/B", "mark", axis - 16, at(b_start), axis + 16, at(b_end), COLOURS["B"], frame["id"], group=route)
    scene.shape("map/sidebar", "mark", axis - 56, at(value("B.fine_from_m")), axis - 42, at(b_end), ink, frame["id"])
    for name, key in (("corner", "A.corner_m"), ("start_B", "B.start_m"), ("crossing", "B.crossing_m")):
        scene.shape(f"map/tick/{name}", "mark", axis + 16, at(value(key)) - 3, axis + 44, at(value(key)) + 3, ink, frame["id"], group=route)
    for sight in data["sights"]:
        dot(f"map/sight{sight['n']}", sight["n"], axis, at(value(sight["pos"])), frame["id"], route)
    for letter in ("A", "B"):
        middle = (at(value(f"{letter}.start_m")) + at(value(f"{letter}.end_m"))) // 2
        chip(f"map/chip{letter}", letter, left + 16, middle - 36, 72, frame["id"], "chip")

    def block_at(uid, string, style, colour, centre):
        # 一段标注以给定高度为中心，上下对称排开
        lines = scene.wrap(string, style, label_right - label_left)
        step = scene.line_height(style)
        top = centre - (len(lines) * step) // 2
        for index, piece in enumerate(lines):
            scene.line(f"{uid}#{index}", piece, style, colour, frame["id"], label_left, top + index * step)

    for sight in data["sights"]:
        block_at(f"map/sight{sight['n']}/label", f"{sight['name']} · {numbers[sight['pos']]['shown']} m", "strong", ink,
                 at(value(sight["pos"])))
    block_at("map/corner", shown(words["map_corner"]), "note", ink, at(value("A.corner_m")))
    block_at("map/hollow", shown(words["map_hollow"]), "strong", ink, (at(value("A.hollow_from_m")) + at(value("A.hollow_to_m"))) // 2)
    block_at("map/start_B", shown(words["map_start_B"]), "note", ink, at(b_start))
    block_at("map/crossing", shown(words["map_crossing"]), "note", ink, at(value("B.crossing_m")))
    block_at("map/fine", shown(words["map_fine"]), "note", ink, (at(value("B.crossing_m")) + at(value("sight4.pos_m"))) // 2)
    for letter, upper, lower in (("A", 0, value("A.corner_m")), ("B", b_start, value("B.crossing_m"))):
        centre = (at(upper) + at(lower)) // 2
        big, small = scene.line_height("big"), scene.line_height("body")
        top = centre - (big + small) // 2
        scene.line(f"map/length{letter}", shown(words[f"map_big_{letter}"]), "big", ink, frame["id"], label_left, top)
        scene.line(f"map/time{letter}", shown(words[f"map_small_{letter}"]), "body", ink, frame["id"], label_left, top + big)
    # "两段都不包括"的说明放在第二、第三个景点正中间
    between_lines = scene.wrap(shown(words["map_between_2"]), "note", label_right - label_left)
    between_height = scene.line_height("strong") + len(between_lines) * scene.line_height("note")
    between_top = (at(a_end) + at(value("sight3.pos_m"))) // 2 - between_height // 2
    between_top += scene.line("map/between/title", shown(words["map_between_1"]), "strong", ink, frame["id"], label_left, between_top)
    scene.paragraph("map/between/text", shown(words["map_between_2"]), "note", soft, frame["id"], label_left, label_right, between_top)
    frame["y1"] = at(value("route.length_m")) + 76
    y = frame["y1"]

    # ----- 景点落在哪里 -----
    y += BLOCK_GAP
    y = heading("sights/heading", "sights_heading", y) + 6
    y = scene.paragraph("sights/note", shown(words["sights_note"]), "note", soft, "page", left, right, y) + 30
    strip_scale = setup["strip_px_per_m"]
    strip_left = left + 72 + 24 + 28
    for letter in ("A", "B"):
        uid = f"sights/strip{letter}"
        chip(f"{uid}/chip", letter, left, y, 72, "page", "chip")
        start = value(f"{letter}.start_m")
        strip_right = strip_left + round(value(f"{letter}.length_m") * strip_scale)
        group = f"strip{letter}"
        scene.shape(f"{uid}/line", "mark", strip_left, y + 28, strip_right, y + 44, COLOURS[letter], "page", group=group)
        for sight in data["sights"]:
            if sight["stretch"] == letter:
                dot(f"{uid}/sight{sight['n']}", sight["n"], strip_left + round((value(sight["pos"]) - start) * strip_scale), y + 36, "page", group)
        y += 72 + 10
        if letter == "A":
            y += scene.line(f"{uid}/caption", shown(words["strip_A"]), "note", ink, "page", strip_left - 28, y)
        else:
            y += scene.line(f"{uid}/caption1", shown(words["strip_B_1"]), "note", ink, "page", strip_left - 28, y)
            y += scene.line(f"{uid}/caption2", shown(words["strip_B_2"]), "note", ink, "page", strip_right + 28, y, align="right")
        y += 34
    y = scene.paragraph("sights/list/note", shown(words["sight_list_note"]), "note", soft, "page", left, right, y) + 22
    for sight in data["sights"]:
        uid = f"sights/list/{sight['n']}"
        disc = scene.shape(f"{uid}/disc", "mark", left, y, left + 56, y + 56, ink, "page", form="ellipse")
        scene.centred(f"{uid}/number", str(sight["n"]), "dot", white, disc)
        bottom = scene.paragraph(f"{uid}/title", f"{sight['name']} · {shown(sight['where'])}", "strong", ink, "page", left + 76, right, y)
        if sight["note"]:
            bottom = scene.paragraph(f"{uid}/note", shown(sight["note"]), "note", soft, "page", left + 76, right, bottom)
        y = max(bottom, y + 56) + 20

    # ----- 开放照片 -----
    y += BLOCK_GAP - 20
    y = heading("photos/heading", "photos_heading", y) + 6
    y = scene.paragraph("photos/note1", shown(words["photos_note_1"]), "note", soft, "page", left, right, y) + 14
    y = scene.paragraph("photos/note2", shown(words["photos_note_2"]), "note", soft, "page", left, right, y) + 14
    y = scene.paragraph("photos/note3", shown(words["photos_note_3"]), "note_strong", ink, "page", left, right, y) + 44

    y += scene.line("photos/set1/heading", shown(words["set1_heading"]), "h3", ink, "page", left, y) + 4
    y = scene.paragraph("photos/set1/note", shown(words["set1_note"]), "note", soft, "page", left, right, y) + 26
    per_file = setup["bar_px_per_file"]
    bar_left = left + 56 + 20
    rows = [("all", shown(words["set1_all"]), "total")] + [(family["id"], f"{family['label']} · {family['review']}", family["id"]) for family in families]
    for row_id, label, key in rows:
        y += scene.line(f"photos/set1/{row_id}/label", label, "strong", ink, "page", left, y) + 6
        for letter in ("A", "B"):
            uid = f"photos/set1/{row_id}/{letter}"
            chip(f"{uid}/chip", letter, left, y, 56, "page", "chip_small")
            count = value(f"commons.{letter}.{key}")
            # 标题含 Restaurant 的文件都属于 CC0 一类，所以总数和 CC0 两行都画出浅色部分
            pale = value(f"commons.{letter}.restaurant") if row_id in ("all", "cc0pd") else 0
            solid_right = bar_left + round((count - pale) * per_file)
            bar_right = bar_left + round(count * per_file)
            if solid_right > bar_left:
                scene.shape(f"{uid}/bar", "mark", bar_left, y, solid_right, y + 56, COLOURS[letter], "page")
            if bar_right > solid_right:
                scene.shape(f"{uid}/pale", "mark", solid_right, y, bar_right, y + 56, COLOURS[f"{letter}_pale"], "page",
                            outline=COLOURS[letter], outline_width=4)
            scene.line(f"{uid}/count", numbers[f"commons.{letter}.{key}"]["shown"], "strong", ink, "page",
                       max(bar_right, bar_left) + (16 if bar_right > bar_left else 0), y + (56 - scene.line_height("strong")) // 2)
            y += 56 + 10
        y += 16
    y = scene.paragraph("photos/set1/pale", shown(words["set1_pale"]), "note", ink, "page", left, right, y) + 10
    y = scene.paragraph("photos/set1/gap", shown(words["set1_gap"]), "note", ink, "page", left, right, y) + 56

    y += scene.line("photos/set2/heading", shown(words["set2_heading"]), "h3", ink, "page", left, y) + 4
    y = scene.paragraph("photos/set2/note", shown(words["set2_note"]), "note", soft, "page", left, right, y) + 14
    y = scene.paragraph("photos/set2/people", shown(words["set2_people"]), "note", soft, "page", left, right, y) + 14
    for letter in ("A", "B"):
        y = scene.paragraph(f"photos/set2/total{letter}", shown(words[f"set2_total_{letter}"]), "strong", ink, "page", left, right, y)
    y += 26
    side, pitch, per_row = 44, 52, setup["squares_per_row"]
    for family in families:
        y += scene.line(f"photos/set2/{family['id']}/label", f"{family['label']} · {family['review']}", "strong", ink, "page", left, y) + 6
        for letter in ("A", "B"):
            uid = f"photos/set2/{family['id']}/{letter}"
            chip(f"{uid}/chip", letter, left, y, 56, "page", "chip_small")
            count = value(f"picked.{letter}.{family['id']}")
            night = value(f"picked.{letter}.{family['id']}_night")
            top = y + 6
            for index in range(count):
                x = bar_left + (index % per_row) * pitch
                square_top = top + (index // per_row) * pitch
                if index < night:
                    # 夜间照片排在最前：黑色方块加白点
                    square = scene.shape(f"{uid}/square{index}", "mark", x, square_top, x + side, square_top + side, ink, "page")
                    scene.shape(f"{uid}/square{index}/lamp", "mark", x + 14, square_top + 14, x + 30, square_top + 30, white,
                                square["id"], form="ellipse")
                else:
                    scene.shape(f"{uid}/square{index}", "mark", x, square_top, x + side, square_top + side,
                                COLOURS[f"{letter}_pale"], "page", outline=COLOURS[letter], outline_width=4)
            label = shown(f"{{picked.{letter}.{family['id']}}} · {{picked.{letter}.{family['id']}_night}} night") if count else "none"
            rows_used = max(1, -(-count // per_row))
            last_row_count = count - (rows_used - 1) * per_row
            label_x = bar_left + last_row_count * pitch + (8 if count else 0)
            label_top = top + (rows_used - 1) * pitch + (side - scene.line_height("note")) // 2
            if label_x + scene.font("note").getlength(label) > right:
                # 放不下就另起一行
                label_x, label_top, rows_used = bar_left, top + rows_used * pitch, rows_used + 1
            scene.line(f"{uid}/count", label, "note", ink, "page", label_x, label_top)
            y += max(56, 6 + rows_used * pitch) + 8
        y += 16
    y += 6 + scene.line("photos/set2/night/title", shown(words["set2_night_title"]), "note_strong", ink, "page", left, y + 6)
    for letter in ("A", "B"):
        y = scene.paragraph(f"photos/set2/night/{letter}", shown(words[f"set2_night_{letter}"]), "note", ink, "page", left, right, y)

    # ----- 今天能用什么来做 -----
    y += BLOCK_GAP
    y = heading("build/heading", "build_heading", y) + 6
    y = scene.paragraph("build/note", shown(words["build_note"]), "note", soft, "page", left, right, y) + 14
    # 图例用真的标记来画，不靠文字去形容标记的样子
    for state in ("full", "half", "empty"):
        state_mark(f"build/legend/{state}", state, left, y + 7)
        bottom = scene.paragraph(f"build/legend/{state}/text", shown(words[f"build_legend_{state}"]), "note", soft, "page",
                                 left + 60, right, y)
        y = max(bottom, y + 54) + 6
    y += 28
    for index, row in enumerate(data["build_rows"]):
        y = scene.paragraph(f"build/row{index}/label", shown(row["label"]), "strong", ink, "page", left, right, y) + 6
        for letter in ("A", "B"):
            uid = f"build/row{index}/{letter}"
            chip(f"{uid}/chip", letter, left, y, 56, "page", "chip_small")
            state = row[letter]["state"]
            text_left = bar_left
            if state != "none":
                state_mark(f"{uid}/state", state, bar_left, y + 8)
                text_left = bar_left + 40 + 20
            bottom = scene.paragraph(f"{uid}/text", shown(row[letter]["text"]), "body", ink, "page", text_left, right, y)
            y = max(bottom, y + 56) + 10
        y += 22
    y = scene.paragraph("build/both", shown(words["build_both"]), "strong", ink, "page", left, right, y)

    # ----- 赞成与反对：设计者的判断 -----
    y += BLOCK_GAP
    y = heading("case/heading", "case_heading", y) + 14
    band = scene.shape("case/tag", "box", left, y, right, y, ink, "page")
    band["y1"] = scene.paragraph("case/tag/text", shown(words["case_tag"]), "note_strong", white, band["id"], left + 28, right - 28, y + 22) + 22
    y = band["y1"] + 28
    for letter in ("A", "B"):
        uid = f"case/{letter}"
        box, stripe = panel_open(uid, letter, y)
        cursor = panel_title(uid, letter, y + 28, 72) + 18
        for side_key, sign in (("for", "+"), ("against", "\u2013")):
            cursor += scene.line(f"{uid}/{side_key}/title", shown(words[f"case_{side_key}"]), "strong", ink, uid, left + 48, cursor) + 2
            for index, sentence in enumerate(data["case"][letter][side_key]):
                scene.line(f"{uid}/{side_key}/{index}/sign", sign, "strong", ink, uid, left + 48, cursor)
                cursor = scene.paragraph(f"{uid}/{side_key}/{index}/text", shown(sentence), "body", ink, uid, left + 92, right - 28, cursor) + 4
            cursor += 16
        y = panel_close(box, stripe, cursor + 10) + 24
    y += 8
    y = scene.paragraph("case/default", shown(words["case_default"]), "strong", ink, "page", left, right, y) + 14
    y = scene.paragraph("case/pick", shown(words["case_pick"]), "body", ink, "page", left, right, y)

    # ----- 页脚 -----
    y += 72
    scene.shape("foot/rule", "mark", left, y, right, y + 4, COLOURS["between"], "page")
    y += 32
    for key in ("foot_1", "foot_2", "foot_3"):
        y = scene.paragraph(f"foot/{key}", shown(words[key]), "note", soft, "page", left, right, y) + 12
    # 高度取 6 的倍数：像素比为 2 或 3 的屏幕上，网页里的图片高度才是整数个 CSS 像素，不会被重新采样而发虚
    page["y1"] = -(-(y + 52) // 6) * 6
    return scene, page["y1"]


def scale_report(data, scene):
    # 把画出来的长度、位置、个数换算回米和张数，与数据对照
    numbers = data["numbers"]
    setup = data["picture"]
    rows = []

    def value(key):
        return numbers[key]["value"]

    def item(uid):
        return scene.lookup[uid]

    def add(what, drawn, expected, tolerance, unit):
        rows.append({"what": what, "drawn": round(drawn, 2), "data": round(expected, 2), "unit": unit,
                     "pass": abs(drawn - expected) <= tolerance})

    def tall(uid):
        return item(uid)["y1"] - item(uid)["y0"]

    scale = setup["route_px_per_m"]
    origin = item("map/line/A/first")["y0"]
    add("A on the route line", (item("map/line/A/last")["y1"] - origin) / scale, value("A.length_m"), 1.0, "m")
    add("start of the hollow part of A", (item("map/line/A/hollow")["y0"] - origin) / scale, value("A.hollow_from_m"), 1.0, "m")
    add("hollow part of A", tall("map/line/A/hollow") / scale, value("A.hollow_length_m"), 1.0, "m")
    add("part in neither choice", tall("map/line/between") / scale, value("between.length_m"), 1.0, "m")
    add("start of B", (item("map/line/B")["y0"] - origin) / scale, value("B.start_m"), 1.0, "m")
    add("B on the route line", tall("map/line/B") / scale, value("B.length_m"), 1.0, "m")
    add("finer-model bar", tall("map/sidebar") / scale, value("B.fine_length_m"), 1.0, "m")
    add("end of the finer-model bar", (item("map/sidebar")["y1"] - origin) / scale, value("B.end_m"), 1.0, "m")
    for sight in data["sights"]:
        disc = item(f"map/sight{sight['n']}/disc")
        add(f"sight {sight['n']} on the route line", ((disc["y0"] + disc["y1"]) / 2 - origin) / scale, value(sight["pos"]), 1.0, "m")
    for letter in ("A", "B"):
        track, part = item(f"header/{letter}/mini/track"), item(f"header/{letter}/mini/part")
        per_metre = (track["x1"] - track["x0"]) / value("route.length_m")
        add(f"start of {letter} on its small bar", (part["x0"] - track["x0"]) / per_metre, value(f"{letter}.start_m"), 1.5, "m")
        add(f"{letter} on its small bar", (part["x1"] - part["x0"]) / per_metre, value(f"{letter}.length_m"), 1.5, "m")
        for sight in data["sights"]:
            if sight["stretch"] == letter:
                disc = item(f"header/{letter}/mini/sight{sight['n']}/disc")
                add(f"sight {sight['n']} on the small bar of {letter}", ((disc["x0"] + disc["x1"]) / 2 - track["x0"]) / per_metre,
                    value(sight["pos"]), 1.5, "m")
    strip = setup["strip_px_per_m"]
    for letter in ("A", "B"):
        line = item(f"sights/strip{letter}/line")
        add(f"strip {letter}", (line["x1"] - line["x0"]) / strip, value(f"{letter}.length_m"), 1.0, "m")
        for sight in data["sights"]:
            if sight["stretch"] == letter:
                disc = item(f"sights/strip{letter}/sight{sight['n']}/disc")
                add(f"sight {sight['n']} on strip {letter}", ((disc["x0"] + disc["x1"]) / 2 - line["x0"]) / strip,
                    value(sight["pos"]) - value(f"{letter}.start_m"), 1.0, "m")
    per_file = setup["bar_px_per_file"]
    for row_id, key in [("all", "total")] + [(family["id"], family["id"]) for family in data["licence_families"]]:
        for letter in ("A", "B"):
            uid = f"photos/set1/{row_id}/{letter}"
            solid, pale = scene.lookup.get(f"{uid}/bar"), scene.lookup.get(f"{uid}/pale")
            wide = sum(part["x1"] - part["x0"] for part in (solid, pale) if part)
            add(f"bar '{row_id}' of {letter}", wide / per_file, value(f"commons.{letter}.{key}"), 0.5, "files")
            if row_id in ("all", "cc0pd"):
                add(f"pale part of bar '{row_id}' of {letter}", (pale["x1"] - pale["x0"]) / per_file if pale else 0,
                    value(f"commons.{letter}.restaurant"), 0.5, "files")
    for family in data["licence_families"]:
        for letter in ("A", "B"):
            prefix = f"photos/set2/{family['id']}/{letter}/square"
            drawn = [entry["id"] for entry in scene.items if entry["id"].startswith(prefix)]
            add(f"squares '{family['id']}' of {letter}", sum(1 for uid in drawn if not uid.endswith("/lamp")),
                value(f"picked.{letter}.{family['id']}"), 0, "photographs")
            add(f"night squares '{family['id']}' of {letter}", sum(1 for uid in drawn if uid.endswith("/lamp")),
                value(f"picked.{letter}.{family['id']}_night"), 0, "photographs")
    return rows


def palette_report():
    rows = []
    for name, first, second in (("A against B", "A", "B"), ("pale A against pale B", "A_pale", "B_pale"),
                                ("A against its pale part", "A", "A_pale"), ("B against its pale part", "B", "B_pale"),
                                ("day square of A against night square", "A_pale", "ink"),
                                ("day square of B against night square", "B_pale", "ink"),
                                ("middle of the route against A", "between", "A"), ("middle of the route against B", "between", "B"),
                                ("dark marks against A", "ink", "A"), ("dark marks against B", "ink", "B")):
        distances = {vision: round(colour_distance(COLOURS[first], COLOURS[second], vision), 1) for vision in VISION}
        rows.append({"pair": name, "oklab_distance_x100": distances,
                     "pass": distances["normal"] >= 15 and min(distances.values()) >= 8})
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=str(DATA_FILE))
    parser.add_argument("--picture", default=str(PICTURE_FILE))
    parser.add_argument("--proof", default=str(PROOF_FILE))
    args = parser.parse_args()

    data = json.loads(Path(args.data).read_text(encoding="utf-8"))
    guards = guard_tests()
    scene, height = build_scene(data)
    base, final = render(scene, height)
    results = verify(scene, base, final, height)
    results["numbers_from_data"] = audit_numbers(data, scene)
    scale = scale_report(data, scene)
    results["marks_match_data"] = {
        "pass": all(row["pass"] for row in scale), "failures": [row["what"] for row in scale if not row["pass"]],
        "detail": f"{len(scale)} lengths, positions and counts read back from the drawn marks agree with the data "
                  "(within 1 m on the route line and the strips, 1.5 m on the small bars, half a file on the photograph bars, "
                  "exactly for the squares)"}
    palette = palette_report()
    results["palette"] = {"pass": all(row["pass"] for row in palette), "failures": [row["pair"] for row in palette if not row["pass"]],
                          "detail": "OKLab distance x100 for normal sight and three simulated colour-vision types; floors 15 and 8. "
                                    "A and B also carry their letters, so colour never stands alone."}
    results["guards"] = {"pass": all(row["as_expected"] for row in guards),
                         "failures": [row["fault"] for row in guards if not row["as_expected"]],
                         "detail": f"{len(guards)} deliberately broken layouts; each check that should fail did fail"}

    final.save(args.picture, optimize=True)
    with Image.open(args.picture) as saved:
        same = saved.size == final.size and np.array_equal(np.asarray(saved.convert("RGB")), np.asarray(final))
    results["saved_file"] = {"pass": bool(same), "failures": [] if same else ["the saved file differs from the checked picture"],
                             "detail": "the PNG read back from disk is pixel for pixel the picture that was checked"}

    texts = [item for item in scene.items if item["kind"] == "text"]
    styles_used = {}
    for item in texts:
        styles_used.setdefault(item["style"], {"px": item["size"], "lines": 0})["lines"] += 1
    passed = all(result["pass"] for result in results.values())
    proof = {
        "picture": {
            "file": Path(args.picture).name,
            "width_px": final.size[0],
            "height_px": final.size[1],
            "sha256": hashlib.sha256(Path(args.picture).read_bytes()).hexdigest(),
            "bytes": Path(args.picture).stat().st_size,
        },
        "all_checks_pass": passed,
        "smallest_text_px": min(item["size"] for item in texts),
        "counts": {
            "boxes": sum(1 for item in scene.items if item["kind"] == "box"),
            "marks": sum(1 for item in scene.items if item["kind"] == "mark"),
            "text_lines": len(texts),
        },
        "styles_used": styles_used,
        "checks": results,
        "marks_against_data": scale,
        "palette": palette,
        "guard_tests": guards,
        "who_has_looked": "Nobody. These checks are numbers and code only.",
        "items": [
            {key: item[key] for key in ("id", "kind", "form", "x0", "y0", "x1", "y1", "parent", "group", "text", "style",
                                        "size", "fill", "behind", "contrast") if key in item}
            for item in scene.items
        ],
    }
    Path(args.proof).write_text(json.dumps(proof, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")

    print(f"{Path(args.picture).name}: {final.size[0]} x {final.size[1]} px, {proof['counts']}")
    for name, result in results.items():
        print(f"  {'pass' if result['pass'] else 'FAIL'}  {name}: {result['detail']}")
        for failure in result["failures"]:
            print(f"        {failure}")
    if not passed:
        sys.exit(1)


if __name__ == "__main__":
    main()
