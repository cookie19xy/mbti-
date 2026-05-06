"""
MBTI# 多维人格测绘系统 v3.1 — 主入口
────────────────────────────────────
流式对话 + 按需雷达图 + 可视化调参面板 + 中英双语
"""
import json
import re
import traceback
import gradio as gr
from dotenv import load_dotenv

from backend.api.deepseek import chat_stream, chat_complete
from backend.models.state import (
    AssessmentState, DimensionState,
    create_initial_state, get_assessment_payload,
)
from backend.agent.prompts import (
    build_system_prompt, build_extract_prompt,
)
from frontend.ui.style import CUSTOM_CSS
from frontend.ui.i18n import t, dim_label, phase_name, Lang
from utils.radar import generate_radar_chart, generate_comparison_chart

load_dotenv()

# ── 滑块 key 列表 ─────────────────────────────────────
SLIDER_KEYS = [
    "energy_source", "decision_mode", "social_resilience",
    "info_processing", "stress_response", "change_attitude",
    "conflict_style", "self_disclosure",
]

AI_NAME_ZH = t("ai_name", "zh")
AI_NAME_EN = t("ai_name", "en")


# ── JSON 容错解析 ─────────────────────────────────────────
def _safe_parse_json(text: str) -> dict:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass
    return {}


def _apply_extraction(data: dict, state: AssessmentState) -> AssessmentState:
    if "phase" in data and data["phase"]:
        state.phase = data["phase"]
    if "persona_name" in data and data["persona_name"]:
        state.persona_name = data["persona_name"]
    if "summary" in data and data["summary"]:
        state.summary = data["summary"]
    for dim_data in data.get("dimensions", []):
        key = dim_data.get("key", "")
        if key in state.dimensions:
            d = state.dimensions[key]
            d.value = int(dim_data.get("value", d.value))
            d.confidence = float(dim_data.get("confidence", d.confidence))
            d.value = max(0, min(100, d.value))
            d.confidence = max(0.0, min(1.0, d.confidence))
    for dim_data in data.get("new_dynamic_dimensions", []):
        key = dim_data.get("key", "")
        if key and key not in state.dynamic_dimensions:
            state.dynamic_dimensions[key] = DimensionState(
                key=key,
                label=dim_data.get("label", key),
                value=int(dim_data.get("value", 50)),
                confidence=float(dim_data.get("confidence", 0.4)),
                left_label=dim_data.get("left", "低"),
                right_label=dim_data.get("right", "高"),
            )
    return state


def _format_history(history: list[dict], lang: Lang = "zh") -> str:
    lines = []
    user_tag = "👤 用户" if lang == "zh" else "👤 User"
    ai_tag = f"🔮 {AI_NAME_ZH}" if lang == "zh" else f"🔮 {AI_NAME_EN}"
    for msg in history:
        role = msg.get("role", "")
        content = msg.get("content", "")
        tag = user_tag if role == "user" else ai_tag
        lines.append(f"{tag}: {content}")
    return "\n".join(lines)


# ── 雷达图安全封装 ──────────────────────────────────────
def _safe_radar(state: AssessmentState, highlight: dict | None = None) -> str:
    try:
        return generate_radar_chart(state, highlight=highlight)
    except Exception:
        traceback.print_exc()
        return ""


def _safe_comparison(state: AssessmentState, mapping: dict) -> str:
    try:
        return generate_comparison_chart(state, mapping)
    except Exception:
        traceback.print_exc()
        return ""


