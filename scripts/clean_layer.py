#!/usr/bin/env python3
"""
Visual Reading Studio v3.1 - Deterministic Layer Cleanup, 1:1 Original Pixel Resampler & Geometric Hard-Cut Auditor.

Upgrades in v3.1:
1. Solves semi-transparent architectural ghosting, floating vertical column slivers,
   and bright halo fringes while guaranteeing 100% original brushwork via direct 1:1 resampling.
2. NEW Artifact Auditor (`audit` subcommand & automatic post-clean check):
   - Detects forbidden interior straight-line vertical/horizontal hard cuts (bounding-box slicing
     that decapitates heads, hands, or vertically shears robes).
   - Detects forbidden flat uniform gray silhouette fill blobs inside foreground layers.
   - Prevents AI pipelines from silently degrading into rectangular crops or gray masking patches.

Dependencies: pillow, numpy (optional: scipy for faster connected components).
"""

import argparse
from collections import deque
import sys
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

    r, g, b = matte_rgb[..., 0].astype(np.float32), matte_rgb[..., 1].astype(np.float32), matte_rgb[..., 2].astype(np.float32)
    if key_rgb[0] > 200 and key_rgb[2] > 200 and key_rgb[1] < 50:
        spill = np.minimum(r, b) - g
        is_key_hue = (spill > 55.0) & (dist < high_dist * 1.25)
    elif key_rgb[1] > 200 and key_rgb[0] < 50 and key_rgb[2] < 50:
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
    if radius_px <= 0:
        return alpha_u8
    img = Image.fromarray(alpha_u8, mode="L")
    for _ in range(radius_px):
        img = img.filter(ImageFilter.MinFilter(3))
    return np.array(img, dtype=np.uint8)


def longest_run_1d(bool_arr: np.ndarray) -> int:
    """Return longest consecutive True run length in a 1D boolean array."""
    if not np.any(bool_arr):
        return 0
    padded = np.concatenate(([False], bool_arr, [False]))
    diffs = np.diff(padded.astype(np.int8))
    starts = np.where(diffs == 1)[0]
    ends = np.where(diffs == -1)[0]
    return int(np.max(ends - starts)) if len(starts) else 0


