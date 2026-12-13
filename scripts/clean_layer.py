#!/usr/bin/env python3
"""
Visual Reading Studio v2.4 - Deterministic Layer Cleanup & 1:1 Original Pixel Resampler.

Solves semi-transparent architectural ghosting, floating vertical column slivers,
and bright halo fringes (especially on high-key frescoes like The School of Athens)
while guaranteeing 100% original brushwork via direct 1:1 pixel resampling from --orig.

Dependencies: pillow, numpy (optional: scipy for faster full-res connected components).
"""

import argparse
from collections import deque
import numpy as np
from PIL import Image, ImageFilter


def parse_hex_color(hex_str: str) -> np.ndarray:
    s = hex_str.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {hex_str}")
    return np.array([int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)], dtype=np.float32)


def compute_chroma_alpha(matte_rgb: np.ndarray, key_rgb: np.ndarray, low_dist: float = 55.0, high_dist: float = 115.0) -> np.ndarray:
    """Compute alpha [0, 1] by measuring chromatic + Euclidean distance from key color."""
    diff = matte_rgb.astype(np.float32) - key_rgb[None, None, :]
    dist = np.sqrt(np.sum(diff * diff, axis=-1))

    # Extra magenta/green dominance check to suppress residual spill on bright edges
    r, g, b = matte_rgb[..., 0].astype(np.float32), matte_rgb[..., 1].astype(np.float32), matte_rgb[..., 2].astype(np.float32)
    if key_rgb[0] > 200 and key_rgb[2] > 200 and key_rgb[1] < 50:
        # Magenta key (#FF00FF): strong R & B over G indicates background spill
        spill = np.minimum(r, b) - g
        is_key_hue = (spill > 55.0) & (dist < high_dist * 1.25)
    elif key_rgb[1] > 200 and key_rgb[0] < 50 and key_rgb[2] < 50:
        # Green key (#00FF00)
        spill = g - np.maximum(r, b)
        is_key_hue = (spill > 55.0) & (dist < high_dist * 1.25)
    else:
        is_key_hue = dist < low_dist

    alpha = np.clip((dist - low_dist) / max(1.0, (high_dist - low_dist)), 0.0, 1.0)
    alpha[is_key_hue] = 0.0
    return alpha


