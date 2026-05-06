"""
MBTI# 国际化文本 — 中文 / English
"""
from typing import Literal

Lang = Literal["zh", "en"]

TEXTS: dict[str, dict[Lang, str]] = {
    # ── 标题 ──
    "app_title": {
        "zh": "🔮 MBTI# 多维人格测绘",
        "en": "🔮 MBTI# Multidimensional Personality Mapper",
    },
    "app_subtitle": {
        "zh": "用自然对话探索你的人格光谱 · AI 驱动 · 实时交互",
        "en": "Explore your personality spectrum through natural conversation · AI-powered · Real-time",
    },

    # ── AI 介绍 ──
    "ai_name": {
        "zh": "星溯",
        "en": "Starseer",
    },
    "ai_greeting": {
        "zh": "👋 你好！我是「{name}」，一位人格分析师。\n\n"
              "我不会让你填问卷——我们就像朋友一样聊聊天。\n"
              "可以从任何话题开始：你最近在忙什么？或者今天心情如何？",
        "en": "👋 Hi! I'm {name}, a personality analyst.\n\n"
              "No questionnaires — let's just chat like friends.\n"
              "Start anywhere: what's been on your mind lately? Or how are you feeling today?",
    },

    # ── 命令提示 ──
    "cmd_hint": {
        "zh": "**命令**: `/status` 查看进度 · `/report` 生成报告 · `/reset` 重置  |  Enter 发送 · Shift+Enter 换行",
        "en": "**Commands**: `/status` progress · `/report` generate report · `/reset` restart  |  Enter send · Shift+Enter newline",
    },

    # ── 输入框 ──
    "input_placeholder": {
        "zh": "输入你的想法… (Enter 发送, Shift+Enter 换行)",
        "en": "Share your thoughts… (Enter to send, Shift+Enter for newline)",
    },
    "send_btn": {
        "zh": "发送",
        "en": "Send",
    },

    # ── 重置 ──
    "reset_msg": {
        "zh": "🔄 评估状态已重置。让我们重新开始吧！",
        "en": "🔄 Assessment reset. Let's start fresh!",
    },

    # ── 状态 ──
    "status_title": {
        "zh": "📊 **评估进度**",
        "en": "📊 **Assessment Progress**",
    },
    "status_phase": {
        "zh": "阶段",
        "en": "Phase",
    },
    "status_rounds": {
        "zh": "已对话轮数",
        "en": "Rounds",
    },
    "status_dims": {
        "zh": "置信维度",
        "en": "Confident dims",
    },
    "status_persona": {
        "zh": "人格昵称",
        "en": "Persona",
    },
    "status_not_set": {
        "zh": "尚未确定",
        "en": "TBD",
    },
    "status_footer": {
        "zh": "输入 `/report` 查看完整报告，或继续聊天让我更了解你。",
        "en": "Type `/report` for the full report, or keep chatting so I can learn more about you.",
    },

    # ── 报告 ──
    "report_title": {
        "zh": "## 🧬 人格画像：{name}",
        "en": "## 🧬 Personality Portrait: {name}",
    },
    "report_default_name": {
        "zh": "独特的你",
        "en": "Unique You",
    },
    "report_confidence": {
        "zh": "置信度",
        "en": "Confidence",
    },
    "report_dynamic_title": {
        "zh": "### 🌟 动态维度",
        "en": "### 🌟 Dynamic Dimensions",
    },
    "report_epigraph": {
        "zh": "你是一本还没翻完的书。",
        "en": "You are a book still being written.",
    },
    "report_tune_hint": {
        "zh": "💡 **调参提示**：拖动下方滑块可以模拟不同场景下的你，比如「职场模式」「社交模式」。",
        "en": "💡 **Tuning tip**: drag the sliders below to simulate different scenarios, e.g. 'work mode' or 'social mode'.",
    },

    # ── 雷达图 ──
    "radar_label": {
        "zh": "人格雷达图",
        "en": "Personality Radar",
    },

    # ── 调参面板 ──
    "tune_title": {
        "zh": "### 🎚️ 人格调参",
        "en": "### 🎚️ Personality Tuning",
    },
    "tune_desc": {
        "zh": "拖动滑块模拟不同场景下的自己，雷达图实时更新。",
        "en": "Drag sliders to simulate yourself in different scenarios. Radar updates live.",
    },
    "tune_preview_default": {
        "zh": "拖动滑块查看不同人格配置下的雷达图变化。",
        "en": "Drag the sliders to see how the radar changes across configurations.",
    },
    "tune_preview_title": {
        "zh": "**调参预览**",
        "en": "**Tuning Preview**",
    },

    # ── 阶段翻译 ──
    "phase_greeting": {"zh": "问候", "en": "Greeting"},
    "phase_chatting": {"zh": "闲聊", "en": "Chatting"},
    "phase_assessing": {"zh": "评估中", "en": "Assessing"},
    "phase_complete": {"zh": "完成", "en": "Complete"},

    # ── 语言切换 ──
    "lang_label": {
        "zh": "语言 / Language",
        "en": "Language / 语言",
    },
}