def audit_layer_array(rgba_arr: np.ndarray, edge_margin_ratio: float = 0.03, straight_cut_ratio: float = 0.08):
    """
    Audit a foreground RGBA layer for two forbidden v3.1 artifacts:
    1. Interior straight-line hard cuts (bounding-box slicing / vertical robe shear).
    2. Suspicious flat uniform gray fill blobs (unpainted mask silhouettes).
    Returns dict with pass/fail status and diagnostic messages.
    """
    h, w = rgba_arr.shape[:2]
    alpha_bin = rgba_arr[..., 3] > 128
    issues = []

    margin_x = max(6, int(w * edge_margin_ratio))
    margin_y = max(6, int(h * edge_margin_ratio))
    min_v_run = max(24, int(h * straight_cut_ratio))
    min_h_run = max(24, int(w * straight_cut_ratio))

    # 1a. Detect interior perfectly straight vertical hard cuts (alpha transitions at exact same x)
    v_edges = alpha_bin[:, 1:] != alpha_bin[:, :-1]
    max_v_cut = 0
    worst_x = -1
    for x in range(margin_x, max(margin_x, w - 1 - margin_x)):
        if np.count_nonzero(v_edges[:, x]) >= min_v_run:
            run = longest_run_1d(v_edges[:, x])
            if run > max_v_cut:
                max_v_cut = run
                worst_x = x
    if max_v_cut >= min_v_run:
        issues.append(
            f"VERTICAL_HARD_CUT: {max_v_cut}px straight interior vertical slice at x={worst_x} "
            f"({max_v_cut / h * 100:.1f}% of height) — suspected bounding-box crop!"
        )

    # 1b. Detect interior perfectly straight horizontal hard cuts
    h_edges = alpha_bin[1:, :] != alpha_bin[:-1, :]
    max_h_cut = 0
    worst_y = -1
    for y in range(margin_y, max(margin_y, h - 1 - margin_y)):
        if np.count_nonzero(h_edges[y, :]) >= min_h_run:
            run = longest_run_1d(h_edges[y, :])
            if run > max_h_cut:
                max_h_cut = run
                worst_y = y
    if max_h_cut >= min_h_run:
        issues.append(
            f"HORIZONTAL_HARD_CUT: {max_h_cut}px straight interior horizontal slice at y={worst_y} "
            f"({max_h_cut / w * 100:.1f}% of width) — suspected rectangular crop!"
        )

    # 2. Detect flat uniform gray silhouette fill patches inside opaque regions
    opaque_count = int(np.count_nonzero(alpha_bin))
    if opaque_count > 100:
        rgb = rgba_arr[..., :3].astype(np.float32)
        sat = np.max(rgb, axis=-1) - np.min(rgb, axis=-1)
        lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
        # Local 1px gradient magnitude (flat synthetic fills have near-zero texture gradient)
        gx = np.abs(np.diff(lum, axis=1, prepend=lum[:, :1]))
        gy = np.abs(np.diff(lum, axis=0, prepend=lum[:1, :]))
        flat_gray = alpha_bin & (sat < 10.0) & (lum > 70.0) & (lum < 225.0) & ((gx + gy) < 1.2)
        flat_ratio = float(np.count_nonzero(flat_gray)) / float(h * w)
        if flat_ratio > 0.008:
            issues.append(
                f"FLAT_GRAY_FILL_BLOB: {flat_ratio * 100:.2f}% of frame is flat textureless gray fill "
                f"— suspected solid silhouette mask patch!"
            )

    return {"passed": len(issues) == 0, "issues": issues}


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
    strict_audit: bool = False,
):
    orig_img = Image.open(orig_path).convert("RGB")
    matte_img = Image.open(matte_path).convert("RGBA")

    if matte_img.size != orig_img.size:
        matte_img = matte_img.resize(orig_img.size, Image.LANCZOS)

    matte_arr = np.array(matte_img)
    orig_arr = np.array(orig_img)

    raw_alpha = matte_arr[..., 3].astype(np.float32) / 255.0
    if mode == "auto":
        has_transparency = (raw_alpha < 0.95).mean() > 0.05
        mode = "alpha" if has_transparency else "chroma"

    if mode == "chroma":
        key_rgb = parse_hex_color(chroma_hex)
        alpha = compute_chroma_alpha(matte_arr[..., :3], key_rgb, chroma_low, chroma_high)
    else:
        alpha = raw_alpha

    # Step 1: Hard alpha floor
    alpha = np.where(alpha < alpha_floor, 0.0, alpha)
    alpha = np.clip((alpha - alpha_floor) / max(0.05, 1.0 - alpha_floor), 0.0, 1.0)

    # Step 2: Connected-component pruning
    fg_bin = alpha > 0.05
    pruned_bin = prune_small_components(fg_bin, min_area_ratio)
    alpha = np.where(pruned_bin, alpha, 0.0)

    # Step 3: Edge erosion
    alpha_u8 = (alpha * 255.0).round().astype(np.uint8)
    if erode_px > 0:
        alpha_u8 = erode_alpha(alpha_u8, erode_px)

    # Step 4: Sub-pixel organic edge feather
    if feather_px > 0.05:
        a_img = Image.fromarray(alpha_u8, mode="L").filter(ImageFilter.GaussianBlur(radius=feather_px))
        a_smooth = np.array(a_img, dtype=np.uint8)
        alpha_u8 = np.minimum(alpha_u8, a_smooth)
        alpha_u8[alpha_u8 < 18] = 0

    # Step 5: 100% 1:1 original pixel resampling
    out_rgba = np.dstack([orig_arr, alpha_u8])
    out_rgba[alpha_u8 == 0, :3] = 0
    Image.fromarray(out_rgba, mode="RGBA").save(out_path, optimize=True)

    kept_pct = (alpha_u8 > 0).mean() * 100.0
    print(f"[OK] Cleaned ({mode}) -> {out_path} | coverage={kept_pct:.1f}% | erode={erode_px}px | floor={alpha_floor}")

    # Step 6: Automatic v3.1 geometric hard-cut & gray-blob audit
    report = audit_layer_array(out_rgba)
    if not report["passed"]:
        for iss in report["issues"]:
            print(f"[AUDIT WARN] {out_path}: {iss}", file=sys.stderr)
        if strict_audit:
            print("❌ Strict audit failed: re-isolate layer with organic semantic contours (no bounding-box crops!).", file=sys.stderr)
            sys.exit(3)
    else:
        print(f"[AUDIT PASS] {out_path}: no interior straight-line hard cuts or flat gray patches detected.")