def prune_small_components(binary_mask: np.ndarray, min_area_ratio: float) -> np.ndarray:
    """Remove disconnected floating fragments smaller than min_area_ratio of image area."""
    if min_area_ratio <= 0.0:
        return binary_mask

    h, w = binary_mask.shape
    try:
        from scipy.ndimage import label as nd_label
        labeled, num = nd_label(binary_mask)
        if num == 0:
            return binary_mask
        counts = np.bincount(labeled.ravel())
        min_px = max(16, int(h * w * min_area_ratio))
        keep = counts >= min_px
        keep[0] = False
        return keep[labeled]
    except ImportError:
        pass

    # Pure-Python fast fallback: downsample to <=512px for BFS, then upsample keep-mask
    scale = max(1, int(max(h, w) / 512))
    small = binary_mask[::scale, ::scale]
    sh, sw = small.shape
    visited = np.zeros((sh, sw), dtype=np.uint8)
    keep_small = np.zeros((sh, sw), dtype=np.uint8)
    min_px_small = max(6, int(sh * sw * min_area_ratio))

    for y in range(sh):
        for x in range(sw):
            if small[y, x] and not visited[y, x]:
                q = deque([(y, x)])
                visited[y, x] = 1
                comp = [(y, x)]
                while q:
                    cy, cx = q.popleft()
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < sh and 0 <= nx < sw and small[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = 1
                            q.append((ny, nx))
                            comp.append((ny, nx))
                if len(comp) >= min_px_small:
                    for cy, cx in comp:
                        keep_small[cy, cx] = 1

    keep_img = Image.fromarray(keep_small * 255, mode="L").resize((w, h), Image.NEAREST)
    return binary_mask & (np.array(keep_img) > 127)


def erode_alpha(alpha_u8: np.ndarray, radius_px: int) -> np.ndarray:
    """Erode alpha inward by radius_px using PIL MinFilter to strip bright fresco halos."""
    if radius_px <= 0:
        return alpha_u8
    img = Image.fromarray(alpha_u8, mode="L")
    for _ in range(radius_px):
        img = img.filter(ImageFilter.MinFilter(3))
    return np.array(img, dtype=np.uint8)


def clean_layer(
    orig_path: str,
    matte_path: str,
    out_path: str,
    mode: str = "auto",
    chroma_hex: str = "#FF00FF",
    alpha_floor: float = 0.22,
    min_area_ratio: float = 0.0020,
    erode_px: int = 1,
    feather_px: float = 0.6,
    chroma_low: float = 55.0,
    chroma_high: float = 115.0,
):
    orig_img = Image.open(orig_path).convert("RGB")
    matte_img = Image.open(matte_path).convert("RGBA")

    if matte_img.size != orig_img.size:
        matte_img = matte_img.resize(orig_img.size, Image.LANCZOS)

    matte_arr = np.array(matte_img)
    orig_arr = np.array(orig_img)

    # Auto-detect whether matte is transparent PNG or solid chroma backdrop
    raw_alpha = matte_arr[..., 3].astype(np.float32) / 255.0
    if mode == "auto":
        has_transparency = (raw_alpha < 0.95).mean() > 0.05
        mode = "alpha" if has_transparency else "chroma"

    if mode == "chroma":
        key_rgb = parse_hex_color(chroma_hex)
        alpha = compute_chroma_alpha(matte_arr[..., :3], key_rgb, chroma_low, chroma_high)
    else:
        alpha = raw_alpha

    # Step 1: Hard alpha floor to remove faint semi-transparent architectural haze
    alpha = np.where(alpha < alpha_floor, 0.0, alpha)
    alpha = np.clip((alpha - alpha_floor) / max(0.05, 1.0 - alpha_floor), 0.0, 1.0)

    # Step 2: Connected-component pruning to drop floating architectural bars above heads
    fg_bin = alpha > 0.05
    pruned_bin = prune_small_components(fg_bin, min_area_ratio)
    alpha = np.where(pruned_bin, alpha, 0.0)

    # Step 3: 1~2px edge erosion to strip white/bright background halo fringes
    alpha_u8 = (alpha * 255.0).round().astype(np.uint8)
    if erode_px > 0:
        alpha_u8 = erode_alpha(alpha_u8, erode_px)

    # Step 4: Gentle sub-pixel anti-alias feather so cut edges remain organic, not stair-stepped
    if feather_px > 0.05:
        a_img = Image.fromarray(alpha_u8, mode="L").filter(ImageFilter.GaussianBlur(radius=feather_px))
        a_smooth = np.array(a_img, dtype=np.uint8)
        # Keep interior fully opaque while softening only boundary pixels
        alpha_u8 = np.minimum(alpha_u8, a_smooth)
        alpha_u8[alpha_u8 < 18] = 0

    # Step 5: 100% 1:1 original pixel resampling (zero AI face distortion, zero chroma spill)
    out_rgba = np.dstack([orig_arr, alpha_u8])
    out_rgba[alpha_u8 == 0, :3] = 0
    Image.fromarray(out_rgba, mode="RGBA").save(out_path, optimize=True)

    kept_pct = (alpha_u8 > 0).mean() * 100.0
    print(f"[OK] Cleaned ({mode}) -> {out_path} | coverage={kept_pct:.1f}% | erode={erode_px}px | floor={alpha_floor}")


def verify_stack(orig_path: str, layer_paths: list, out_compare_path: str = None):
    """Zero-displacement t=0 stack verification against original painting."""
    orig = Image.open(orig_path).convert("RGBA")
    bg = Image.open(layer_paths[-1]).convert("RGBA")
    if bg.size != orig.size:
        bg = bg.resize(orig.size, Image.LANCZOS)

    comp = bg.copy()
    # Composite from back to front (excluding last bg layer)
    for lp in reversed(layer_paths[:-1]):
        fg = Image.open(lp).convert("RGBA")
        if fg.size != orig.size:
            fg = fg.resize(orig.size, Image.LANCZOS)
        comp = Image.alpha_composite(comp, fg)

    diff = np.abs(np.array(comp.convert("RGB"), dtype=np.float32) - np.array(orig.convert("RGB"), dtype=np.float32))
    mean_err = float(diff.mean())
    high_err_pct = float((diff.mean(axis=-1) > 25.0).mean() * 100.0)
    print(f"[VERIFY] t=0 composite vs original | mean_abs_diff={mean_err:.2f}/255 | pixels_diff>25={high_err_pct:.2f}%")

    if out_compare_path:
        heat = np.clip(diff.mean(axis=-1) * 4.0, 0, 255).astype(np.uint8)
        Image.fromarray(heat, mode="L").save(out_compare_path)
        print(f"[VERIFY] Saved diff heatmap -> {out_compare_path}")


def main():
    p = argparse.ArgumentParser(description="Visual Reading Studio v2.4 Layer Cleaner & Verifier")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("clean", help="Clean one foreground/midground layer and resample 1:1 pixels from original")
    c.add_argument("--orig", required=True, help="Original 1:1 painting path")
    c.add_argument("--matte", required=True, help="AI-isolated layer path (chroma backdrop or rough PNG)")
    c.add_argument("--out", required=True, help="Output clean RGBA PNG path")
    c.add_argument("--mode", choices=["auto", "chroma", "alpha"], default="auto")
    c.add_argument("--chroma", default="#FF00FF", help="Mutually exclusive chroma backdrop hex (default #FF00FF)")
    c.add_argument("--alpha-floor", type=float, default=0.22, help="Alpha cutoff to kill faint background haze")
    c.add_argument("--min-area-ratio", type=float, default=0.0020, help="Prune floating fragments below this area ratio")
    c.add_argument("--erode", type=int, default=1, help="Inward edge erosion in pixels (1 for oil, 1-2 for bright fresco)")
    c.add_argument("--feather", type=float, default=0.6, help="Sub-pixel edge anti-alias radius")

    v = sub.add_parser("verify", help="Verify t=0 zero-displacement composite against original painting")
    v.add_argument("--orig", required=True, help="Original 1:1 painting path")
    v.add_argument("--layers", nargs="+", required=True, help="Ordered layers L1 L2 ... Ln (last must be background)")
    v.add_argument("--diff-out", default=None, help="Optional diff heatmap PNG output path")

    args = p.parse_args()
    if args.cmd == "clean":
        clean_layer(
            orig_path=args.orig,
            matte_path=args.matte,
            out_path=args.out,
            mode=args.mode,
            chroma_hex=args.chroma,
            alpha_floor=args.alpha_floor,
            min_area_ratio=args.min_area_ratio,
            erode_px=args.erode,
            feather_px=args.feather,
        )
    elif args.cmd == "verify":
        verify_stack(args.orig, args.layers, args.diff_out)


if __name__ == "__main__":
    main()