# 维度标签 / 滑块
DIMENSION_TEXTS: dict[str, dict[Lang, dict[str, str]]] = {
    "energy_source": {
        "zh": {"label": "能量来源", "left": "独处充电", "right": "社交充电"},
        "en": {"label": "Energy Source", "left": "Recharges Alone", "right": "Recharges Socially"},
    },
    "decision_mode": {
        "zh": {"label": "决策模式", "left": "逻辑分析", "right": "情感考量"},
        "en": {"label": "Decision Mode", "left": "Logical Analysis", "right": "Emotional Consideration"},
    },
    "social_resilience": {
        "zh": {"label": "社交弹性", "left": "慢热谨慎", "right": "自来熟络"},
        "en": {"label": "Social Resilience", "left": "Slow to Warm", "right": "Instantly Sociable"},
    },
    "info_processing": {
        "zh": {"label": "信息加工", "left": "直觉整体", "right": "细节导向"},
        "en": {"label": "Info Processing", "left": "Intuitive / Big-picture", "right": "Detail-oriented"},
    },
    "stress_response": {
        "zh": {"label": "压力反应", "left": "内化消化", "right": "外化释放"},
        "en": {"label": "Stress Response", "left": "Internalizes", "right": "Externalizes"},
    },
    "change_attitude": {
        "zh": {"label": "变化态度", "left": "稳定可靠", "right": "拥抱变化"},
        "en": {"label": "Change Attitude", "left": "Stability-seeking", "right": "Change-embracing"},
    },
    "conflict_style": {
        "zh": {"label": "冲突风格", "left": "回避妥协", "right": "直面冲突"},
        "en": {"label": "Conflict Style", "left": "Avoids / Compromises", "right": "Confronts Directly"},
    },
    "self_disclosure": {
        "zh": {"label": "自我披露", "left": "保留边界", "right": "坦诚开放"},
        "en": {"label": "Self-disclosure", "left": "Guarded", "right": "Open Book"},
    },
}


def t(key: str, lang: Lang = "zh", **kwargs) -> str:
    """获取翻译文本"""
    entry = TEXTS.get(key, {})
    text = entry.get(lang) or entry.get("zh", key)
    if kwargs:
        text = text.format(**kwargs)
    return text


def dim_label(key: str, lang: Lang = "zh") -> str:
    """维度标签"""
    return DIMENSION_TEXTS.get(key, {}).get(lang, {}).get("label", key)


def dim_left(key: str, lang: Lang = "zh") -> str:
    return DIMENSION_TEXTS.get(key, {}).get(lang, {}).get("left", "")


def dim_right(key: str, lang: Lang = "zh") -> str:
    return DIMENSION_TEXTS.get(key, {}).get(lang, {}).get("right", "")


def phase_name(phase: str, lang: Lang = "zh") -> str:
    return t(f"phase_{phase}", lang)
