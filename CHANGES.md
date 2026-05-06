# MBTI# v3.1 — 修改总结

## 本次会话完成的工作

从原始 `v3.0` 代码出发，解决了 **Gradio 6.0 兼容性问题**，新增了 **中英双语支持**、**调试日志系统**，修复了多个 **交互体验问题**。

---

## 一、Gradio 6.0 兼容性修复

Gradio 从 5.x 升级到 6.0 后，多个 API 发生了 breaking change，原始代码无法启动。

### 1.1 `Chatbot` 参数移除

| 移除的参数 | 原因 | 影响 |
|---|---|---|
| `type="messages"` | 6.0 中 "messages" 已是唯一格式 | 启动时 TypeError |
| `show_copy_button=True` | 被 `buttons` 参数替代，复制按钮默认已开启 | 启动时 TypeError |

### 1.2 `theme` / `css` 参数迁移

Gradio 6.0 不允许在 `gr.Blocks()` 构造函数中传入 `theme` 和 `css`，必须移到 `demo.launch()` 中。

```python
# 旧（5.x）
with gr.Blocks(css=..., theme=...) as demo:
    ...

# 新（6.0）
with gr.Blocks() as demo:
    ...
demo.launch(css=..., theme=...)
```

### 1.3 雷达图 `path too long` 崩溃 ★ 关键修复

**错误现象：**
```
ValueError: stat: path too long for Windows
  File "...\gradio\utils.py", line 1290, in is_in_or_equal
    path_1, path_2 = abspath(path_1).resolve(), abspath(path_2).resolve()
```

**根因链路：**
```
gr.update(value="data:image/png;base64,<巨长字符串>", visible=True)
  → Image.postprocess() → save_image(str) → 原样返回该字符串
    → ImageData(path="data:image/png;base64,...")
      → async_move_files_to_cache()
        → is_in_or_equal()
          → abspath(超长字符串).resolve()
            → Windows 260 字符路径限制 → 崩溃
```

**修复方案：** `utils/radar.py` 改为将雷达图保存到临时 PNG 文件，返回文件路径传递给 `gr.Image`。Gradio 对真实文件路径有正常的缓存拷贝流程，不会触发路径解析异常。

---

## 二、亮/暗主题兼容

原 CSS 硬编码了深色背景色（`#0f172a`、`#1e293b`）和浅色文字（`#e2e8f0`），通过 `!important` 覆盖了包括 `gr.themes.Soft()` 在内的一切主题。亮色模式下文字不可见。

**修复：**
- `frontend/ui/style.py`：移除所有硬编码的前景色/背景色，改为半透明叠加（`rgba(128,128,128,0.06)`），在任何主题下均透明融合
- `utils/radar.py`：图表背景设为完全透明（`fig.patch.set_alpha(0)`），刻度文字改为中性灰色（`#333` / `#666`），在亮暗背景下均可读

---

## 三、中英双语（i18n）

### 3.1 新增文件：`frontend/ui/i18n.py`

包含：
- 60+ 条 UI 文本的中英对照（`TEXTS` 字典）
- 8 个维度标签 + 左/右端点描述的中英对照（`DIMENSION_TEXTS`）
- 工具函数：`t()`、`dim_label()`、`phase_name()`

### 3.2 界面改动：`app.py`

- 新增 `lang_state = gr.State("zh")` 跟踪当前语言
- 新增语言切换 `gr.Radio`（中文 / English）
- 切换语言时动态更新：输入框 placeholder、按钮文字、命令提示、雷达图标签、调参面板标题、8 个滑块标签
- 聊天记录 **不被清空**（语言切换只改 UI 文本）

### 3.3 Prompt 双语化：`backend/agent/prompts.py`

- `SYSTEM_PROMPT_ZH` / `SYSTEM_PROMPT_EN` — 系统 Prompt 中英版本
- `EXTRACT_PROMPT_ZH` / `EXTRACT_PROMPT_EN` — 评估提取 Prompt 中英版本
- `build_system_prompt()` 和 `build_extract_prompt()` 接受 `lang` 参数

### 3.4 命令回复双语化

`/status`、`/report`、`/reset` 的回复内容根据当前语言切换。例如：
- 中文：`📊 **评估进度**\n- 阶段: 闲聊\n...`
- 英文：`📊 **Assessment Progress**\n- Phase: Chatting\n...`

---

## 四、AI 名称更改

