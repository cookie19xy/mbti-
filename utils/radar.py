"""
雷达图生成器 — matplotlib 后端生成静态图片
"""
import math
import tempfile
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
from backend.models.state import AssessmentState, DimensionState


# ── 中文字体 ──────────────────────────────────────────────
def _get_cjk_font():
    """尝试加载中文字体，降级到 sans-serif"""
    candidates = [
        "Microsoft YaHei", "SimHei", "Noto Sans CJK SC",
        "WenQuanYi Micro Hei", "Source Han Sans SC",
        "PingFang SC", "Heiti SC",
    ]
    available = {f.name for f in fm.fontManager.ttflist}
    for name in candidates:
        if name in available:
            return fm.FontProperties(family=name)
    return fm.FontProperties(family="sans-serif")


# ── 临时文件管理 ──────────────────────────────────────
_last_radar_file: str | None = None


def _cleanup_old_radar():
    global _last_radar_file
    if _last_radar_file and os.path.exists(_last_radar_file):
        try:
            os.unlink(_last_radar_file)
        except OSError:
            pass
        _last_radar_file = None


# ── 雷达图绘制 ──────────────────────────────────────────
def generate_radar_chart(
    state: AssessmentState,
    highlight: dict[str, int] | None = None,
) -> str:
    """
    生成人格雷达图，返回临时 PNG 文件路径。
    
    Args:
        state: 评估状态
        highlight: 可选的高亮维度 {key: value}，用于调参对比
    Returns:
        临时 PNG 文件的绝对路径（空字符串表示无数据）
    """
    dims = list(state.dimensions.values()) + list(state.dynamic_dimensions.values())
    if not dims:
        return ""

    labels = [d.label for d in dims]
    values = [d.value for d in dims]
    N = len(labels)
    angles = [n / N * 2 * math.pi for n in range(N)]
    angles += angles[:1]  # 闭合

    font = _get_cjk_font()

    fig, ax = plt.subplots(figsize=(5, 5), subplot_kw={"projection": "polar"})
    # 透明背景 — 兼容亮/暗主题
    fig.patch.set_alpha(0)
    ax.set_facecolor("none")

    # 主数据
    plot_values = values + values[:1]
    ax.fill(angles, plot_values, color="#38bdf8", alpha=0.25)
    ax.plot(angles, plot_values, color="#38bdf8", linewidth=2, marker="o", markersize=6)

    # 高亮对比（调参后）
    if highlight:
        highlight_vals = [highlight.get(d.key, d.value) for d in dims]
        highlight_vals += highlight_vals[:1]
        ax.fill(angles, highlight_vals, color="#f472b6", alpha=0.2)
        ax.plot(angles, highlight_vals, color="#f472b6", linewidth=2, linestyle="--", marker="s", markersize=6)

    # 刻度
    ax.set_ylim(0, 100)
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.set_yticklabels(["20", "40", "60", "80", "100"], color="#666666", fontsize=7, fontproperties=font)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, color="#333333", fontsize=10, fontproperties=font)

    # 网格
    ax.xaxis.grid(True, color="#cccccc", linewidth=0.5)
    ax.yaxis.grid(True, color="#cccccc", linewidth=0.5)
    ax.spines["polar"].set_color("#cccccc")

    # 左/右标注
    for i, d in enumerate(dims):
        angle = angles[i]
        ax.annotate(
            d.left_label, xy=(angle, 100), fontsize=7,
            color="#888888", ha="center", va="top", fontproperties=font,
        )
        ax.annotate(
            d.right_label, xy=(angle, 100), fontsize=7,
            color="#888888", ha="center", va="bottom", fontproperties=font,
        )

    # 保存到临时文件（避免 base64 数据 URL 被 Gradio 误解析为路径）
    _cleanup_old_radar()
    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    fig.savefig(tmp, format="png", dpi=120, bbox_inches="tight",
                facecolor="none", edgecolor="none", transparent=True)
    plt.close(fig)
    tmp.close()
    _last_radar_file = tmp.name
    return tmp.name


def generate_comparison_chart(
    before: AssessmentState,
    after: dict[str, int],
) -> str:
    """生成调参前后对比雷达图，返回临时文件路径"""
    return generate_radar_chart(before, highlight=after)
