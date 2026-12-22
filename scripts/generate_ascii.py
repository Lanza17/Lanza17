#!/usr/bin/env python3
"""
generate_ascii.py - Lanza17 animated CRT / glitch ASCII hero.

Renders a high-density monochrome snow-leopard portrait built 100% from dense
ASCII characters (" .:-=+*#%@") on pure black (#000000), animated with:

  * breathing + travelling phosphor luminance wave across the ASCII characters
  * realistic eye blink + subtle glowing iris pulse
  * double-thump heartbeat glow & ripple across the chest
  * CRT scanlines, rolling refresh beam, vignette and phosphor bloom
  * horizontal micro-glitch tearing + cyan chromatic ghosting
  * tiny terminal HUD: "LANZA17 // AI-NATIVE // CRT-01" with blinking cursor

Output: assets/ascii-hero.gif (600x420, ~16.7 fps, 60 frames, infinite loop).
"""
from __future__ import annotations

import argparse
import base64
import importlib
import math
import os
import subprocess
import sys
import zlib
from pathlib import Path


def ensure_deps() -> None:
    missing = []
    for module, pip_name in (("PIL", "Pillow"), ("numpy", "numpy")):
        try:
            importlib.import_module(module)
        except ImportError:
            missing.append(pip_name)
    if missing:
        print(f"[deps] installing: {' '.join(missing)}")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--quiet", *missing]
        )


ensure_deps()

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
W, H = 600, 420
CW, CH = 5, 7                 # 120 x 60 ASCII cells -> exact 600x420 px
COLS, ROWS = W // CW, H // CH
FRAMES = 60
DURATION_MS = 60              # ~16.7 fps -> 3.6 s seamless loop
RAMP = " .:-=+*#%@"           # sparse -> dense
GRAY_LEVELS = 18
CYAN_LEVELS = 14
SEED = 17

BEATS = (0.14, 0.64)
BLINK = {31: 0.55, 32: 0.15, 33: 0.0, 34: 0.18, 35: 0.62}
GLITCH_STRONG = (44, 45, 46)
GLITCH_MICRO = (18,)
CYAN = np.array([34, 211, 238], np.float32)