| 原名称 | 新名称 |
|---|---|
| 棱镜 (Prism) | 星溯 (Starseer) |

同步更新位置：`i18n.py`、`prompts.py`、`app.py` 中的问候语、对话标签。

---

## 五、调试日志系统

### 5.1 新增模块：`backend/api/deepseek.py`

在每次 DeepSeek API 调用时，输出彩色日志到 **stderr**（不影响 Gradio 的 HTTP 流）：

| 标签 | 颜色 | 内容 |
|---|---|---|
| `[API]` | 灰 | API 端点初始化 |
| `[MODEL]` | 灰 | 使用的模型名 |
| `[STREAM]` | 黄 | 流式调用参数摘要 |
| `[COMPLETE]` | 黄 | 非流式调用参数摘要 |
| `[USER]` | 白粗 | 用户消息前 200 字符 |
| `[THINK]` | 紫 | DeepSeek thinking/reasoning tokens |
| `[DONE]` | 绿 | AI 回复前 300 字符 |
| `[RESULT]` | 绿 | 非流式结果前 400 字符 |

**环境变量控制：**
```powershell
$env:MBTI_DEBUG="1"   # 开启（默认）
$env:MBTI_DEBUG="0"   # 关闭
```

### 5.2 异常安全性

`generate_radar_chart()` 和 `generate_comparison_chart()` 的调用点包裹了 `try/except`，失败时打印完整 traceback 并返回空值，不会导致应用崩溃。

---

## 六、Enter 键行为修复

**问题：** 原配置 `lines=2` 使输入框变为 textarea，Enter = 换行，需要点击按钮才能发送。但 placeholder 写着 "Enter 发送"。

**修复：**
- `lines=1, max_lines=5` → 单行输入模式，Enter 直接发送，输入框随内容自动扩展到最多 5 行
- `Shift+Enter` → 手动换行
- placeholder 和命令提示同步更新为准确描述

---

## 七、修改文件清单

以下是本次会话**创建或修改**的所有文件。可由其他 AI / 审查者逐文件检查。

### 新建文件

| 文件 | 说明 |
|---|---|
| `frontend/ui/i18n.py` | 中英双语文本字典 + 工具函数（~210 行） |

### 修改文件

| 文件 | 修改量 | 改动要点 |
|---|---|---|
| `app.py` | 重度重写 | 6.0 兼容、i18n 集成、lang_state、语言切换、Enter 修复、雷达异常保护、AI 改名 |
| `backend/api/deepseek.py` | 中度重写 | 新增 `_log()` 调试系统、thinking token 捕获、彩色 stderr 输出 |
| `backend/agent/prompts.py` | 中度重写 | SYSTEM_PROMPT / EXTRACT_PROMPT 中英双版本，`lang` 参数 |
| `frontend/ui/style.py` | 中度重写 | 移除硬编码暗色主题，改为透明中性叠加 |
| `utils/radar.py` | 中度重写 | base64 输出 → 临时 PNG 文件，透明背景，临时文件自动清理，移除未使用的 import |

### 未修改文件（无需审查）

| 文件 | 说明 |
|---|---|
| `backend/models/state.py` | 评估状态数据模型（无改动） |
| `.env` / `.env.example` | 环境变量（无改动） |
| `requirements.txt` | 依赖（无改动） |

---

## 八、已知限制与待改进

1. **临时文件泄漏**：`generate_radar_chart` 使用 `delete=False`，仅清理上一个文件。Gradio 会将文件拷贝到自身缓存后，原临时文件残留。长期运行后 `%TEMP%` 目录会积累 PNG 文件。可通过 `atexit` 注册清理或使用 Gradio 缓存目录改进。

2. **标题未双语化**：顶部的 HTML 标题（`<h1>`）是静态中文，未随语言切换更新。因为使用 `gr.HTML` 实现渐变文字效果，动态更新较复杂。

3. **`gr.update()` 兼容性**：代码中使用了 `gr.update()` 老式 API，Gradio 6.0 仍支持但未来可能移除。迁移到新式组件更新方式（直接返回组件或字典）可提高未来兼容性。

4. **滑块标签不支持动态维度**：`sync_sliders()` 只同步 8 个基础维度的值，AI 生成的 `new_dynamic_dimensions` 不会出现在滑块面板中。

5. **聊天记录上下文限制**：对话历史仅取最近 20 条发送给 API（`history[-20:]`），超过 20 轮的对话可能丢失上下文。
