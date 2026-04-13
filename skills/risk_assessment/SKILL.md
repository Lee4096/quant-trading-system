# 风险评估技能 (Risk Assessment)

## 目标

对优化后的投资组合进行量化风险评估，计算 VaR、最大回撤、夏普比率等指标，判断是否满足风控要求。

## 适用场景

- 获得最终投资组合权重后
- 需在生成订单前确认风险可控

## 依赖工具

- `calculate_var`: 计算在险价值 (VaR)
- `calculate_max_drawdown`: 计算最大回撤
- `calculate_sharpe`: 计算夏普比率

## 执行流程

1. **计算组合历史收益**：
    - 基于各股票的历史日收益率和优化权重，计算组合的每日收益率序列。
    - 公式：`portfolio_returns = sum(weight_i * return_i)`

2. **调用风险指标工具**：
    - 调用 `calculate_var(portfolio_returns, confidence=0.95)` 获取 95% VaR。
    - 调用 `calculate_max_drawdown(portfolio_values)` 获取最大回撤百分比。
    - 调用 `calculate_sharpe(portfolio_returns)` 获取年化夏普比率。

3. **合规检查**：
    - 检查最大回撤是否 < 20%（可配置）
    - 检查 VaR 是否 < 组合价值的 5%（可配置）
    - 如超标，输出警告并提出降低风险建议（如降低高风险股票权重）。

4. **输出格式**：
   ```
   【风险评估报告】
   - 组合日 VaR (95%): 2.3% (即 2,300 元/10万元)
   - 最大回撤: 15.8%
   - 年化夏普比率: 0.72
   - 风险等级: 中等
   - 合规结论: 通过
   ```

## 注意事项

- 若数据不足无法计算，应明确说明并建议谨慎操作。