# Compact zlib+base85 120x60 monochrome luminance field (0..63) of the snow leopard
PORTRAIT_B85 = (
    "c-rk)$9Cj65-fUx@B|5h2DHT@%d31#>Yo1pzZyt$*gdXVb=o&LN_q-rA|o;ai^ad^-"
    "}CSJ|2+;w(EXqP+Vy=eaGn55hRv)C9);n5erCCr8yW!5TiDKjeN&v`i0~v~-"
    "uJ7WrgrRyUUBjXY%T1hom!GlNugDzaW;$^FD%>qPH4eop%@Y3+qlV2ifW#_LdG}(tQs1kW!lU`DN|AA%W0rEPx5Z"
    "vs!CBNWS&F;&c9tSn=%r`-89x!l5tXQ`m|Y|mT4s@O?8!0eb9BYo}|#7NL5uQf$d^pe;3!*8Sxi**e|QPr!X(0x-"
    "Bl+OL;=$EYAbA%PR>a4@jBDW!Hd(6*Bbwxe_&l5zX3h(ADa&ZmI?sx}0YjQz4VNW?AZUCEIRU2=fC9Tn{q$2{h`n"
    "2&!SfS?<rPQi`D-IGwK7F+@xpj%yX5f>F<>#Z-%=?S<zc^bGz&M35Jdq&v=ONz3E0OcC0jx-dj|JWnAIS*Jh<f;b"
    "nx^+93hIl@u)ksILZIK_FrdYnYJAH(v66j@n}cM&z)l8jRlh7Qk}Z(BBgO1TTRFIYBTUMD&3Pmh=3dLC|<aX;3%T"
    "HUVtdRd+ishQ(6_K0pP;`qXSN}o3+%TJGGd3p?_)VB*2#~)(VL=jPkwtO6TwAshR=XC~At)UZQ>p23A5Pg~Z%loJ"
    ">$}dZQy6(BmAy8z>)BTh!#F~WxVnc}#|B$rjoG44TKX%*cu>JkW3|+(hZlV!HLEb1t%1T+Gq;Pmi1mi3Qw*RELDy"
    "Gx>emYM2*JC$UIx|{j#F{ggjVd(zB6NY-1xcv@W>Dk|N6*1kySKOf<wu#c$PPoxhD(V;XgbRZ2`x85wq-fa!uA#*"
    "qcBTI_#9mMdS4yh*WvP|TI8_>{p#0F;y7VSao1*bv~U*zT0}Hlgam?=1y6zXu8&i4802=_-"
    "P5QUdY8PtH;tJmQ8jU-"
    "8#4h+c(jR7xbPy2B&qid+~()Y`LK@ofFWD8hNg&(_tois?ZtA=sAdb>hb&W$wJ>rOMiGsl(&+4dJajcweKqE)JKl"
    "fa4x9bvdOvB}jTx30)yL8J0>L9wrxU{HIfK=`z34FGO?g<gec8>2*QPn2Z^w08)s1F607YJF5yzC;9}IFZ=g+v_!"
    "_N~3b$VX5btcPNHG5B;Uk>xQTGl$n*ju2;P#62aGt*@jK4Rn<_4b!R*Y_W~8B0boQQW3t+^!BUtD&!lGz|R!#~=c"
    "Z=lOw4Xy62tJ^|JeYueo3e((ErS5c);kL`9ER>#9~+4U{={16erBF_o|H2y0yEQ0VUxTku0{QCX6zus2eynSq@O<"
    "qrj{n+=*mIaQ_2&P82jA&6><uSCtQ+Om!oAY}3aV%d>uYYZq(|Fm{o8xs`$-"
    "HSr6nH{}fep)?CJ<yKAW`&;%@9u0`RC+Ctt{8Kzs|3_>*KIW_J=khELS|V0LfD(Xq9p31;)t7{3-"
    "N}Z`<>)YZ}VF&h`2IbsG9|FFg+-"
    "NU&M(KJgGhmEsY^$T#1aF!+o<=kxAzeOzBA70Y6H`*FSR>iIQUEPx*xy80CXi4tW-keO`A;+RDA2|Oa_+iJ5rKYm"
    "@aFv`Z;eH_=D&Fk-"
    "5VRUg3lygI=F}ji?V7>xoDh>mHzr7jU_;S|mJnvuME|adh`El$s%B$_m94{<ZjaB41E{<i40E_??IPe2I!rwM^>C"
    "0o?Zg%_K@p3Xsq31#6bvx9V$ODikj1Y{W?_)&Rr)#%A!Xjkfn`jFp^89}7@@86fbw3_=32umo)8#TlMiFhqCHD-"
    "5Z&`$M20>u*qHQ7Ztwy^LOLcgEJ2lJ0Zdle;TcePeaO<1qn*VRR3+pq0TF$~EB=ADu8Si28Q5t=xSOR2YOwRk;HW"
    "k@0%}tfbEM_PfSA8KA#|ep9j9fbiBj7G<06&wy4SD+K7wqz+6l0ce9zWlYjHKme%4E0hR4STZzyI3pH$$zfW;v)J"
    "1X1Lh7)a1(PO(WW{x~vtG1Qebd8pZ~j$7_A4p>^Q`(;(B>U@9PZ@Z!H+oIMo@`LE(AQXKHMr7P(_{aRAe9h7+PpX"
    "m(myH%QVuxd|ms1(XRlRvTw|QQ7b&Mhy0<)7a#lc6lUPO$+`$NToFe7mpio=+8eU`nvzTGyBDz+<~CIRZS%9|#Sn"
    "Gg&?V2~+59K*miLl!^`UF*+qp>e5Up88@l>80M>-`-"
    "zO6)o%B%vX_Ad!y9SOc*C9X4EhjVHOeOI>tpW42dWJ{vWNNgveYr*bHvH-Zta?{(9f>j}9`TrmmTbelB!X<N`~Xa"
    "wcMI?2ZpUW1wgBgJbUxvWkoIq^O4sQ&Eh&d7AgP`}OegMB^C?SE<5Stex)rwk=~>s?=l@PEini&XPk?DS7C9z0n>"
    "(sa)z5nDvvK@??A1t@oGPaaO=AArR+0n>JlPEQi)yeW4POqzT91QyP857$yF~`EmqyaD=h!s;DSgEq1D$$G%Rd<L"
    "$UDK3|70SA!mRtGUx%nP-Y&%mod-f2!q-824cZU%lWEVgjSO!g$K1PUik_9@Dz6R=dM-jD62@99R*Yn~TtSS(U1Y"
    "%^LP`06fbLA>j!Dw&i`b&w<%5C`=j!VqLbCEb8qhPvWA|^|T*#p&KoPCddoJToqMWYlR>JSi}@Xh*AoP*-"
    "rjPaQM<>nT!DuEz3B-"
    "DlR98+etdqz!te0x?!Hjx=gmaW!=_BFjbtCc_MWwGnsHi3@!*vPd;*k_oXL0$A}&>#)So#hj|Zzc1ssX35wFH>5J"
    "C%pzpUY>%-"
    "iXiZE&l6=ud|@_`FL5TU>~fX0hBU%<6LqMdOJh;t8xvThn#kC`7Dhv)%gTXTw}%8GeE3_3}&I5v)1aK@!dIKk$V{"
    "pcTy<A3Ru!!}FBjfqbL2Nt5O6jj}}<4|eg*a6YwptCeJ_dYFEwi=CKu`11VTN(x%?EnB`Mon_C{K$8|Qm(NMZsa%"
    "!g{DtL`c`08n&GFBVLPCl#ipxqmZXJZJkJ=%4*ejJ{CH)7VPLNI<1O3-CD(b@qt3I>-yxy<%K"
)


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def load_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    names = (
        ["consolab.ttf", "DejaVuSansMono-Bold.ttf", "LiberationMono-Bold.ttf", "courbd.ttf"]
        if bold
        else ["consola.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf", "cour.ttf"]
    )
    dirs = [
        "", "C:/Windows/Fonts", "/usr/share/fonts/truetype/dejavu",
        "/usr/share/fonts/truetype/liberation", "/usr/share/fonts/TTF",
        "/Library/Fonts", "/System/Library/Fonts",
    ]
    for name in names:
        for d in dirs:
            try:
                return ImageFont.truetype(os.path.join(d, name) if d else name, size)
            except OSError:
                continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def decode_portrait() -> np.ndarray:
    raw = zlib.decompress(base64.b85decode(PORTRAIT_B85.encode("ascii")))
    return (np.frombuffer(raw, dtype=np.uint8).reshape(ROWS, COLS).astype(np.float32) / 63.0)


