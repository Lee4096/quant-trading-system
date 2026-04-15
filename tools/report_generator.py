# tools/report_generator.py
import os
from datetime import datetime
from typing import List, Dict, Any
from jinja2 import Environment, FileSystemLoader


class ReportGenerator:
    """使用 Jinja2 模板生成报告"""

    def __init__(self, template_dir: str = "templates"):
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def generate_markdown_report(
            self, stocks_data: List[Dict[str, Any]], market_summary: str = ""
    ) -> str:
        """生成 Markdown 格式报告"""
        template = self.env.get_template("report_template.md")
        return template.render(
            generation_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            market_summary=market_summary,
            stocks=stocks_data,
            portfolio_advice="待生成",  # 后续可从 portfolio_agent 获取
        )

    def save_report(self, content: str, filename: str = None) -> str:
        """保存报告到文件"""
        if filename is None:
            filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        path = f"reports/{filename}"
        os.makedirs("reports", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path
