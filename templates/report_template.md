# 📈 每日股票分析报告

**生成时间**: {{ generation_time }}

---

## 📊 市场概览

{{ market_summary }}

---

## 🔍 个股分析详情

{% for stock in stocks %}

### {{ stock.symbol }} - {{ stock.name }}

#### 📌 一句话核心结论

{{ stock.core_conclusion }}

#### 📊 精确点位参考

- **关键支撑位**: {{ stock.support }}
- **关键压力位**: {{ stock.resistance }}
- **建议买入区间**: {{ stock.buy_zone }}
- **止损位**: {{ stock.stop_loss }}

#### 📈 技术面分析

- **最新价格**: {{ stock.price }}
- **趋势判断**: {{ stock.trend }}
- **RSI状态**: {{ stock.rsi_status }}

#### 💰 资金面分析

- **近5日主力净流入**: {{ stock.main_net_inflow }}
- **资金流向评价**: {{ stock.flow_comment }}

#### 📰 舆情摘要

{{ stock.news_summary }}

#### 🏢 基本面简评

{{ stock.fundamental_comment }}

#### ✅ 操作检查清单

{% for item in stock.checklist %}

- [ ] {{ item }}
  {% endfor %}

#### 📊 综合评分

**信心评分**: {{ stock.confidence_score }}/10

---
{% endfor %}

## 💼 投资组合建议

{{ portfolio_advice }}

## ⚠️ 风险提示

本报告由 AI 自动生成，仅供参考，不构成投资建议。市场有风险，投资需谨慎。