def heartbeat(t: float) -> float:
    p = 0.0
    for tb in BEATS:
        for off, amp in ((0.0, 1.0), (0.09, 0.58)):
            d = ((t - tb - off + 0.5) % 1.0) - 0.5
            p += amp * math.exp(-(d / 0.026) ** 2)
    return p


def glyph_atlas(font: ImageFont.ImageFont) -> np.ndarray:
    masks = np.zeros((len(RAMP), CH, CW), np.float32)
    for i, ch in enumerate(RAMP):
        im = Image.new("L", (CW, CH), 0)
        ImageDraw.Draw(im).text((CW / 2, CH / 2), ch, fill=255, font=font, anchor="mm")
        masks[i] = np.asarray(im, np.float32) / 255.0
    return masks


def cells_to_pixels(lum_cells: np.ndarray, dither: np.ndarray, masks: np.ndarray) -> np.ndarray:
    sel = np.clip(lum_cells + (dither - 0.5) * 0.075, 0.0, 1.0)
    ci = np.rint(sel * (len(RAMP) - 1)).astype(int)
    # Keep background pure black (ci == 0 -> intensity 0)
    inten = np.where(ci > 0, 0.24 + 0.76 * lum_cells, 0.0)
    img = masks[ci] * inten[:, :, None, None]
    return img.transpose(0, 2, 1, 3).reshape(ROWS * CH, COLS * CW)


def apply_glitch(canvas: np.ndarray, rng: np.random.Generator, strong: bool):
    out = canvas.copy()
    ghost = np.zeros_like(canvas)
    n_bands = int(rng.integers(4, 8) if strong else rng.integers(1, 3))
    for _ in range(n_bands):
        y0 = int(rng.integers(14, H - 36))
        h = int(rng.integers(3, 24) if strong else rng.integers(2, 8))
        shift = int(rng.choice([-1, 1]) * (rng.integers(10, 44) if strong else rng.integers(5, 16)))
        band = np.roll(canvas[y0:y0 + h], shift, axis=1)
        if rng.random() < 0.35:
            band = np.clip(band * 1.45, 0.0, 1.0)
        out[y0:y0 + h] = band
        ghost[y0:y0 + h] = np.roll(
            canvas[y0:y0 + h], shift + int(rng.integers(3, 9)), axis=1
        ) * 0.85
    if strong:
        yl = int(rng.integers(36, H - 40))
        out[yl:yl + 1] = np.maximum(
            out[yl:yl + 1], 0.72 * (rng.random((1, W)) > 0.32)
        )
    return out, ghost


