"""
评估状态模型 — 跟踪对话进展和人格维度估值
"""
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class DimensionState:
    """单维度状态"""
    key: str           # 如 "energy_source"
    label: str         # 中文名，如 "能量来源"
    value: int         # 0-100 估值
    confidence: float  # 0.0-1.0 置信度
    left_label: str    # 左端描述，如 "内向"
    right_label: str   # 右端描述，如 "外向"


@dataclass
class AssessmentState:
    """整体评估状态"""
    dimensions: dict[str, DimensionState] = field(default_factory=dict)
    dynamic_dimensions: dict[str, DimensionState] = field(default_factory=dict)
    phase: str = "greeting"  # greeting | chatting | assessing | complete
    round_count: int = 0
    persona_name: Optional[str] = None  # AI 生成的人格昵称
    summary: Optional[str] = None       # AI 全息评语


def create_initial_state() -> AssessmentState:
    """从维度配置创建初始评估状态（置信度 0，估值 50 中性）"""
    state = AssessmentState()
    # 基础 8 维度
    base_dims = [
        ("energy_source",   "能量来源", "独处充电", "社交充电"),
        ("decision_mode",   "决策模式", "逻辑分析", "情感考量"),
        ("social_resilience","社交弹性", "慢热谨慎", "自来熟络"),
        ("info_processing", "信息加工", "直觉整体", "细节导向"),
        ("stress_response", "压力反应", "内化消化", "外化释放"),
        ("change_attitude", "变化态度", "稳定可靠", "拥抱变化"),
        ("conflict_style",  "冲突风格", "回避妥协", "直面冲突"),
        ("self_disclosure", "自我披露", "保留边界", "坦诚开放"),
    ]
    for key, label, left, right in base_dims:
        state.dimensions[key] = DimensionState(
            key=key, label=label, value=50,
            confidence=0.0, left_label=left, right_label=right,
        )
    return state


def get_assessment_payload(state: AssessmentState) -> dict:
    """将当前状态序列化为 Agent 可读的 JSON"""
    return {
        "phase": state.phase,
        "round_count": state.round_count,
        "persona_name": state.persona_name,
        "dimensions": [
            {
                "key": d.key,
                "label": d.label,
                "value": d.value,
                "confidence": round(d.confidence, 2),
                "left": d.left_label,
                "right": d.right_label,
            }
            for d in state.dimensions.values()
        ],
        "dynamic_dimensions": [
            {
                "key": d.key,
                "label": d.label,
                "value": d.value,
                "confidence": round(d.confidence, 2),
            }
            for d in state.dynamic_dimensions.values()
        ],
    }
