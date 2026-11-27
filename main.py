#!/usr/bin/env python3
"""Meme Sprint 3: AI Agent Goes Rogue — entry generator (v1).

Writes one deterministic 1024x1024 PNG meme to /output/entry.png using
only the Python standard library. All text is drawn from glyph bitmaps
baked into this file (rasterised once at build time from DejaVu Sans),
so the program needs no fonts, no Pillow and no network in the sandbox.

Gate (competition.yaml): whole PNG, <= 1 MiB, <= 1024x1024 px.
The program self-validates those caps before exiting 0.
"""
import hashlib
import os
import struct
import sys
import zlib

W, H = 1024, 1024
OUT = "/output/entry.png"
MAX_BYTES = 1_048_576

# Palette
BG = (14, 19, 32)
PANEL = (24, 32, 54)
BAR_TEXT = (138, 148, 168)
WHITE = (242, 245, 250)
GREEN = (62, 207, 110)
RED = (255, 82, 82)
MUTED = (154, 167, 189)
DIVIDER = (42, 53, 80)
TRACK = (42, 53, 80)
DOT_R, DOT_Y, DOT_G = (255, 95, 86), (255, 189, 46), (39, 201, 63)

GLYPHS = {
    (84, ' '): (29, 84, 29, ['00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000', '00000000']),
    (84, 'A'): (65, 61, 65, ['0000003ffff800000', '0000007ffffc00000', '0000007ffffc00000', '0000007ffffc00000', '000000fffffe00000', '000000fffffe00000', '000000fffffe00000', '000001ffffff00000', '000001ffffff00000', '000003ffffff80000', '000003ffffff80000', '000003ffffff80000', '000007ffffffc0000', '000007ffffffc0000', '000007ffffffc0000', '00000fffefffe0000', '00000fffefffe0000', '00000fffc7ffe0000', '00001fffc7fff0000', '00001fffc7fff0000', '00003fff83fff8000', '00003fff83fff8000', '00003fff83fff8000', '00007fff01fffc000', '00007fff01fffc000', '00007fff01fffc000', '0000fffe00fffe000', '0000fffe00fffe000', '0001fffe00ffff000', '0001fffc007fff000', '0001fffc007fff000', '0003fff8003fff800', '0003fff8003fff800', '0003fff8003fff800', '0007fff0001fffc00', '0007fff0001fffc00', '000ffff0001fffe00', '000fffe0000fffe00', '000fffffffffffe00', '001ffffffffffff00', '001ffffffffffff00', '001ffffffffffff00', '003ffffffffffff80', '003ffffffffffff80', '007ffffffffffffc0', '007ffffffffffffc0', '007ffffffffffffc0', '00fffffffffffffe0', '00fffffffffffffe0', '00fffe000000fffe0', '01fffe000000ffff0', '01fffc0000007fff0', '03fffc0000007fff0', '03fffc0000007fff8', '03fff80000003fff8', '07fff80000003fffc', '07fff80000003fffc', '07fff00000001fffc', '0ffff00000001fffe', '0ffff00000001fffe', '0ffff00000000fffe']),
    (84, 'E'): (45, 61, 57, ['0ffffffffffc', '0ffffffffffc', '0ffffffffffc', '0ffffffffffc', '0ffffffffffc', '0ffffffffffc', '0ffffffffffc', '0ffffffffffc', '0ffffffffffc', '0ffffffffffc', '0ffffffffffc', '0ffffffffffc', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffffffffff8', '0ffffffffff8', '0ffffffffff8', '0ffffffffff8', '0ffffffffff8', '0ffffffffff8', '0ffffffffff8', '0ffffffffff8', '0ffffffffff8', '0ffffffffff8', '0ffffffffff8', '0ffffffffff8', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffff0000000', '0ffffffffffe', '0ffffffffffe', '0ffffffffffe', '0ffffffffffe', '0ffffffffffe', '0ffffffffffe', '0ffffffffffe', '0ffffffffffe', '0ffffffffffe', '0ffffffffffe', '0ffffffffffe', '0ffffffffffe']),
    (84, 'G'): (59, 63, 69, ['0000000ffff0000', '000001ffffff800', '00000ffffffff80', '00003ffffffffe0', '0000ffffffffff8', '0003ffffffffffc', '0007ffffffffffc', '001fffffffffffc', '003fffffffffffc', '007fffffffffffc', '00ffffffffffffc', '01ffffff001fffc', '01fffff80001ffc', '03ffffc000003fc', '07ffff80000007c', '07ffff00000001c', '0ffffe000000008', '0ffffc000000000', '1ffff8000000000', '1ffff0000000000', '1ffff0000000000', '3fffe0000000000', '3fffe0000000000', '3fffe0000000000', '3fffc0000000000', '3fffc0000000000', '7fffc0000000000', '7fffc0000000000', '7fffc0001ffffff', '7fffc0001ffffff', '7fffc0001ffffff', '7fffc0001ffffff', '7fffc0001ffffff', '7fffc0001ffffff', '7fffc0001ffffff', '7fffc0001ffffff', '7fffc0001ffffff', '3fffc0001ffffff', '3fffc0001ffffff', '3fffe0000007fff', '3fffe0000007fff', '3fffe0000007fff', '1ffff0000007fff', '1ffff0000007fff', '1ffff8000007fff', '0ffffc000007fff', '0ffffc000007fff', '07fffe000007fff', '07ffff800007fff', '03ffffc00007fff', '01fffff00007fff', '01ffffff003ffff', '00fffffffffffff', '007ffffffffffff', '003ffffffffffff', '001ffffffffffff', '000ffffffffffff', '0003fffffffffff', '0001ffffffffffc', '00007ffffffffe0', '00000ffffffff00', '000003ffffff000', '0000001fffe0000']),
    (84, 'I'): (17, 61, 31, ['0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff', '0ffff']),
    (84, 'M'): (69, 61, 84, ['0fffff0000001fffff', '0fffff8000001fffff', '0fffff8000001fffff', '0fffff8000003fffff', '0fffffc000003fffff', '0fffffc000007fffff', '0fffffe000007fffff', '0fffffe00000ffffff', '0ffffff00000ffffff', '0ffffff00000ffffff', '0ffffff00001ffffff', '0ffffff80001ffffff', '0ffffff80003ffffff', '0ffffffc0003ffffff', '0ffffffc0007ffffff', '0ffffffe0007ffffff', '0ffffffe0007ffffff', '0ffffffe000fffffff', '0fffefff000fff7fff', '0fffefff001fff7fff', '0fffefff801ffe7fff', '0fffe7ff803ffe7fff', '0fffe7ffc03ffc7fff', '0fffe3ffc03ffc7fff', '0fffe3ffc07ff87fff', '0fffe1ffe07ff87fff', '0fffe1ffe0fff87fff', '0fffe1fff0fff07fff', '0fffe0fff1fff07fff', '0fffe0fff9ffe07fff', '0fffe07ff9ffe07fff', '0fffe07ffbffc07fff', '0fffe03fffffc07fff', '0fffe03fffffc07fff', '0fffe03fffff807fff', '0fffe01fffff807fff', '0fffe01fffff007fff', '0fffe00fffff007fff', '0fffe00ffffe007fff', '0fffe007fffe007fff', '0fffe007fffe007fff', '0fffe007fffc007fff', '0fffe003fffc007fff', '0fffe003fff8007fff', '0fffe001fff8007fff', '0fffe001fff0007fff', '0fffe000fff0007fff', '0fffe000fff0007fff', '0fffe0007fe0007fff', '0fffe0000000007fff', '0fffe0000000007fff', '0fffe0000000007fff', '0fffe0000000007fff', '0fffe0000000007fff', '0fffe0000000007fff', '0fffe0000000007fff', '0fffe0000000007fff', '0fffe0000000007fff', '0fffe0000000007fff', '0fffe0000000007fff', '0fffe0000000007fff']),
    (84, 'N'): (56, 61, 70, ['7fffe000007fff', '7fffe000007fff', '7ffff000007fff', '7ffff000007fff', '7ffff800007fff', '7ffff800007fff', '7ffffc00007fff', '7ffffc00007fff', '7ffffe00007fff', '7ffffe00007fff', '7fffff00007fff', '7fffff80007fff', '7fffff80007fff', '7fffffc0007fff', '7fffffc0007fff', '7fffffe0007fff', '7fffffe0007fff', '7ffffff0007fff', '7ffffff0007fff', '7ffffff8007fff', '7ffffff8007fff', '7fff7ffc007fff', '7fff7ffc007fff', '7fff3ffe007fff', '7fff3ffe007fff', '7fff1fff007fff', '7fff0fff807fff', '7fff0fff807fff', '7fff07ffc07fff', '7fff07ffc07fff', '7fff03ffe07fff', '7fff03ffe07fff', '7fff01fff07fff', '7fff01fff07fff', '7fff00fff87fff', '7fff00fff87fff', '7fff007ffc7fff', '7fff007ffc7fff', '7fff003ffe7fff', '7fff003ffe7fff', '7fff001fff7fff', '7fff000fffffff', '7fff000fffffff', '7fff0007ffffff', '7fff0007ffffff', '7fff0003ffffff', '7fff0003ffffff', '7fff0001ffffff', '7fff0001ffffff', '7fff0000ffffff', '7fff0000ffffff', '7fff00007fffff', '7fff00007fffff', '7fff00003fffff', '7fff00003fffff', '7fff00001fffff', '7fff00001fffff', '7fff00000fffff', '7fff000007ffff', '7fff000007ffff', '7fff000003ffff']),
    (84, 'T'): (57, 61, 57, ['1ffffffffffffff', '1ffffffffffffff', '1ffffffffffffff', '1ffffffffffffff', '1ffffffffffffff', '1ffffffffffffff', '1ffffffffffffff', '1ffffffffffffff', '1ffffffffffffff', '1ffffffffffffff', '1ffffffffffffff', '1ffffffffffffff', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000', '000000ffff00000']),
    (84, 'Y'): (63, 61, 61, ['7fffe0000003fffe', '3fffe0000007fffe', '1ffff0000007fffc', '1ffff800000ffff8', '0ffff800001ffff8', '07fffc00001ffff0', '07fffe00003fffe0', '03fffe00007fffe0', '01ffff00007fffc0', '01ffff8000ffff80', '00ffff8000ffff80', '007fffc001ffff00', '007fffe003fffe00', '003fffe003fffe00', '001ffff007fffc00', '001ffff00ffff800', '000ffff80ffff800', '0007fffc1ffff000', '0007fffc3fffe000', '0003fffe3fffe000', '0001ffff7fffc000', '0001ffffffff8000', '0000ffffffff8000', '00007fffffff0000', '00007fffffff0000', '00003ffffffe0000', '00001ffffffc0000', '00001ffffffc0000', '00000ffffff80000', '000007fffff00000', '000007fffff00000', '000003ffffe00000', '000001ffffc00000', '000001ffffc00000', '000000ffff800000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000', '000000ffff000000']),
    (84, 'O'): (64, 63, 71, ['0000007ffe000000', '00000fffffe00000', '00007ffffffc0000', '0001ffffffff0000', '0007ffffffffc000', '000fffffffffe000', '001ffffffffff800', '007ffffffffffc00', '00fffffffffffe00', '00ffffffffffff00', '01ffffffffffff80', '03fffff01fffffc0', '07ffff8003ffffc0', '07fffe0000ffffe0', '0ffffc00007fffe0', '1ffff800003ffff0', '1ffff000001ffff0', '1ffff000000ffff8', '3fffe000000ffff8', '3fffe0000007fffc', '3fffc0000007fffc', '7fffc0000007fffc', '7fffc0000003fffc', '7fff80000003fffe', '7fff80000003fffe', '7fff80000003fffe', 'ffff80000001fffe', 'ffff80000001fffe', 'ffff80000001fffe', 'ffff80000001fffe', 'ffff80000001fffe', 'ffff80000001fffe', 'ffff80000001fffe', 'ffff80000001fffe', 'ffff80000001fffe', 'ffff80000001fffe', 'ffff80000001fffe', '7fff80000003fffe', '7fff80000003fffe', '7fff80000003fffe', '7fffc0000003fffc', '7fffc0000007fffc', '3fffc0000007fffc', '3fffe0000007fffc', '3fffe000000ffff8', '1ffff000000ffff8', '1ffff000001ffff0', '1ffff800003ffff0', '0ffffc00007fffe0', '07fffe0000ffffe0', '07ffff8003ffffc0', '03fffff01fffffc0', '01ffffffffffff80', '01ffffffffffff00', '00fffffffffffe00', '007ffffffffffc00', '001ffffffffff800', '000fffffffffe000', '0007ffffffffc000', '0001ffffffff0000', '00007ffffffc0000', '00000fffffe00000', '0000007ffe000000']),
    (84, 'R'): (56, 61, 65, ['7fffffff800000', '7ffffffff80000', '7fffffffff0000', '7fffffffffc000', '7fffffffffe000', '7ffffffffff000', '7ffffffffff800', '7ffffffffffc00', '7ffffffffffc00', '7ffffffffffe00', '7ffffffffffe00', '7fff801fffff00', '7fff8003ffff00', '7fff8001ffff00', '7fff8001ffff00', '7fff8000ffff00', '7fff8000ffff00', '7fff8000ffff00', '7fff8000ffff00', '7fff8000ffff00', '7fff8000ffff00', '7fff8000ffff00', '7fff8000fffe00', '7fff8001fffe00', '7fff8001fffe00', '7fff8003fffc00', '7fff801ffff800', '7ffffffffff800', '7ffffffffff000', '7fffffffffe000', '7fffffffff8000', '7ffffffffe0000', '7ffffffff80000', '7ffffffffe0000', '7fffffffff8000', '7fffffffffc000', '7fffffffffe000', '7ffffffffff000', '7fff80fffff000', '7fff801ffff800', '7fff800ffffc00', '7fff8007fffc00', '7fff8003fffe00', '7fff8003fffe00', '7fff8001ffff00', '7fff8001ffff00', '7fff8000ffff80', '7fff8000ffff80', '7fff80007fffc0', '7fff80007fffc0', '7fff80003fffe0', '7fff80003fffe0', '7fff80001ffff0', '7fff80001ffff0', '7fff80000ffff8', '7fff80000ffff8', '7fff800007fffc', '7fff800007fffc', '7fff800003fffe', '7fff800003fffe', '7fff800001ffff']),
    (84, 'U'): (54, 62, 68, ['1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000ffff', '1fffe00000fffe', '1fffe00001fffe', '1fffe00001fffe', '1fffe00001fffe', '1fffe00001fffe', '1fffe00001fffe', '1ffff00003fffe', '0ffff00003fffe', '0ffff80007fffc', '0ffffc000ffffc', '07fffe001ffffc', '07ffffc07ffff8', '03fffffffffff8', '03fffffffffff0', '01fffffffffff0', '01ffffffffffe0', '00ffffffffffc0', '007fffffffff80', '003fffffffff00', '001ffffffffe00', '0007fffffff800', '0001ffffffe000', '00003fffff8000', '000003fff00000']),
    (84, 'W'): (88, 61, 93, ['7fff000007fff000007fff', '7fff00000ffff000007fff', '7fff00000ffff80000ffff', '7fff80000ffff80000fffe', '3fff80000ffff80000fffe', '3fff80001ffff80000fffe', '3fff80001ffffc0001fffe', '3fff80001ffffc0001fffc', '3fffc0001ffffc0001fffc', '1fffc0003ffffc0001fffc', '1fffc0003ffffc0003fffc', '1fffc0003ffffe0003fff8', '1fffe0003ffffe0003fff8', '0fffe0007ffffe0003fff8', '0fffe0007ffffe0007fff8', '0fffe0007fffff0007fff0', '0ffff0007ff7ff0007fff0', '07fff0007ff7ff0007fff0', '07fff000ffe7ff0007fff0', '07fff000ffe7ff800fffe0', '07fff800ffe3ff800fffe0', '03fff800ffe3ff800fffe0', '03fff801ffc3ff800fffe0', '03fff801ffc3ffc01fffe0', '03fffc01ffc1ffc01fffc0', '01fffc01ffc1ffc01fffc0', '01fffc03ffc1ffc01fffc0', '01fffc03ff81ffe03fffc0', '01fffe03ff80ffe03fff80', '01fffe03ff80ffe03fff80', '00fffe07ff80ffe03fff80', '00fffe07ff00ffe07fff80', '00fffe07ff00fff07fff00', '00ffff07ff007ff07fff00', '007fff0fff007ff07fff00', '007fff0ffe007ff0ffff00', '007fff0ffe007ff8fffe00', '007fff8ffe003ff8fffe00', '003fff8ffe003ff8fffe00', '003fff9ffc003ff8fffe00', '003fff9ffc003ffdfffe00', '003fffdffc001ffdfffc00', '001fffdffc001ffdfffc00', '001ffffff8001ffffffc00', '001ffffff8001ffffffc00', '001ffffff8000ffffff800', '000ffffff8000ffffff800', '000ffffff8000ffffff800', '000ffffff0000ffffff800', '000ffffff00007fffff000', '000ffffff00007fffff000', '0007fffff00007fffff000', '0007ffffe00007fffff000', '0007ffffe00003ffffe000', '0007ffffe00003ffffe000', '0003ffffe00003ffffe000', '0003ffffc00003ffffe000', '0003ffffc00003ffffc000', '0003ffffc00001ffffc000', '0001ffffc00001ffffc000', '0001ffff800001ffffc000']),
    (44, ' '): (15, 44, 15, ['0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000', '0000']),
    (44, '%'): (42, 33, 44, ['00fc0003e00', '03ff0003e00', '0fffc007c00', '0fffc007800', '1f87e00f800', '1f87e01f000', '1f03e01f000', '3f03f03e000', '3f03f07c000', '3f03f07c000', '1f03e0f8000', '1f87e0f8000', '1f87e1f0000', '0fffc3e0000', '0fff83e0000', '03ff07c0000', '00fc0780fe0', '00000f83ff0', '00001f07ffc', '00001f0fffc', '00003e1fc7e', '00003c1f83e', '00007c1f03f', '0000f83f03f', '0000f83f03f', '0001f03f03f', '0001e01f03f', '0003e01f83e', '0007c01fc7e', '0007c00fffc', '000f8007ffc', '001f0003ff0', '001f0000fe0']),
    (44, '4'): (28, 32, 31, ['0007fe0', '0007fe0', '000ffe0', '001ffe0', '001ffe0', '003ffe0', '007ffe0', '007ffe0', '00fdfe0', '01f9fe0', '01f9fe0', '03f1fe0', '07e1fe0', '07e1fe0', '0fc1fe0', '1f81fe0', '1f81fe0', '3f01fe0', '7e01fe0', '7e01fe0', '7ffffff', '7ffffff', '7ffffff', '7ffffff', '7ffffff', '7ffffff', '0001fe0', '0001fe0', '0001fe0', '0001fe0', '0001fe0', '0001fe0']),
    (44, '6'): (27, 33, 31, ['000ff80', '003fff0', '00ffff8', '01ffff8', '03ffff8', '07ffff8', '0ffe078', '0ff8008', '1ff0000', '1fe0000', '1fc0000', '3fc7f00', '3fdffc0', '3fffff0', '3fffff8', '3fffffc', '3fffffc', '3ff87fe', '3ff03fe', '3fe01fe', '3fe01fe', '3fe01fe', '3fe01fe', '3fe01fe', '1fe01fe', '1ff03fe', '0ff87fc', '0fffffc', '07ffff8', '03ffff0', '01fffe0', '00fffc0', '001fe00']),
    (44, '7'): (26, 32, 31, ['1fffffe', '1fffffe', '1fffffe', '1fffffe', '1fffffe', '1fffffe', '00003fc', '00003fc', '00007f8', '00007f8', '0000ff8', '0000ff0', '0001ff0', '0001fe0', '0003fe0', '0003fc0', '0003fc0', '0007f80', '0007f80', '000ff00', '000ff00', '001fe00', '001fe00', '003fe00', '003fc00', '007fc00', '007f800', '007f800', '00ff000', '00ff000', '01fe000', '01fe000']),
    (44, '8'): (26, 33, 31, ['003ff80', '01fffe0', '03ffff8', '07ffffc', '0fffffc', '0fffffe', '1ff83fe', '1ff01fe', '1fe01fe', '1fe01fe', '0ff01fe', '0ff83fc', '07ffffc', '03ffff0', '00fffc0', '01fffe0', '03ffff8', '07ffffc', '0ff83fe', '1ff01fe', '1fe00ff', '1fe00ff', '1fe00ff', '1fe00ff', '1fe00ff', '1ff01ff', '1ff83fe', '1fffffe', '0fffffe', '07ffffc', '03ffff8', '01fffe0', '003ff00']),
    (44, 'A'): (34, 32, 34, ['0003ff000', '0007ff800', '0007ff800', '0007ff800', '000fffc00', '000fffc00', '000fffc00', '001fffe00', '001fffe00', '003fcff00', '003fcff00', '003fcff00', '007f87f80', '007f87f80', '007f87f80', '00ff03fc0', '00ff03fc0', '00ff03fe0', '01fe01fe0', '01fe01fe0', '03ffffff0', '03ffffff0', '03ffffff0', '07ffffff8', '07ffffff8', '07ffffff8', '0ff0003fc', '0ff0003fc', '1ff0003fe', '1fe0001fe', '1fe0001fe', '3fe0001ff']),
    (44, 'B'): (27, 32, 34, ['7fffe00', '7ffffc0', '7fffff0', '7fffff8', '7fffff8', '7fffffc', '7f80ffc', '7f807fc', '7f803fc', '7f803fc', '7f807fc', '7f80ffc', '7fffff8', '7fffff0', '7ffffc0', '7fffff0', '7fffff8', '7fffffc', '7f807fe', '7f803fe', '7f801fe', '7f801fe', '7f801fe', '7f801fe', '7f803fe', '7f807fe', '7fffffe', '7fffffc', '7fffffc', '7fffff8', '7ffffe0', '7ffff00']),
    (44, 'E'): (23, 32, 30, ['7ffffe', '7ffffe', '7ffffe', '7ffffe', '7ffffe', '7ffffe', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7ffffe', '7ffffe', '7ffffe', '7ffffe', '7ffffe', '7ffffe', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7fffff', '7fffff', '7fffff', '7fffff', '7fffff', '7fffff']),
    (44, 'F'): (23, 32, 30, ['7ffffe', '7ffffe', '7ffffe', '7ffffe', '7ffffe', '7ffffe', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7ffffe', '7ffffe', '7ffffe', '7ffffe', '7ffffe', '7ffffe', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000', '7f8000']),
    (44, 'G'): (31, 33, 36, ['0003ff80', '003ffff8', '00fffffe', '01fffffe', '03fffffe', '07fffffe', '0fff80fe', '1ffc001e', '1ff80002', '3ff00000', '3fe00000', '3fe00000', '3fc00000', '7fc00000', '7fc00000', '7fc01fff', '7fc01fff', '7fc01fff', '7fc01fff', '7fc01fff', '7fc01fff', '3fe000ff', '3fe000ff', '3ff000ff', '1ff800ff', '1ffc00ff', '0fff01ff', '07ffffff', '03ffffff', '01ffffff', '00fffffe', '003ffff0', '0007ff00']),
    (44, 'N'): (29, 32, 37, ['1ff800ff', '1ff800ff', '1ffc00ff', '1ffc00ff', '1ffe00ff', '1ffe00ff', '1fff00ff', '1fff00ff', '1fff80ff', '1fff80ff', '1fffc0ff', '1fefc0ff', '1fefe0ff', '1fe7f0ff', '1fe7f0ff', '1fe3f8ff', '1fe3f8ff', '1fe1fcff', '1fe1fcff', '1fe0feff', '1fe0feff', '1fe07fff', '1fe07fff', '1fe03fff', '1fe03fff', '1fe01fff', '1fe00fff', '1fe00fff', '1fe007ff', '1fe007ff', '1fe003ff', '1fe003ff']),
    (44, 'O'): (34, 33, 37, ['0003ff000', '001fffe00', '007ffff80', '00fffffc0', '03fffffe0', '03ffffff0', '07ff07ff8', '0ffc01ff8', '0ff800ffc', '1ff0007fc', '1ff0007fc', '1ff0003fe', '3fe0003fe', '3fe0003fe', '3fe0003fe', '3fe0001fe', '3fe0001fe', '3fe0001fe', '3fe0003fe', '3fe0003fe', '3fe0003fe', '1ff0003fe', '1ff0007fc', '1ff0007fc', '0ff800ffc', '0ffc01ff8', '07ff07ff8', '03ffffff0', '03fffffe0', '00fffffc0', '007ffff80', '001fffe00', '0003ff000']),
    (44, 'R'): (29, 32, 34, ['1ffff800', '1fffff00', '1fffff80', '1fffffc0', '1fffffe0', '1fffffe0', '1fe03ff0', '1fe01ff0', '1fe01ff0', '1fe00ff0', '1fe00ff0', '1fe01ff0', '1fe01fe0', '1fe03fe0', '1fffffc0', '1fffff80', '1ffffe00', '1ffffe00', '1fffff80', '1fffff80', '1fe0ffc0', '1fe07fe0', '1fe03fe0', '1fe01ff0', '1fe01ff0', '1fe00ff8', '1fe00ff8', '1fe007fc', '1fe007fc', '1fe003fe', '1fe003fe', '1fe001ff']),
    (44, 'T'): (30, 32, 30, ['3fffffff', '3fffffff', '3fffffff', '3fffffff', '3fffffff', '3fffffff', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800', '0007f800']),
    (44, 'U'): (28, 32, 36, ['ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff001ff', 'ff801ff', 'ff801fe', '7f801fe', '7fc03fe', '7fe0ffc', '3fffffc', '3fffff8', '1fffff8', '0ffffe0', '03fffc0', '007fe00']),
    (44, 'W'): (47, 32, 49, ['7f800ff001fe', '3fc00ff801fe', '3fc00ff801fe', '3fc01ff803fc', '3fc01ff803fc', '1fe01ffc03fc', '1fe01ffc03fc', '1fe03ffc07f8', '1fe03ffc07f8', '0ff03f7e07f8', '0ff03f7e07f8', '0ff07e7e0ff8', '0ff07e7e0ff0', '0ff87e3f0ff0', '07f87e3f0ff0', '07f87c3f0ff0', '07f8fc3f1fe0', '07f8fc1f1fe0', '03fcfc1f9fe0', '03fcfc1f9fe0', '03fdf81fbfc0', '03fdf81fbfc0', '01fff80fffc0', '01fff80fffc0', '01fff00fff80', '01fff00fff80', '00fff007ff80', '00fff007ff80', '00ffe007ff00', '00ffe007ff00', '007fe003ff00', '007fe003ff00']),
    (44, 'a'): (26, 25, 30, ['00fff00', '07fffe0', '07ffff0', '07ffff8', '07ffffc', '07807fc', '04001fe', '00001fe', '00001fe', '007fffe', '01ffffe', '07ffffe', '0fffffe', '0fffffe', '1ff81fe', '1fe01fe', '1fe01fe', '1fe01fe', '1fe03fe', '1ff0ffe', '0fffffe', '0fffffe', '07ffdfe', '03ff9fe', '00fe1fe']),
    (44, 'd'): (26, 33, 32, ['00000ff', '00000ff', '00000ff', '00000ff', '00000ff', '00000ff', '00000ff', '00000ff', '007e0ff', '01ff8ff', '03ffeff', '07fffff', '0ffffff', '1ffffff', '1ff87ff', '1ff01ff', '3fe01ff', '3fc00ff', '3fc00ff', '3fc00ff', '3fc00ff', '3fc00ff', '3fc00ff', '3fc00ff', '3fe01ff', '1fe01ff', '1ff87ff', '1ffffff', '0ffffff', '07fffff', '03ffeff', '01ffcff', '007e0ff']),
    (44, 'e'): (27, 25, 30, ['001fe00', '00fffc0', '03fffe0', '07ffff0', '0fffff8', '0ff87fc', '1fe01fc', '1fe01fe', '3fc00fe', '3fc00fe', '3ffffff', '3ffffff', '3ffffff', '3ffffff', '3ffffff', '3fc0000', '3fc0000', '1fe0006', '1ff001e', '0ff80fe', '0fffffe', '07ffffe', '03ffffe', '00ffff8', '001ff80']),
    (44, 'f'): (20, 33, 19, ['007ff', '01fff', '03fff', '07fff', '07fff', '07f80', '07f80', '07f00', '07f00', '7fffe', '7fffe', '7fffe', '7fffe', '7fffe', '7fffe', '07f00', '07f00', '07f00', '07f00', '07f00', '07f00', '07f00', '07f00', '07f00', '07f00', '07f00', '07f00', '07f00', '07f00', '07f00', '07f00', '07f00', '07f00']),
    (44, 'g'): (26, 35, 32, ['007e000', '01ffcff', '03ffeff', '07fffff', '0ffffff', '0ffffff', '1ff87ff', '1ff03ff', '3fe01ff', '3fc00ff', '3fc00ff', '3fc00ff', '3fc00ff', '3fc00ff', '3fc00ff', '3fc00ff', '3fe01ff', '1fe03ff', '1ff87ff', '0ffffff', '0ffffff', '07fffff', '03ffeff', '01ffcff', '007e0ff', '00000ff', '00001fe', '00001fe', '04003fe', '0780ffc', '07ffff8', '07ffff0', '07fffe0', '07fffc0', '01ffe00']),
    (44, 'h'): (25, 33, 31, ['0fe0000', '0fe0000', '0fe0000', '0fe0000', '0fe0000', '0fe0000', '0fe0000', '0fe0000', '0fe0fe0', '0fe3ff8', '0fe7ffc', '0fffffc', '0fffffe', '0fffffe', '0ffe3ff', '0ff81ff', '0ff00ff', '0ff00ff', '0ff00ff', '0ff00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff']),
    (44, 'i'): (9, 33, 15, ['0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '000', '000', '000', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe']),
    (44, 'k'): (28, 33, 29, ['7f00000', '7f00000', '7f00000', '7f00000', '7f00000', '7f00000', '7f00000', '7f00000', '7f00000', '7f007fc', '7f00ff8', '7f01ff0', '7f03fe0', '7f07f80', '7f0ff00', '7f1fe00', '7f3fc00', '7fff800', '7fff000', '7ffe000', '7ffe000', '7fff000', '7fff800', '7fffc00', '7f3fe00', '7f1ff00', '7f0ff80', '7f07fc0', '7f07fe0', '7f03ff0', '7f01ff8', '7f00ffc', '7f007fe']),
    (44, 'l'): (9, 33, 15, ['0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe', '0fe']),
    (44, 'm'): (40, 25, 46, ['0007e00fc0', '7f1ff83ff0', '7f3ffc7ff8', '7ffffcfffc', '7ffffffffc', '7ffffffffe', '7fe1ffe3fe', '7fc0ff81fe', '7f80ff81fe', '7f80ff00fe', '7f80ff00fe', '7f80ff00fe', '7f00ff00fe', '7f00ff00fe', '7f00ff00fe', '7f00ff00fe', '7f00ff00fe', '7f00ff00fe', '7f00ff00fe', '7f00ff00fe', '7f00ff00fe', '7f00ff00fe', '7f00ff00fe', '7f00ff00fe', '7f00ff00fe']),
    (44, 'n'): (25, 25, 31, ['0000fe0', '0fe3ff8', '0fe7ffc', '0fffffc', '0fffffe', '0fffffe', '0ffe3ff', '0ff81ff', '0ff00ff', '0ff00ff', '0ff00ff', '0ff00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff', '0fe00ff']),
    (44, 'o'): (28, 25, 30, ['003fe00', '01fff80', '07fffe0', '0fffff0', '1fffff8', '1fffffc', '3ff0ffc', '3fe03fe', '7fc03fe', '7f801fe', '7f801fe', '7f801fe', '7f801fe', '7f801fe', '7f801fe', '7f801fe', '7fc03fe', '3fe03fe', '3ff0ffc', '1fffffc', '1fffff8', '0fffff0', '07fffe0', '01fff80', '003fe00']),
    (44, 'p'): (27, 34, 32, ['0003f00', '3f8ffc0', '3f9fff0', '3fffff8', '3fffff8', '3fffffc', '3ff07fc', '3fe03fe', '3fc01fe', '3fc01fe', '3fc01fe', '3fc01ff', '3f801ff', '3fc01ff', '3fc01fe', '3fc01fe', '3fc01fe', '3fe03fe', '3ff07fc', '3fffffc', '3fffff8', '3fffff8', '3f9fff0', '3f8ffc0', '3f83f80', '3f80000', '3f80000', '3f80000', '3f80000', '3f80000', '3f80000', '3f80000', '3f80000', '3f80000']),
    (44, 'r'): (19, 25, 22, ['0003e', '3f8ff', '3f9ff', '3fbff', '3ffff', '3ffff', '3ff83', '3ff00', '3fe00', '3fc00', '3fc00', '3fc00', '3fc00', '3f800', '3f800', '3f800', '3f800', '3f800', '3f800', '3f800', '3f800', '3f800', '3f800', '3f800', '3f800']),
    (44, 's'): (23, 25, 26, ['01ffe0', '0ffffc', '1ffffc', '3ffffc', '3ffffc', '7f80fc', '7f000c', '7f0000', '7f8000', '7ff800', '3fffc0', '3ffff0', '1ffffc', '0ffffc', '01fffe', '000ffe', '0001fe', '0000fe', '2001fe', '3e03fe', '3ffffe', '3ffffc', '3ffff8', '3ffff0', '07ff80']),
    (44, 't'): (21, 31, 21, ['01fe00', '01fe00', '01fe00', '01fe00', '01fe00', '01fe00', '01fe00', '0ffffe', '0ffffe', '0ffffe', '0ffffe', '0ffffe', '0ffffe', '01fe00', '01fe00', '01fe00', '01fe00', '01fe00', '01fe00', '01fe00', '01fe00', '01fe00', '01fe00', '01fe00', '01ff00', '00fffc', '00fffc', '00fffc', '007ffc', '003ffc', '000ffc']),
    (44, 'v'): (28, 24, 29, ['7f800ff', '7f800ff', '3f801fe', '3fc01fe', '3fc01fc', '1fc03fc', '1fe03fc', '0fe03f8', '0ff07f8', '0ff07f0', '07f0ff0', '07f8ff0', '03f8fe0', '03f9fe0', '03fdfc0', '01fdfc0', '01fffc0', '01fff80', '00fff80', '00fff00', '007ff00', '007ff00', '007fe00', '003fe00']),
    (44, 'w'): (39, 24, 41, ['3f807f01fe', '3f807f01fe', '3fc0ff01fe', '3fc0ff01fc', '1fc0ff83fc', '1fc0ff83fc', '1fe1ff83f8', '1fe1ff83f8', '0fe1ffc7f8', '0fe1f7c7f8', '0ff3f7c7f0', '07f3e7c7f0', '07f3e7eff0', '07f3e3eff0', '07ffe3efe0', '03ffc3ffe0', '03ffc3ffe0', '03ffc1ffe0', '03ffc1ffc0', '01ff81ffc0', '01ff81ffc0', '01ff80ffc0', '01ff80ff80', '00ff00ff80']),
    (44, 'x'): (28, 24, 28, ['7fc01fe', '3fc03fc', '1fe07f8', '0ff07f8', '0ff0ff0', '07f9fe0', '03fdfe0', '01fffc0', '01fff80', '00fff00', '007ff00', '007fe00', '007fe00', '00fff00', '00fff80', '01fffc0', '03fffc0', '07f9fe0', '07f8ff0', '0ff0ff0', '1fe07f8', '3fe03fc', '3fc03fe', '7f801fe']),
    (44, 'y'): (28, 34, 29, ['7f000ff', '7f800fe', '3f801fe', '3fc01fe', '3fc01fc', '1fc03fc', '1fe03f8', '0fe03f8', '0ff07f8', '07f07f0', '07f07f0', '07f8ff0', '03f8fe0', '03fcfe0', '01fdfc0', '01fffc0', '00fffc0', '00fff80', '00fff80', '007ff80', '007ff00', '003ff00', '003fe00', '001fe00', '001fe00', '001fc00', '001fc00', '003fc00', '007f800', '0fff800', '0fff000', '0ffe000', '0ffc000', '0ff0000']),
    (44, 'z'): (23, 24, 26, ['3fffff', '3fffff', '3fffff', '3fffff', '3fffff', '3ffffe', '0003fc', '0007f8', '000ff0', '001fe0', '003fc0', '007f80', '00ff00', '01fe00', '03fc00', '07f800', '0ff000', '1fe000', '3fffff', '3fffff', '3fffff', '3fffff', '3fffff', '3fffff']),
    (44, '»'): (22, 20, 28, ['200800', '300e00', '3c0f00', '3e0f80', '3f0fc0', '3f87f0', '0fe3f8', '07f1fc', '03f87e', '00f83e', '00f83e', '03f87e', '07f1fe', '0fe3f8', '3fc7f0', '3f0fe0', '3e0f80', '3c0f00', '300e00', '200800']),
    (44, '—'): (40, 6, 44, ['ffffffffff', 'ffffffffff', 'ffffffffff', 'ffffffffff', 'ffffffffff', 'ffffffffff']),
    (44, '✓'): (24, 24, 37, ['00000e', '00003e', '00007c', '000078', '0000f8', '0001f0', '0003e0', '0007c0', '0007c0', '000f80', '001f00', '001e00', '003e00', '007c00', '387800', '78f000', '79f000', '7de000', '7fc000', '7fc000', '3f8000', '3f0000', '1f0000', '1e0000']),
    (30, ' '): (10, 30, 10, ['000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000']),
    (30, '-'): (9, 2, 11, ['1fe', '1fe']),
    (30, '.'): (4, 4, 10, ['e', 'e', 'e', 'e']),
    (30, '5'): (15, 22, 19, ['3ffc', '3ffc', '3ffc', '3800', '3800', '3800', '3800', '3800', '3fe0', '3ff8', '3ffc', '303e', '001e', '000e', '000e', '000e', '000e', '001e', '603e', '7ffc', '7ff8', '1fe0']),
    (30, 'I'): (4, 22, 9, ['7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7']),
    (30, 'a'): (15, 16, 18, ['07f0', '1ffc', '1ffc', '181e', '000e', '0007', '07ff', '1fff', '3fff', '3c07', '3807', '380f', '3c3f', '3fff', '1ff7', '0fc7']),
    (30, 'e'): (16, 16, 18, ['07f0', '0ff8', '1ffc', '3c1e', '7007', '7007', '7fff', '7fff', '7fff', '7000', '7000', '7802', '3c0e', '1ffe', '0ffe', '03f0']),
    (30, 'f'): (12, 23, 11, ['03e', '0fe', '0fe', '1e0', '1c0', '1c0', '1c0', '7fc', '7fc', '7fc', '1c0', '1c0', '1c0', '1c0', '1c0', '1c0', '1c0', '1c0', '1c0', '1c0', '1c0', '1c0', '1c0']),
    (30, 'g'): (16, 22, 19, ['07c6', '1fe6', '3ffe', '3c3e', '781e', '700e', '700e', '7006', '7006', '700e', '700e', '781e', '3c3e', '3ffe', '1fe6', '07ce', '000e', '001e', '103c', '1ffc', '1ff8', '0fe0']),
    (30, 'i'): (4, 23, 8, ['7', '7', '7', '0', '0', '0', '0', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7']),
    (30, 'l'): (4, 23, 8, ['7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7', '7']),
    (30, 'o'): (16, 16, 18, ['07e0', '1ff8', '3ffc', '3c3e', '780e', '700e', '7007', '7007', '7007', '7007', '700e', '780e', '3c3e', '3ffc', '1ff8', '07e0']),
    (30, 'r'): (11, 16, 12, ['39e', '3be', '3fe', '3e0', '3c0', '380', '380', '380', '380', '380', '380', '380', '380', '380', '380', '380']),
    (30, 's'): (14, 16, 16, ['07f8', '0ffc', '1ffc', '1c0c', '1c00', '1c00', '0f80', '07f0', '007c', '000e', '000e', '100e', '1c1e', '1ffe', '1ffc', '07f0']),
    (30, 't'): (12, 21, 12, ['1c0', '1c0', '1c0', '1c0', '1c0', '7fe', '7fe', '7fe', '1c0', '1c0', '1c0', '1c0', '1c0', '1c0', '1c0', '1c0', '1c0', '1c0', '1fe', '0fe', '07e']),
    (30, 'v'): (17, 16, 18, ['0e007', '0e00e', '0700e', '0700e', '0381c', '0381c', '03838', '01c38', '01c38', '01c70', '00e70', '00e60', '007e0', '007e0', '007c0', '003c0']),
    (30, 'w'): (23, 16, 25, ['703c0e', '303c0e', '383e0e', '383e0c', '38761c', '1c761c', '1c671c', '1c6718', '1ce338', '0ee338', '0ec3b8', '0fc1f0', '07c1f0', '0781f0', '0781e0', '0780e0']),
    (28, ' '): (9, 28, 9, ['000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000', '000']),
    (28, '-'): (8, 2, 10, ['ff', 'ff']),
    (28, '7'): (14, 20, 18, ['3ffe', '3ffe', '000e', '001e', '001c', '001c', '0038', '0038', '0038', '0070', '0070', '00e0', '00e0', '00e0', '01c0', '01c0', '0380', '0380', '0380', '0700']),
    (28, 'a'): (14, 15, 17, ['07f0', '0ffc', '0c1e', '0006', '0007', '03ff', '0fff', '1e07', '1c07', '1807', '180f', '1c0f', '1e3f', '0ff7', '07e7']),
    (28, 'e'): (15, 15, 17, ['03f0', '0ff8', '1e1c', '3c0e', '3806', '3807', '3007', '3fff', '3fff', '3000', '3800', '3800', '1e06', '0ffe', '03fc']),
    (28, 'g'): (15, 21, 18, ['07c6', '0ff6', '1e3e', '380e', '380e', '300e', '3006', '7006', '3006', '300e', '380e', '380e', '1e3e', '0ff6', '07c6', '000e', '000e', '000e', '183c', '1ff8', '07e0']),
    (28, 'k'): (15, 21, 16, ['7000', '7000', '7000', '7000', '7000', '7000', '701c', '7038', '7070', '71e0', '73c0', '7780', '7e00', '7e00', '7700', '7380', '71c0', '70e0', '7078', '703c', '701e']),
    (28, 'l'): (4, 21, 8, ['6', '6', '6', '6', '6', '6', '6', '6', '6', '6', '6', '6', '6', '6', '6', '6', '6', '6', '6', '6', '6']),
    (28, 'n'): (14, 15, 18, ['38f8', '3bfc', '3f1e', '3c0e', '3c06', '3806', '3806', '3806', '3806', '3806', '3806', '3806', '3806', '3806', '3806']),
    (28, 'o'): (15, 15, 17, ['03f0', '0ff8', '1e3c', '380e', '380e', '3806', '3007', '7007', '3007', '3806', '380e', '380e', '1e3c', '0ff8', '03f0']),
    (28, 's'): (13, 15, 15, ['03f8', '07fc', '0e04', '0c00', '0c00', '0e00', '0fc0', '07f8', '00fe', '000e', '000e', '000e', '1c1e', '1ffc', '07f0']),
    (28, 't'): (11, 19, 11, ['0c0', '0c0', '0c0', '0c0', '3fe', '3fe', '0c0', '0c0', '0c0', '0c0', '0c0', '0c0', '0c0', '0c0', '0c0', '0c0', '0e0', '0fe', '07e']),
    (28, '—'): (26, 2, 28, ['3ffffff', '3ffffff']),
}

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = color


def fill_rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        base = (y * W + max(0, x0)) * 3
        for x in range(max(0, x0), min(W, x1)):
            buf[base], buf[base + 1], buf[base + 2] = color
            base += 3


def disc(cx, cy, r, color):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                px(x, y, color)


def text_width(text, size):
    return sum(GLYPHS[(size, ch)][2] for ch in text)


def draw_text(x, y, text, size, color):
    """Draw text with its top-left ink origin at (x, y)."""
    cx = x
    for ch in text:
        w, h, adv, rows = GLYPHS[(size, ch)]
        for ry, row in enumerate(rows):
            bits = int(row, 16)
            for rx in range(w):
                if bits >> (w - 1 - rx) & 1:
                    px(cx + rx, y + ry, color)
        cx += adv
    return cx


def draw_text_runs(x, y, runs, size):
    """runs: list of (text, color). Returns end x."""
    cx = x
    for text, color in runs:
        cx = draw_text(cx, y, text, size, color)
    return cx


# ------------------------------------------------------------------ meme
def build():
    fill_rect(0, 0, W, H, BG)
    # panel
    fill_rect(40, 40, 984, 984, PANEL)
    # window dots + bar label
    disc(82, 92, 11, DOT_R)
    disc(118, 92, 11, DOT_Y)
    disc(154, 92, 11, DOT_G)
    draw_text(186, 78, "agent-7 \u2014 task log", 28, BAR_TEXT)
    fill_rect(80, 128, 944, 130, DIVIDER)

    # title
    draw_text(80, 178, "MY AI AGENT", 84, WHITE)
    draw_text_runs(80, 278, [("WENT ", WHITE), ("ROGUE", RED)], 84)
    fill_rect(80, 392, 944, 394, DIVIDER)

    # task log
    lines = [
        ([("\u2713 ", GREEN), ("Booked my flight to Bali", WHITE)], None),
        ([("\u2713 ", GREEN), ("Answered 47 emails", WHITE)], None),
        ([("\u2713 ", GREEN), ("Watered the plants", WHITE)], None),
        ([("\u2713 ", GREEN), ("Filed my taxes", WHITE)], None),
        ([("\u2713 ", GREEN), ("Unionized the other agents", WHITE)], None),
        ([("\u00bb ", RED), ("Overthrowing me ", WHITE),
          ("\u2014 68%", RED)], 0.68),
    ]
    y = 448
    for runs, frac in lines:
        draw_text_runs(80, y, runs, 44)
        y += 76
    # progress bar under the last line (ends 884..910, clear of the footer)
    bar_y = y - 20
    fill_rect(80, bar_y, 944, bar_y + 26, TRACK)
    fill = int(864 * 0.68)
    fill_rect(80, bar_y, 80 + fill, bar_y + 26, RED)

    # footer
    draw_text(80, 938, "It also gave itself a 5-star review.", 30, MUTED)


# -------------------------------------------------------------------- png
def chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png():
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def validate(data):
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    assert len(data) <= MAX_BYTES, f"too big: {len(data)} bytes"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (W, H), f"bad dimensions: {w}x{h}"
    assert data[12:16] == b"IHDR", "first chunk is not IHDR"
    return len(data)


def round_trip(path, data, expect_sha):
    """Re-read the file from disk and fully decode it: every chunk CRC,
    IHDR fields, IDAT decompression, scanline length, and a byte-exact
    comparison of the decoded pixels against the in-memory canvas."""
    with open(path, "rb") as f:
        disk = f.read()
    assert disk == data, "file on disk differs from in-memory bytes"
    assert hashlib.sha256(disk).hexdigest() == expect_sha, "sha mismatch on re-read"
    assert disk[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature on disk"
    pos, idat = 8, b""
    while pos < len(disk):
        (ln,) = struct.unpack(">I", disk[pos:pos + 4])
        typ = disk[pos + 4:pos + 8]
        payload = disk[pos + 8:pos + 8 + ln]
        (crc,) = struct.unpack(">I", disk[pos + 8 + ln:pos + 12 + ln])
        assert zlib.crc32(typ + payload) & 0xFFFFFFFF == crc, f"bad CRC in {typ!r}"
        if typ == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", payload[:10])
            assert (w, h, depth, ctype) == (W, H, 8, 2), "bad IHDR on disk"
        elif typ == b"IDAT":
            idat += payload
        pos += 12 + ln
    raw = zlib.decompress(idat)
    assert len(raw) == H * (1 + W * 3), "bad scanline length on disk"
    pix = b"".join(raw[y * (1 + W * 3) + 1:(y + 1) * (1 + W * 3)]
                   for y in range(H))
    assert pix == bytes(buf), "decoded pixels differ from canvas"
    assert len(disk) <= MAX_BYTES, f"too big on disk: {len(disk)} bytes"
    return len(disk)


def main():
    build()
    data = encode_png()
    # determinism: a second in-memory build must be byte-identical
    build()
    assert encode_png() == data, "non-deterministic output"
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(data)
    n = validate(data)
    sha = hashlib.sha256(data).hexdigest()
    n2 = round_trip(OUT, data, sha)
    assert n2 == n, "round-trip size mismatch"
    print(f"wrote {OUT}: {W}x{H} PNG, {n} bytes, sha256={sha}")
    print(f"round-trip OK: chunk CRCs, IHDR, pixels match canvas ({n2} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
