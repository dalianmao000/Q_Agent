# Semiconductor Quality SPC Skill

## Overview
SPC (Statistical Process Control) 异常检测领域技能，用于半导体制造质量分析。

## Capabilities

### 1. 单变量异常检测
- 方法: 孤立森林 (Isolation Forest), LOF, SPC 控制图
- 输入: 单一工艺参数时间序列
- 输出: 异常点列表 + 置信度

### 2. 组合异常检测
- 方法: PCA + 马氏距离, 多变量控制图
- 输入: 多工艺参数向量
- 输出: 异常组合列表 + 贡献特征

### 3. 趋势异常检测
- 方法: ADWIN, Page-Hinkley, LSTM-AE
- 输入: 时序数据流
- 输出: 漂移开始点 + 趋势方向

### 4. 风险评分计算
- 方法: TOPSIS 多准则决策
- 输入: 异常列表 + 历史基线
- 输出: 风险分数 (0-100) + 优先级

### 5. 结果解释生成
- 方法: SHAP + LLM 合成
- 输入: 检测结果 + 特征贡献
- 输出: 工程语言报告 + 建议动作

## Configuration
- `anomaly_detection_threshold`: 0.5 (default)
- `contamination`: 0.1 (expected anomaly ratio)
- `trend_window_size`: 100 (data points)

## Usage
```python
from skills.semiconductor_quality_spc import SPCSkill

skill = SPCSkill()
anomalies = skill.detect_univariate(data, method="isolation_forest")
```

## Files
- `SPEC.md` - 本文件
- `prompts/anomaly_detection.md` - 异常检测 prompt
- `prompts/risk_ranking.md` - 风险排序 prompt
- `prompts/explanation.md` - 结果解释 prompt
- `knowledge/failure_modes.json` - 失效模式库