def verify_stack(orig_path: str, layer_paths: list, out_compare_path: str = None, strict_audit: bool = False):
    """Zero-displacement t=0 stack verification + geometric hard-cut audit on all foreground layers."""
    orig = Image.open(orig_path).convert("RGBA")
    bg = Image.open(layer_paths[-1]).convert("RGBA")
    if bg.size != orig.size:
        bg = bg.resize(orig.size, Image.LANCZOS)

    comp = bg.copy()
    any_audit_fail = False
    for lp in reversed(layer_paths[:-1]):
        fg = Image.open(lp).convert("RGBA")
        if fg.size != orig.size:
            fg = fg.resize(orig.size, Image.LANCZOS)
        rep = audit_layer_array(np.array(fg))
        if not rep["passed"]:
            any_audit_fail = True
            for iss in rep["issues"]:
                print(f"[AUDIT FAIL] {lp}: {iss}", file=sys.stderr)
        comp = Image.alpha_composite(comp, fg)

    diff = np.abs(np.array(comp.convert("RGB"), dtype=np.float32) - np.array(orig.convert("RGB"), dtype=np.float32))
    mean_err = float(diff.mean())
    high_err_pct = float((diff.mean(axis=-1) > 25.0).mean() * 100.0)
    print(f"[VERIFY] t=0 composite vs original | mean_abs_diff={mean_err:.2f}/255 | pixels_diff>25={high_err_pct:.2f}%")

    if out_compare_path:
        heat = np.clip(diff.mean(axis=-1) * 4.0, 0, 255).astype(np.uint8)
        Image.fromarray(heat, mode="L").save(out_compare_path)
        print(f"[VERIFY] Saved diff heatmap -> {out_compare_path}")

    if strict_audit and any_audit_fail:
        print("❌ Stack verification failed geometric hard-cut / gray-blob audit!", file=sys.stderr)
        sys.exit(3)


def main():
    p = argparse.ArgumentParser(description="Visual Reading Studio v3.1 Layer Cleaner & Hard-Cut Auditor")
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
    c.add_argument("--strict", action="store_true", help="Exit non-zero if geometric hard cuts or flat gray blobs are found")

    a = sub.add_parser("audit", help="Audit an existing foreground PNG for straight-line hard cuts or gray fill blobs")
    a.add_argument("--layer", required=True, help="Foreground RGBA PNG path to audit")
    a.add_argument("--strict", action="store_true", help="Exit non-zero if audit fails")

    v = sub.add_parser("verify", help="Verify t=0 zero-displacement composite and audit all foreground layers")
    v.add_argument("--orig", required=True, help="Original 1:1 painting path")
    v.add_argument("--layers", nargs="+", required=True, help="Ordered layers L1 L2 ... Ln (last must be background)")
    v.add_argument("--diff-out", default=None, help="Optional diff heatmap PNG output path")
    v.add_argument("--strict", action="store_true", help="Exit non-zero if any foreground layer fails artifact audit")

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
            strict_audit=args.strict,
        )
    elif args.cmd == "audit":
        arr = np.array(Image.open(args.layer).convert("RGBA"))
        rep = audit_layer_array(arr)
        if rep["passed"]:
            print(f"[AUDIT PASS] {args.layer}: clean organic contours.")
        else:
            for iss in rep["issues"]:
                print(f"[AUDIT FAIL] {args.layer}: {iss}", file=sys.stderr)
            if args.strict:
                sys.exit(3)
    elif args.cmd == "verify":
        verify_stack(args.orig, args.layers, args.diff_out, strict_audit=args.strict)


if __name__ == "__main__":
    main()