def text_layers():
    font = load_font(11, bold=True)
    x0, y0 = 10, H - 19
    white = Image.new("L", (W, H), 0)
    cyan = Image.new("L", (W, H), 0)
    cursor = Image.new("L", (W, H), 0)
    dw, dc = ImageDraw.Draw(white), ImageDraw.Draw(cyan)
    part1, part2 = "LANZA17", " // AI-NATIVE // CRT-01"
    dw.text((x0, y0), part1, fill=255, font=font)
    x1 = dw.textbbox((x0, y0), part1, font=font)[2]
    dc.text((x1, y0), part2, fill=255, font=font)
    bb = dc.textbbox((x1, y0), part2, font=font)
    top, bottom = min(bb[1], y0 + 1), bb[3]
    cx = bb[2] + 4
    ImageDraw.Draw(cursor).rectangle([cx, top, cx + 5, bottom], fill=255)
    box = (x0 - 6, top - 5, cx + 12, bottom + 5)
    f = lambda im: np.asarray(im, np.float32) / 255.0
    return f(white), f(cyan), f(cursor), box


def build_palette() -> list[int]:
    pal: list[int] = []
    # Phosphor monochrome whites (pure black at 0 -> crisp cool-white at max)
    for i in range(GRAY_LEVELS):
        v = 255.0 * (i / (GRAY_LEVELS - 1)) ** 0.94
        pal += [int(v * 0.95), int(v * 0.99), int(v)]
    # Terminal / glitch / eye-glint cyan accents
    for j in range(CYAN_LEVELS):
        a = j / (CYAN_LEVELS - 1)
        c = CYAN * min(1.0, a * 1.15) + (255.0 - CYAN) * max(0.0, a - 0.82) * 1.4
        pal += [int(min(255, x)) for x in c]
    pal += [0] * (768 - len(pal))
    return pal