# ── 核心对话处理器 ────────────────────────────────────────
def respond(
    message: str,
    history: list[dict],
    state: AssessmentState,
    lang: str,
) -> tuple:
    """
    流式对话生成器。
    Yields: (chat_history, state, radar_update, panel_update)
    """
    def _radar_upd(path: str, vis: bool):
        return gr.update(value=path, visible=vis) if path else gr.update(visible=vis)

    cmd = message.strip().lower()

    # ── /reset ────────────────────────────
    if cmd == "/reset":
        state = create_initial_state()
        new_history = list(history) + [
            {"role": "user", "content": message},
            {"role": "assistant", "content": t("reset_msg", lang)},
        ]
        yield new_history, state, gr.update(visible=False), gr.update(visible=False)
        return

    # ── /status ───────────────────────────
    if cmd == "/status":
        dims_done = sum(1 for d in state.dimensions.values() if d.confidence >= 0.5)
        status_msg = (
            f"{t('status_title', lang)}\n"
            f"- {t('status_phase', lang)}: {phase_name(state.phase, lang)}\n"
            f"- {t('status_rounds', lang)}: {state.round_count}\n"
            f"- {t('status_dims', lang)}: {dims_done}/8\n"
            f"- {t('status_persona', lang)}: {state.persona_name or t('status_not_set', lang)}\n\n"
            f"{t('status_footer', lang)}"
        )
        radar_path = _safe_radar(state)
        new_history = list(history) + [
            {"role": "user", "content": message},
            {"role": "assistant", "content": status_msg},
        ]
        yield new_history, state, _radar_upd(radar_path, True), gr.update(visible=False)
        return

    # ── /report ───────────────────────────
    if cmd == "/report":
        state.phase = "complete"
        report = _build_report(state, lang)
        radar_path = _safe_radar(state)
        new_history = list(history) + [
            {"role": "user", "content": message},
            {"role": "assistant", "content": report},
        ]
        yield new_history, state, _radar_upd(radar_path, True), gr.update(visible=False)
        return

    # ── 正常对话 ───────────────────────────
    system_prompt = build_system_prompt(state, lang=lang)
    api_messages = [{"role": "system", "content": system_prompt}]
    for msg in history[-20:]:
        api_messages.append({"role": msg["role"], "content": msg["content"]})
    api_messages.append({"role": "user", "content": message})

    # 阶段 1：流式输出
    full_response = ""
    for partial in chat_stream(api_messages, temperature=0.8):
        full_response = partial
        new_history = list(history) + [
            {"role": "user", "content": message},
            {"role": "assistant", "content": partial},
        ]
        yield new_history, state, gr.update(visible=False), gr.update(visible=False)

    # 阶段 2：后台评估更新
    state.round_count += 1
    try:
        conv_text = _format_history(
            history[-10:] + [
                {"role": "user", "content": message},
                {"role": "assistant", "content": full_response},
            ],
            lang=lang,
        )
        extract_prompt = build_extract_prompt(state, conv_text, lang=lang)
        extract_messages = [{"role": "user", "content": extract_prompt}]
        json_str = chat_complete(extract_messages, temperature=0.3, max_tokens=512)
        data = _safe_parse_json(json_str)
        if data:
            state = _apply_extraction(data, state)
    except Exception:
        pass

    # 阶段 3：按需雷达图
    show_radar = state.phase == "complete"
    radar_path = _safe_radar(state) if show_radar else ""

    final_history = list(history) + [
        {"role": "user", "content": message},
        {"role": "assistant", "content": full_response},
    ]
    yield final_history, state, _radar_upd(radar_path, show_radar), gr.update(visible=False)


