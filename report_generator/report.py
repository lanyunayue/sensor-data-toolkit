"""
测试报告生成器
支持生成 Excel 格式测试报告（含数据统计和图表）
作者：巫伟鑫
"""

import os
from typing import Dict, List, Tuple, Optional
from datetime import datetime

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.chart import LineChart, Reference
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

import numpy as np


class ReportGenerator:
    """测试报告生成器"""

    def __init__(self):
        if not HAS_OPENPYXL:
            raise ImportError("需要安装 openpyxl: pip install openpyxl")

        self.wb = openpyxl.Workbook()
        # 样式定义
        self.title_font = Font(name='微软雅黑', size=14, bold=True, color='FFFFFF')
        self.header_font = Font(name='微软雅黑', size=11, bold=True, color='FFFFFF')
        self.normal_font = Font(name='微软雅黑', size=10)
        self.title_fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
        self.header_fill = PatternFill(start_color='2E75B6', end_color='2E75B6', fill_type='solid')
        self.alt_fill = PatternFill(start_color='DEEBF7', end_color='DEEBF7', fill_type='solid')
        self.center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
        self.left_align = Alignment(horizontal='left', vertical='center', wrap_text=True)
        self.thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

    def generate_summary_sheet(self, test_info: Dict[str, str],
                               signals_stats: Dict[str, Dict[str, float]]):
        """生成汇总页

        Args:
            test_info: 测试信息字典（测试名称、时间、人员、设备等）
            signals_stats: 信号统计 {信号名: {min, max, mean, std, ...}}
        """
        ws = self.wb.active
        ws.title = "测试汇总"

        # 标题
        ws.merge_cells('A1:D1')
        cell = ws['A1']
        cell.value = "车载传感器测试报告"
        cell.font = self.title_font
        cell.fill = self.title_fill
        cell.alignment = self.center_align
        ws.row_dimensions[1].height = 35

        # 测试基本信息
        row = 3
        ws.cell(row=row, column=1, value="测试基本信息").font = self.header_font
        ws.cell(row=row, column=1).fill = self.header_fill
        ws.merge_cells(f'A{row}:D{row}')
        ws.cell(row=row, column=1).alignment = self.center_align
        row += 1

        info_items = [
            ("测试名称", test_info.get("test_name", "")),
            ("测试时间", test_info.get("test_time", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))),
            ("测试人员", test_info.get("tester", "")),
            ("测试设备", test_info.get("device", "")),
            ("数据文件", test_info.get("data_file", "")),
            ("备注", test_info.get("remark", "")),
        ]

        for key, value in info_items:
            ws.cell(row=row, column=1, value=key).font = self.normal_font
            ws.cell(row=row, column=1).alignment = self.center_align
            ws.cell(row=row, column=1).fill = self.alt_fill
            ws.merge_cells(f'B{row}:D{row}')
            ws.cell(row=row, column=2, value=value).font = self.normal_font
            ws.cell(row=row, column=2).alignment = self.left_align
            row += 1

        row += 1

        # 信号统计
        ws.cell(row=row, column=1, value="信号统计").font = self.header_font
        ws.cell(row=row, column=1).fill = self.header_fill
        ws.merge_cells(f'A{row}:G{row}')
        ws.cell(row=row, column=1).alignment = self.center_align
        row += 1

        # 表头
        headers = ["信号名称", "最小值", "最大值", "平均值", "标准差", "样本数", "单位"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col, value=header)
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.alignment = self.center_align
            cell.border = self.thin_border
        row += 1

        # 数据行
        for idx, (sig_name, stats) in enumerate(signals_stats.items()):
            ws.cell(row=row, column=1, value=sig_name).font = self.normal_font
            ws.cell(row=row, column=2, value=round(stats.get("min", 0), 4)).font = self.normal_font
            ws.cell(row=row, column=3, value=round(stats.get("max", 0), 4)).font = self.normal_font
            ws.cell(row=row, column=4, value=round(stats.get("mean", 0), 4)).font = self.normal_font
            ws.cell(row=row, column=5, value=round(stats.get("std", 0), 4)).font = self.normal_font
            ws.cell(row=row, column=6, value=stats.get("count", 0)).font = self.normal_font
            ws.cell(row=row, column=7, value=stats.get("unit", "")).font = self.normal_font

            for col in range(1, 8):
                ws.cell(row=row, column=col).alignment = self.center_align
                ws.cell(row=row, column=col).border = self.thin_border
                if idx % 2 == 1:
                    ws.cell(row=row, column=col).fill = self.alt_fill

            row += 1

        # 调整列宽
        col_widths = [20, 12, 12, 12, 12, 10, 10]
        for i, width in enumerate(col_widths, 1):
            ws.column_dimensions[chr(64 + i)].width = width

    def generate_signal_sheet(self, sheet_name: str,
                              timestamps: List[float],
                              values: List[float],
                              signal_name: str = "",
                              unit: str = ""):
        """生成单个信号的详情页（含数据和图表）

        Args:
            sheet_name: 工作表名称
            timestamps: 时间戳列表
            values: 信号值列表
            signal_name: 信号名称
            unit: 单位
        """
        ws = self.wb.create_sheet(title=sheet_name[:31])  # Excel 表名最多31字符

        # 标题
        ws.merge_cells('A1:B1')
        cell = ws['A1']
        cell.value = f"{signal_name} 详细数据"
        cell.font = self.title_font
        cell.fill = self.title_fill
        cell.alignment = self.center_align
        ws.row_dimensions[1].height = 30

        # 表头
        ws.cell(row=3, column=1, value="时间 (s)").font = self.header_font
        ws.cell(row=3, column=1).fill = self.header_fill
        ws.cell(row=3, column=1).alignment = self.center_align
        ws.cell(row=3, column=1).border = self.thin_border

        val_header = signal_name
        if unit:
            val_header += f" ({unit})"
        ws.cell(row=3, column=2, value=val_header).font = self.header_font
        ws.cell(row=3, column=2).fill = self.header_fill
        ws.cell(row=3, column=2).alignment = self.center_align
        ws.cell(row=3, column=2).border = self.thin_border

        # 数据（最多写入 10000 行，避免 Excel 太大）
        max_rows = min(len(timestamps), 10000)
        step = max(1, len(timestamps) // 10000)

        row = 4
        for i in range(0, len(timestamps), step):
            if row > 10003:
                break

            ws.cell(row=row, column=1, value=round(timestamps[i], 6)).font = self.normal_font
            ws.cell(row=row, column=2, value=round(values[i], 6)).font = self.normal_font

            for col in [1, 2]:
                ws.cell(row=row, column=col).alignment = self.center_align
                ws.cell(row=row, column=col).border = self.thin_border
                if (row - 4) % 2 == 1:
                    ws.cell(row=row, column=col).fill = self.alt_fill

            row += 1

        # 添加折线图
        chart = LineChart()
        chart.title = f"{signal_name} 趋势图"
        chart.style = 10
        chart.y_axis.title = signal_name + (f" ({unit})" if unit else "")
        chart.x_axis.title = "时间 (s)"
        chart.width = 15
        chart.height = 8

        data = Reference(ws, min_col=2, min_row=3, max_row=row - 1)
        cats = Reference(ws, min_col=1, min_row=4, max_row=row - 1)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)

        ws.add_chart(chart, "D2")

        # 调整列宽
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 18

    def save(self, filepath: str):
        """保存报告文件"""
        self.wb.save(filepath)
        return filepath

    def compute_statistics(self, values: List[float]) -> Dict[str, float]:
        """计算信号统计量"""
        arr = np.array(values)
        return {
            "min": float(np.min(arr)),
            "max": float(np.max(arr)),
            "mean": float(np.mean(arr)),
            "std": float(np.std(arr)),
            "median": float(np.median(arr)),
            "count": len(values),
        }
