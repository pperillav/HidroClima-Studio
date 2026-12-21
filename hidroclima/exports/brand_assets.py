"""Generador de identidad visual, logos vectoriales e icono HD para HidroClima Studio."""

from __future__ import annotations

import os
from pathlib import Path

from hidroclima.config import DATA_DIR

if "MPLCONFIGDIR" not in os.environ:
    _mpl_cache = DATA_DIR.parent / ".cache" / "matplotlib"
    try:
        _mpl_cache.mkdir(parents=True, exist_ok=True)
        os.environ["MPLCONFIGDIR"] = str(_mpl_cache)
    except OSError:
        pass

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch, Polygon
from matplotlib.path import Path as MplPath
import numpy as np
from PIL import Image


def _draw_emblem(ax: plt.Axes, dark_bg: bool = False) -> None:
    """Dibuja el emblema arquitectónico de HidroClima Studio (barras IDF + curva exponencial)."""
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect("equal")
    ax.axis("off")

    primary = "#38BDF8" if dark_bg else "#005F9E"
    cyan = "#0EA5E9" if dark_bg else "#0284C7"
    teal = "#2DD4BF" if dark_bg else "#0F766E"
    ink = "#F8FAFC" if dark_bg else "#0F172A"
    border_c = "#334155" if dark_bg else "#CBD5E1"
    bg_c = "#0F172A" if dark_bg else "#F8FAFC"

    frame = FancyBboxPatch(
        (6, 6), 88, 88,
        boxstyle="round,pad=0.0,rounding_size=16",
        facecolor=bg_c,
        edgecolor=border_c,
        linewidth=3.2,
        zorder=1,
    )
    ax.add_patch(frame)

    # Eje datum base horizontal
    ax.plot([17, 83], [24, 24], color="#94A3B8" if dark_bg else "#334155", linewidth=3.0, solid_capstyle="round", zorder=2)

    # Tres barras calibradas de intensidad IDF
    bars = [
        (22, 12, 44, primary),
        (41, 12, 30, cyan),
        (60, 12, 19, teal),
    ]
    for bx, bw, bh, col in bars:
        rect = FancyBboxPatch(
            (bx, 24), bw, bh,
            boxstyle="round,pad=0.0,rounding_size=2.0",
            facecolor=col,
            edgecolor="none",
            zorder=3,
        )
        ax.add_patch(rect)

    # Curva exponencial suave IDF
    xs = np.linspace(20, 82, 80)
    ys = 32.0 + 46.0 * np.exp(-0.045 * (xs - 19.0))
    ax.plot(xs, ys, color=ink, linewidth=3.4, solid_capstyle="round", zorder=5)

    # Nodos calibrados sobre curva
    ax.add_patch(Circle((28, 63), radius=3.8, facecolor="#D97706", edgecolor="#FFFFFF", linewidth=1.6, zorder=6))
    ax.add_patch(Circle((66, 38), radius=3.4, facecolor=teal, edgecolor="#FFFFFF", linewidth=1.6, zorder=6))


def generate_brand_assets(static_dir: Path | None = None) -> dict[str, Path]:
    """Genera PNGs del logo (emblema claro/oscuro, banner horizontal) y el archivo .ico."""
    target_dir = static_dir or (Path(__file__).resolve().parent.parent / "static")
    target_dir.mkdir(parents=True, exist_ok=True)

    paths: dict[str, Path] = {}

    # 1. Emblema para fondos claros (portadas blancas de manuales, informes, UI header)
    for name, dark_bg in (("logo_mark_light.png", False), ("logo_mark_dark.png", True)):
        fig = plt.figure(figsize=(3.0, 3.0), dpi=220)
        ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
        fig.patch.set_alpha(0.0)
        ax.patch.set_alpha(0.0)
        _draw_emblem(ax, dark_bg=dark_bg)
        out_p = target_dir / name
        fig.savefig(out_p, transparent=True, dpi=220)
        plt.close(fig)
        paths[name] = out_p

    # 2. Lockup horizontal (Emblema + Wordmark) para franja inferior oscura de portadas de manuales
    fig = plt.figure(figsize=(6.8, 1.45), dpi=240)
    fig.patch.set_facecolor("#0B192C")
    ax_ico = fig.add_axes([0.02, 0.08, 0.19, 0.84])
    ax_ico.patch.set_alpha(0.0)
    _draw_emblem(ax_ico, dark_bg=True)

    ax_txt = fig.add_axes([0.23, 0.05, 0.75, 0.90])
    ax_txt.axis("off")
    ax_txt.text(0.0, 0.62, "HIDROCLIMA STUDIO", fontsize=23, fontweight="bold", color="#FFFFFF", family="DejaVu Sans")
    ax_txt.text(
        0.0,
        0.24,
        "HYDROLOGY  ·  GEOTECHNICS SGC  ·  PAVEMENTS TMAP  ·  CLIMATE",
        fontsize=8.8,
        fontweight="bold",
        color="#38BDF8",
        family="DejaVu Sans",
    )
    lockup_p = target_dir / "logo_lockup_dark.png"
    fig.savefig(lockup_p, facecolor="#0B192C", dpi=240)
    plt.close(fig)
    paths["logo_lockup_dark.png"] = lockup_p

    # 3. Lockup claro para encabezados de reportes PDF y Centro de Ayuda
    fig2 = plt.figure(figsize=(6.4, 1.25), dpi=240)
    fig2.patch.set_alpha(0.0)
    ax_ico2 = fig2.add_axes([0.01, 0.06, 0.18, 0.88])
    ax_ico2.patch.set_alpha(0.0)
    _draw_emblem(ax_ico2, dark_bg=False)
    ax_txt2 = fig2.add_axes([0.21, 0.05, 0.78, 0.90])
    ax_txt2.axis("off")
    ax_txt2.text(0.0, 0.62, "HidroClima Studio", fontsize=21, fontweight="bold", color="#0B192C", family="DejaVu Sans")
    ax_txt2.text(
        0.0,
        0.24,
        "Hidrología IDF · Geotecnia SGC · Pavimentos TMAP · Climatología ANLA",
        fontsize=8.8,
        fontweight="bold",
        color="#0072B2",
        family="DejaVu Sans",
    )
    lockup_light = target_dir / "logo_lockup_light.png"
    fig2.savefig(lockup_light, transparent=True, dpi=240)
    plt.close(fig2)
    paths["logo_lockup_light.png"] = lockup_light

    # 4. Icono multi-resolución Windows (.ico) actualizado con el nuevo emblema
    img = Image.open(paths["logo_mark_light.png"]).convert("RGBA")
    ico_p = target_dir / "hidroclima_studio.ico"
    img.save(ico_p, format="ICO", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    paths["hidroclima_studio.ico"] = ico_p
    return paths


if __name__ == "__main__":
    created = generate_brand_assets()
    for k, v in created.items():
        print(f"{k}: {v} ({v.stat().st_size} bytes)")
