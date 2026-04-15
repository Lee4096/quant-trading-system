# tools/report_parser.py
import re
from typing import List, Dict, Any, Optional


class StockReportParser:
    """从 Agent 输出的 Markdown 文本中解析个股结构化数据"""

    # 匹配每只股票报告的分隔符（可匹配 "## 000001" 或 "【股票代码】: 000001" 等形式）
    STOCK_HEADER_PATTERNS = [
        r"(?:^|\n)#{1,3}\s*(\d{6})",  # ## 000001
        r"【股票代码】\s*[:：]\s*(\d{6})",  # 【股票代码】: 000001
        r"股票代码\s*[:：]\s*(\d{6})",  # 股票代码: 000001
    ]

    # 各章节的正则模式（匹配标题后的内容，直到下一个同级或更高级标题）
    SECTION_PATTERNS = {
        "core_conclusion": r"#{1,3}\s*📌\s*一句话核心结论\s*\n+(.*?)(?=\n#{1,3}\s|\Z)",
        "support": r"关键支撑位\s*[:：]\s*([\d.]+)",
        "resistance": r"关键压力位\s*[:：]\s*([\d.]+)",
        "buy_zone": r"建议买入区间\s*[:：]\s*([\d.\-\s]+)",
        "stop_loss": r"止损位\s*[:：]\s*([\d.]+)",
        "price": r"最新价格\s*[:：]\s*([\d.]+)",
        "trend": r"趋势判断\s*[:：]\s*(.+?)(?:\n|$)",
        "rsi_status": r"RSI状态\s*[:：]\s*(.+?)(?:\n|$)",
        "main_net_inflow": r"近\d+日主力净流入\s*[:：]\s*(.+?)(?:\n|$)",
        "flow_comment": r"资金流向评价\s*[:：]\s*(.+?)(?:\n|$)",
        "confidence_score": r"信心评分\s*[:：]\s*(\d+(?:\.\d+)?)",
    }

    def parse_full_output(self, text: str) -> List[Dict[str, Any]]:
        """
        从完整的工作流输出中解析所有个股报告
        返回结构化数据列表
        """
        stocks = []
        stock_blocks = self._split_by_stock(text)

        for block in stock_blocks:
            stock_data = self._parse_single_stock_block(block)
            if stock_data and stock_data.get("symbol"):
                stocks.append(stock_data)

        return stocks

    def _split_by_stock(self, text: str) -> List[str]:
        """将文本按股票分割成多个块"""
        # 尝试多种分隔模式
        for pattern in self.STOCK_HEADER_PATTERNS:
            matches = list(re.finditer(pattern, text))
            if len(matches) >= 1:
                blocks = []
                for i, match in enumerate(matches):
                    start = match.start()
                    end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
                    blocks.append(text[start:end])
                return blocks

        # 如果没找到明显的股票标题，将整个文本视为一只股票的报告（尝试提取代码）
        return [text]

    def _parse_single_stock_block(self, block: str) -> Dict[str, Any]:
        """解析单只股票的报告块"""
        data = {}

        # 1. 提取股票代码和名称
        symbol_match = re.search(r"(\d{6})", block)
        if symbol_match:
            data["symbol"] = symbol_match.group(1)
        else:
            data["symbol"] = "unknown"

        # 尝试提取名称
        name_match = re.search(r"(?:股票名称|名称)\s*[:：]\s*(.+?)(?:\n|$)", block)
        if name_match:
            data["name"] = name_match.group(1).strip()
        else:
            # 从常见格式如 "000001 平安银行" 中提取
            name_match2 = re.search(rf"{data['symbol']}\s+([^\n]+)", block)
            if name_match2:
                data["name"] = name_match2.group(1).strip()
            else:
                data["name"] = ""

        # 2. 提取核心结论
        core_match = re.search(
            self.SECTION_PATTERNS["core_conclusion"], block, re.DOTALL
        )
        data["core_conclusion"] = (
            core_match.group(1).strip() if core_match else "暂无结论"
        )

        # 3. 提取精确点位
        data["support"] = self._extract_field(block, "support", "—")
        data["resistance"] = self._extract_field(block, "resistance", "—")
        data["buy_zone"] = self._extract_field(block, "buy_zone", "—")
        data["stop_loss"] = self._extract_field(block, "stop_loss", "—")

        # 4. 技术面
        data["price"] = self._extract_field(block, "price", "—")
        data["trend"] = self._extract_field(block, "trend", "—")
        data["rsi_status"] = self._extract_field(block, "rsi_status", "—")

        # 5. 资金面
        data["main_net_inflow"] = self._extract_field(block, "main_net_inflow", "—")
        data["flow_comment"] = self._extract_field(block, "flow_comment", "—")

        # 6. 舆情摘要（匹配列表或多行文本）
        news_section = re.search(
            r"#{1,3}\s*📰\s*舆情摘要\s*\n+(.*?)(?=\n#{1,3}\s|\Z)", block, re.DOTALL
        )
        if news_section:
            news_text = news_section.group(1).strip()
            # 提取新闻标题列表
            news_items = re.findall(r"[-*]\s*(.+?)(?:\n|$)", news_text)
            if news_items:
                data["news_summary"] = "\n".join(f"- {item}" for item in news_items[:5])
            else:
                data["news_summary"] = news_text[:200]
        else:
            data["news_summary"] = "暂无舆情信息"

        # 7. 基本面简评
        fundamental_section = re.search(
            r"#{1,3}\s*🏢\s*基本面简评\s*\n+(.*?)(?=\n#{1,3}\s|\Z)", block, re.DOTALL
        )
        data["fundamental_comment"] = (
            fundamental_section.group(1).strip() if fundamental_section else "暂无"
        )

        # 8. 操作检查清单（提取列表项）
        checklist_section = re.search(
            r"#{1,3}\s*✅\s*操作检查清单\s*\n+(.*?)(?=\n#{1,3}\s|\Z)", block, re.DOTALL
        )
        if checklist_section:
            checklist_text = checklist_section.group(1)
            items = re.findall(r"[-*]\s*\[([ x])\]\s*(.+?)(?:\n|$)", checklist_text)
            data["checklist"] = [
                f"{'✅' if status.strip() in ('x', 'X') else '⬜'} {desc.strip()}"
                for status, desc in items
            ]
        else:
            data["checklist"] = []

        # 9. 综合评分
        score_match = re.search(self.SECTION_PATTERNS["confidence_score"], block)
        if score_match:
            try:
                data["confidence_score"] = int(float(score_match.group(1)))
            except ValueError:
                data["confidence_score"] = 5
        else:
            data["confidence_score"] = 5

        return data

    def _extract_field(self, text: str, field: str, default: str = "") -> str:
        """提取单个字段"""
        pattern = self.SECTION_PATTERNS.get(field)
        if not pattern:
            return default
        match = re.search(pattern, text)
        return match.group(1).strip() if match else default