# --------------------------------------------------------------------------- #
# Main render loop
# --------------------------------------------------------------------------- #
def render(out_path: Path, preview: Path | None) -> Path:
    base = decode_portrait()
    dither = np.random.default_rng(SEED + 99).random((ROWS, COLS)).astype(np.float32)
    masks = glyph_atlas(load_font(8))
    tw, tc, tcur, box = text_layers()
    palette = build_palette()

    # Cell coordinate grids for anatomical animation masks
    gx, gy = np.meshgrid(np.arange(COLS, dtype=np.float32), np.arange(ROWS, dtype=np.float32))
    fg_mask = (base > 0.015).astype(np.float32)

    # Precise snow-leopard eye masks (left & right) in 120x60 cell coordinates
    e_left = np.exp(-(((gx - 48.8) / 3.0) ** 2 + ((gy - 24.4) / 1.35) ** 2))
    e_right = np.exp(-(((gx - 70.6) / 3.0) ** 2 + ((gy - 24.4) / 1.35) ** 2))
    eyes_mask = np.clip(e_left + e_right, 0.0, 1.0)
    iris_mask = np.clip(
        np.exp(-(((gx - 49.0) / 1.55) ** 2 + ((gy - 24.5) / 0.85) ** 2))
        + np.exp(-(((gx - 70.4) / 1.55) ** 2 + ((gy - 24.5) / 0.85) ** 2)),
        0.0,
        1.0,
    )

    # Chest heartbeat region
    rh = np.hypot((gx - 58.0) / 16.0, (gy - 52.0) / 10.0)
    chest_core = np.exp(-(rh / 0.72) ** 2) * fg_mask

    # Pixel-space CRT masks
    yy = np.arange(H, dtype=np.float32)[:, None]
    xx = np.arange(W, dtype=np.float32)[None, :]
    scan = np.where((yy.astype(int) % 2) == 1, 0.72, 1.0).astype(np.float32)
    vign = 1.0 - 0.24 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2.0

    # Gentle midtone lift so both lit and shadow sides read cleanly in ASCII
    base_lifted = np.where(base > 0.015, np.clip(base ** 0.86, 0.0, 1.0), 0.0)

    frames: list[Image.Image] = []
    for f in range(FRAMES):
        t = f / FRAMES
        breath = math.sin(2.0 * math.pi * t)
        openness = BLINK.get(f, 1.0)

        # Breathing + travelling phosphor luminance wave over the ASCII portrait
        wave = 1.0 + 0.075 * np.sin(2.0 * math.pi * 2.0 * t - gy * 0.16 + gx * 0.03)
        lum = base_lifted * (0.94 + 0.06 * breath) * wave

        # Chest double-beat pulse + expanding ripple
        hb = heartbeat(t)
        lum += 0.20 * hb * chest_core
        for tb in BEATS:
            age = (t - tb) % 1.0
            if age < 0.36:
                ring_r = 0.18 + age * 3.4
                ring = np.exp(-((rh - ring_r) / 0.16) ** 2) * fg_mask
                lum += 0.17 * (1.0 - age / 0.36) * ring

        # Eye blink (dim eye area into a dark lid slit) or luminous piercing iris pulse
        if openness < 0.99:
            slit = np.exp(-((gy - 24.7) / 0.50) ** 2) * eyes_mask
            closed_val = 0.06 + 0.14 * slit
            lum = lum * (1.0 - eyes_mask * (1.0 - openness)) + closed_val * eyes_mask * (1.0 - openness)
        else:
            eye_pulse = 0.5 + 0.5 * math.sin(4.0 * math.pi * t)
            lum = np.maximum(lum, (0.62 + 0.34 * eye_pulse) * iris_mask)

        lum = np.clip(lum, 0.0, 1.0) * fg_mask

        # Render ASCII grid to pixels
        canvas = cells_to_pixels(lum, dither, masks)

        # Eye cyan glint mask in pixel space (only when eyes are open)
        eye_cyan_px = None
        if openness > 0.75:
            eye_pulse = 0.5 + 0.5 * math.sin(4.0 * math.pi * t)
            eye_cell_glow = iris_mask * (0.65 + 0.35 * eye_pulse) * openness
            eye_px = np.repeat(np.repeat(eye_cell_glow, CH, axis=0), CW, axis=1)
            eye_cyan_px = canvas * eye_px

        # Horizontal CRT micro-glitches
        ghost = None
        if f in GLITCH_STRONG or f in GLITCH_MICRO:
            canvas, ghost = apply_glitch(
                canvas, np.random.default_rng(SEED * 1000 + f), f in GLITCH_STRONG
            )

        # Subtle phosphor bloom
        blur = (
            np.asarray(
                Image.fromarray((canvas * 255).astype(np.uint8)).filter(
                    ImageFilter.GaussianBlur(1.7)
                ),
                np.float32,
            )
            / 255.0
        )
        img = canvas * 0.98 + blur * 0.72

        # CRT rolling refresh beam + scanlines + vignette + subtle flicker
        yc = t * (H + 120) - 60
        img *= 1.0 + 0.18 * np.exp(-((yy - yc) / 22.0) ** 2)
        img *= scan * vign * (1.0 + 0.02 * math.sin(2.0 * math.pi * 6.0 * t))

        idx = np.rint(np.clip(img, 0.0, 1.0) * (GRAY_LEVELS - 1)).astype(np.uint8)

        # Apply subtle luminous cyan iris tint on the brightest eye glyphs
        if eye_cyan_px is not None:
            em = eye_cyan_px > 0.28
            idx[em] = (
                GRAY_LEVELS
                + np.rint(np.clip(eye_cyan_px[em] * 1.25, 0.0, 1.0) * (CYAN_LEVELS - 1))
            ).astype(np.uint8)

        # Apply glitch cyan ghosting
        if ghost is not None:
            gm = (ghost > canvas + 0.18) & (ghost > 0.22)
            idx[gm] = (
                GRAY_LEVELS
                + np.rint(np.clip(ghost[gm] * 0.85, 0.0, 1.0) * (CYAN_LEVELS - 1))
            ).astype(np.uint8)

        # Tiny terminal HUD in bottom-left
        x0, y0, x1, y1 = box
        idx[y0:y1, x0:x1] = 0
        sc = scan * 0.22 + 0.78
        cm = tc * sc
        idx[cm > 0.12] = (
            GRAY_LEVELS + np.rint(cm[cm > 0.12] * (CYAN_LEVELS - 1))
        ).astype(np.uint8)
        wm = tw * sc
        if (f // 8) % 2 == 0:
            wm = np.maximum(wm, tcur * sc)
        idx[wm > 0.12] = np.rint(wm[wm > 0.12] * (GRAY_LEVELS - 1)).astype(np.uint8)

        im = Image.fromarray(idx, "P")
        im.putpalette(palette)
        frames.append(im)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        out_path,
        save_all=True,
        append_images=frames[1:],
        duration=DURATION_MS,
        loop=0,
        optimize=False,
        disposal=1,
    )

    if preview:
        picks = [0, 10, 18, 33, 45, 54]
        sheet = Image.new("RGB", (W * 3, H * 2))
        for i, p in enumerate(picks):
            sheet.paste(frames[p].convert("RGB"), ((i % 3) * W, (i // 3) * H))
        preview.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(preview)
    return out_path


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--out", type=Path, default=root / "assets" / "ascii-hero.gif")
    ap.add_argument("--preview", type=Path, default=None, help="optional PNG contact sheet")
    args = ap.parse_args()
    out = render(args.out, args.preview)
    with Image.open(out) as im:
        print(
            f"[ok] {out} | {im.size[0]}x{im.size[1]} | frames={im.n_frames} | "
            f"{out.stat().st_size / 1024:.1f} KB"
        )


if __name__ == "__main__":
    main()
