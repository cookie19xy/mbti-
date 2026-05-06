"""
MBTI# 前端自定义样式 — 玻璃态主题（兼容亮/暗）
"""

CUSTOM_CSS = """
/* ── 全局 ──────────────────────────────────── */
.gradio-container {
    max-width: 1400px !important;
    margin: 0 auto !important;
}

/* ── 标题区 ───────────────────────────────── */
.app-title {
    text-align: center;
    padding: 0.5rem 0 0.2rem;
}
.app-title h1 {
    font-size: 2rem;
    font-weight: 700;
    background: linear-gradient(135deg, #38bdf8, #818cf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.app-title p {
    opacity: 0.6;
    font-size: 0.9rem;
}

/* ── 玻璃卡片 ─────────────────────────────── */
.glass-card {
    background: rgba(128, 128, 128, 0.06) !important;
    backdrop-filter: blur(20px) !important;
    -webkit-backdrop-filter: blur(20px) !important;
    border: 1px solid rgba(128, 128, 128, 0.15) !important;
    border-radius: 16px !important;
    box-shadow: 0 4px 24px rgba(0, 0, 0, 0.06) !important;
}

/* ── 聊天区域 ─────────────────────────────── */
.chatbot-wrapper {
    border-radius: 16px !important;
    overflow: hidden !important;
}

/* ── 输入框 ───────────────────────────────── */
.input-row textarea {
    border-radius: 12px !important;
    font-size: 0.95rem !important;
    padding: 12px 16px !important;
    transition: border-color 0.2s !important;
    box-shadow: none !important;
}
.input-row textarea:focus {
    outline: none !important;
}

/* ── 按钮 ─────────────────────────────────── */
button.primary {
    background: linear-gradient(135deg, #38bdf8, #818cf8) !important;
    border: none !important;
    border-radius: 10px !important;
    color: #fff !important;
    font-weight: 600 !important;
    padding: 10px 20px !important;
    transition: transform 0.15s, box-shadow 0.15s !important;
}
button.primary:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 20px rgba(56, 189, 248, 0.35) !important;
}

/* ── 调参面板 ─────────────────────────────── */
.slider-panel {
    background: rgba(128, 128, 128, 0.05) !important;
    backdrop-filter: blur(20px) !important;
    border: 1px solid rgba(128, 128, 128, 0.12) !important;
    border-radius: 16px !important;
    padding: 20px !important;
    margin-top: 12px !important;
}
.slider-panel h3 {
    font-size: 1.1rem !important;
    margin-bottom: 12px !important;
}
.slider-panel label {
    font-size: 0.85rem !important;
    opacity: 0.75;
}

/* ── 标签 ─────────────────────────────────── */
.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 500;
}
.badge-accent {
    background: rgba(56, 189, 248, 0.15);
    color: #38bdf8;
}

/* ── 响应式 ───────────────────────────────── */
@media (max-width: 768px) {
    .gradio-container {
        padding: 8px !important;
    }
    .app-title h1 {
        font-size: 1.5rem;
    }
}

/* ── 滚动条 ───────────────────────────────── */
::-webkit-scrollbar {
    width: 6px;
}
::-webkit-scrollbar-track {
    background: transparent;
}
::-webkit-scrollbar-thumb {
    background: rgba(128, 128, 128, 0.25);
    border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
    background: rgba(128, 128, 128, 0.45);
}
"""