# ── 报告生成 ──────────────────────────────────────────────
def _build_report(state: AssessmentState, lang: Lang = "zh") -> str:
    dims = list(state.dimensions.values())
    persona = state.persona_name or t("report_default_name", lang)
    lines = [t("report_title", lang, name=persona), ""]
    for d in dims:
        bar = "█" * (d.value // 10) + "░" * (10 - d.value // 10)
        lines.append(f"### {d.label}  `{d.value}`")
        lines.append(f"{d.left_label} {bar} {d.right_label}")
        lines.append(f"*{t('report_confidence', lang)}: {d.confidence:.0%}*")
        lines.append("")
    if state.dynamic_dimensions:
        lines.append(t("report_dynamic_title", lang))
        for d in state.dynamic_dimensions.values():
            lines.append(f"- **{d.label}**: {d.value} ({d.left_label} – {d.right_label})")
        lines.append("")
    lines.append("---")
    lines.append(f"> {state.summary or t('report_epigraph', lang)}")
    if state.phase == "complete":
        lines.append("")
        lines.append(t("report_tune_hint", lang))
    return "\n".join(lines)


# ── 调参回调 ──────────────────────────────────────────────
def on_slider_change(
    e_src: int, d_mode: int, s_res: int, i_proc: int,
    s_resp: int, c_att: int, c_sty: int, s_disc: int,
    state: AssessmentState, lang: str,
) -> tuple[str, str]:
    mapping = dict(zip(SLIDER_KEYS, [e_src, d_mode, s_res, i_proc, s_resp, c_att, c_sty, s_disc]))
    comparison_b64 = _safe_comparison(state, mapping)
    diffs = []
    for key, new_val in mapping.items():
        if key in state.dimensions:
            old_val = state.dimensions[key].value
            delta = new_val - old_val
            if abs(delta) >= 5:
                direction = "↑" if delta > 0 else "↓"
                diffs.append(f"{state.dimensions[key].label}: {old_val} → {new_val} {direction}{abs(delta)}")
    if diffs:
        pushed = t("tune_preview_title", lang) + "\n" + "\n".join(f"- {d}" for d in diffs)
    else:
        pushed = t("tune_preview_default", lang)
    return comparison_b64, pushed


# ── Gradio 界面 ───────────────────────────────────────────
def build_ui() -> gr.Blocks:
    with gr.Blocks(title="MBTI# 多维人格测绘") as demo:

        # ── 状态 ─────────────────────────────
        state = gr.State(create_initial_state())
        lang_state = gr.State("zh")

        # ── 语言切换 + 标题 ─────────────────
        with gr.Row(elem_classes="app-title"):
            gr.HTML("""
            <div style="text-align:center;">
                <h1>🔮 MBTI<span style="color:#38bdf8;">#</span> 多维人格测绘</h1>
                <p>用自然对话探索你的人格光谱 · AI 驱动 · 实时交互</p>
            </div>
            """)

        # 语言切换条
        with gr.Row():
            lang_radio = gr.Radio(
                choices=[("🇨🇳 中文", "zh"), ("🇬🇧 English", "en")],
                value="zh",
                label=t("lang_label", "zh"),
                interactive=True,
            )

        with gr.Row(equal_height=False):
            # ── 左栏：对话区 ──────────────────
            with gr.Column(scale=3, elem_classes="glass-card"):
                chatbot = gr.Chatbot(
                    value=[{"role": "assistant",
                            "content": t("ai_greeting", "zh", name=AI_NAME_ZH)}],
                    elem_classes="chatbot-wrapper",
                    avatar_images=(None, None),
                    height=520,
                )

                with gr.Row(elem_classes="input-row"):
                    msg = gr.Textbox(
                        placeholder=t("input_placeholder", "zh"),
                        scale=9,
                        lines=1,
                        max_lines=5,
                        show_label=False,
                        container=False,
                    )
                    send_btn = gr.Button(t("send_btn", "zh"), variant="primary", scale=1, elem_classes="primary")

                cmd_hint = gr.Markdown(t("cmd_hint", "zh"), elem_id="cmd-hint")

            # ── 右栏：雷达图 + 调参 ────────────
            with gr.Column(scale=2, visible=True) as right_col:
                radar_display = gr.Image(
                    label=t("radar_label", "zh"),
                    visible=False,
                    show_label=True,
                    container=True,
                    elem_classes="glass-card",
                )

                with gr.Group(visible=False, elem_classes="slider-panel") as tune_panel:
                    tune_title_md = gr.Markdown(t("tune_title", "zh"))
                    tune_desc_md = gr.Markdown(t("tune_desc", "zh"))

                    e_src = gr.Slider(0, 100, value=50, step=1,
                                      label=dim_label("energy_source", "zh"))
                    d_mode = gr.Slider(0, 100, value=50, step=1,
                                       label=dim_label("decision_mode", "zh"))
                    s_res = gr.Slider(0, 100, value=50, step=1,
                                      label=dim_label("social_resilience", "zh"))
                    i_proc = gr.Slider(0, 100, value=50, step=1,
                                       label=dim_label("info_processing", "zh"))
                    s_resp = gr.Slider(0, 100, value=50, step=1,
                                       label=dim_label("stress_response", "zh"))
                    c_att = gr.Slider(0, 100, value=50, step=1,
                                      label=dim_label("change_attitude", "zh"))
                    c_sty = gr.Slider(0, 100, value=50, step=1,
                                      label=dim_label("conflict_style", "zh"))
                    s_disc = gr.Slider(0, 100, value=50, step=1,
                                       label=dim_label("self_disclosure", "zh"))

                tune_status = gr.Markdown(visible=False)

        # ── 滑块列表 ────────────────────────
        all_sliders = [e_src, d_mode, s_res, i_proc, s_resp, c_att, c_sty, s_disc]

        # ── 语言切换逻辑 ──────────────────────
        def on_lang_change(lang: str):
            """语言切换时更新所有可见 UI 文本（不覆盖聊天记录）"""
            return [
                gr.update(placeholder=t("input_placeholder", lang)),          # msg
                gr.update(value=t("send_btn", lang)),                         # send_btn
                gr.update(value=t("cmd_hint", lang)),                         # cmd_hint
                gr.update(label=t("radar_label", lang)),                      # radar_display
                gr.update(value=t("tune_title", lang)),                       # tune_panel md 0
                gr.update(value=t("tune_desc", lang)),                        # tune_panel md 1
                gr.update(label=t("lang_label", lang)),                       # lang_radio
                # 滑块标签
                *[gr.update(label=dim_label(k, lang)) for k in SLIDER_KEYS],
            ]

        lang_radio.change(
            on_lang_change,
            [lang_radio],
            [msg, send_btn, cmd_hint, radar_display,
             tune_title_md, tune_desc_md,
             lang_radio, *all_sliders],
        ).then(lambda l: l, [lang_radio], [lang_state])

        # ── 滑块同步函数 ──────────────────────
        def sync_sliders(st: AssessmentState):
            return [
                gr.update(value=st.dimensions[k].value) if k in st.dimensions else gr.update()
                for k in SLIDER_KEYS
            ]

        # ── 事件绑定 ──────────────────────────
        def handle_submit(message, history, st, lang):
            yield from respond(message, history, st, lang)

        msg_submit = msg.submit(
            handle_submit,
            [msg, chatbot, state, lang_state],
            [chatbot, state, radar_display, tune_panel],
        )
        msg_submit.then(lambda: "", None, [msg])\
                   .then(sync_sliders, [state], all_sliders)

        send_click = send_btn.click(
            handle_submit,
            [msg, chatbot, state, lang_state],
            [chatbot, state, radar_display, tune_panel],
        )
        send_click.then(lambda: "", None, [msg])\
                   .then(sync_sliders, [state], all_sliders)

        # ── 滑块联动 ────────────────────────
        slider_inputs = all_sliders + [state, lang_state]
        for slider in all_sliders:
            slider.change(
                on_slider_change,
                slider_inputs,
                [radar_display, tune_status],
            )

    return demo


# ── 启动 ──────────────────────────────────────────────────
if __name__ == "__main__":
    demo = build_ui()
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        show_error=True,
        css=CUSTOM_CSS,
        theme=gr.themes.Soft(
            primary_hue="sky",
            secondary_hue="indigo",
            neutral_hue="slate",
        ),
    )
