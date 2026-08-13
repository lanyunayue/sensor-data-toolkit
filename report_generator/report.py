"""
测试报告生成器
==============

本模块负责自动生成 Excel 格式的车载传感器测试报告，包含数据统计和图表。
使用 openpyxl 库操作 Excel，支持多 Sheet 报告、样式美化、自动插入图表等功能。

主要功能：
    - 自动生成测试汇总页（基本信息 + 信号统计表）
    - 自动生成各信号详情页（数据列表 + 折线图）
    - 统一样式规范（字体、颜色、边框、对齐）
    - 支持自定义测试信息（测试名称、人员、设备等）
    - 信号统计指标计算（均值、标准差、极值等）

设计说明：
    ReportGenerator 类封装了所有报告生成逻辑，
    调用方只需提供数据，无需关心 Excel 操作细节。

作者：巫伟鑫
日期：2025-07-15
"""

import os
from typing import Dict, List, Tuple, Optional
from datetime import datetime

# openpyxl 是可选依赖，导入失败时给出提示
try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.chart import LineChart, Reference
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

import numpy as np


class ReportGenerator:
    """测试报告生成器类

    用于生成标准化的 Excel 格式测试报告，包含汇总页和信号详情页。

    报告结构：
        1. 测试汇总页（Sheet: "测试汇总"）
           - 测试基本信息表
           - 信号统计汇总表
        2. 信号详情页（每个信号一个 Sheet）
           - 信号详细数据表
           - 信号趋势折线图

    样式规范：
        - 标题：深蓝色背景 + 白色加粗字体（14pt）
        - 表头：蓝色背景 + 白色加粗字体（11pt）
        - 数据行：交替行背景色（斑马纹）
        - 字体：微软雅黑
        - 边框：细实线

    使用示例：
        >>> generator = ReportGenerator()
        >>> generator.generate_summary_sheet(test_info, signals_stats)
        >>> generator.generate_signal_sheet(...)
        >>> generator.save("test_report.xlsx")
    """

    def __init__(self):
        """初始化报告生成器

        创建一个新的 Excel 工作簿，并预定义各种样式。

        Raises:
            ImportError: 未安装 openpyxl 时抛出
        """
        if not HAS_OPENPYXL:
            raise ImportError("需要安装 openpyxl: pip install openpyxl")

        # 创建工作簿
        self.wb = openpyxl.Workbook()

        # ============================================================
        # 样式定义（集中管理，方便统一修改）
        # ============================================================
        # 标题字体（大标题，如报告名称）
        self.title_font = Font(name='微软雅黑', size=14, bold=True, color='FFFFFF')
        # 表头字体（列标题）
        self.header_font = Font(name='微软雅黑', size=11, bold=True, color='FFFFFF')
        # 正文字体（数据行）
        self.normal_font = Font(name='微软雅黑', size=10)

        # 标题背景色（深蓝色）
        self.title_fill = PatternFill(start_color='1F4E78', end_color='1F4E78', fill_type='solid')
        # 表头背景色（中蓝色）
        self.header_fill = PatternFill(start_color='2E75B6', end_color='2E75B6', fill_type='solid')
        # 交替行背景色（浅蓝色，斑马纹效果）
        self.alt_fill = PatternFill(start_color='DEEBF7', end_color='DEEBF7', fill_type='solid')

        # 居中对齐
        self.center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
        # 左对齐
        self.left_align = Alignment(horizontal='left', vertical='center', wrap_text=True)

        # 细实线边框
        self.thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

    def generate_summary_sheet(self, test_info: Dict[str, str],
                               signals_stats: Dict[str, Dict[str, float]]):
        """生成测试汇总页

        汇总页包含两部分：
            1. 测试基本信息（测试名称、时间、人员、设备、数据文件等）
            2. 信号统计汇总表（所有信号的统计指标一览）

        Args:
            test_info: 测试信息字典，支持的键：
                - test_name: 测试名称
                - test_time: 测试时间（不填则使用当前时间）
                - tester: 测试人员
                - device: 测试设备
                - data_file: 数据文件名
                - remark: 备注
            signals_stats: 信号统计字典，格式：
                {信号名: {min, max, mean, std, count, unit}}
        """
        # 获取活动工作表（第一个 Sheet）
        ws = self.wb.active
        ws.title = "测试汇总"

        # ---- 报告大标题 ----
        ws.merge_cells('A1:D1')
        cell = ws['A1']
        cell.value = "车载传感器测试报告"
        cell.font = self.title_font
        cell.fill = self.title_fill
        cell.alignment = self.center_align
        ws.row_dimensions[1].height = 35  # 标题行高

        # ---- 测试基本信息区块 ----
        row = 3  # 从第 3 行开始
        # 区块标题
        ws.cell(row=row, column=1, value="测试基本信息").font = self.header_font
        ws.cell(row=row, column=1).fill = self.header_fill
        ws.merge_cells(f'A{row}:D{row}')
        ws.cell(row=row, column=1).alignment = self.center_align
        row += 1

        # 信息项列表（键名 + 对应的值）
        info_items = [
            ("测试名称", test_info.get("test_name", "")),
            ("测试时间", test_info.get("test_time", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))),
            ("测试人员", test_info.get("tester", "")),
            ("测试设备", test_info.get("device", "")),
            ("数据文件", test_info.get("data_file", "")),
            ("备注", test_info.get("remark", "")),
        ]

        # 逐行写入信息
        for key, value in info_items:
            # 左侧：键名（标签列）
            ws.cell(row=row, column=1, value=key).font = self.normal_font
            ws.cell(row=row, column=1).alignment = self.center_align
            ws.cell(row=row, column=1).fill = self.alt_fill
            # 右侧：值（内容列，合并 B-D 列）
            ws.merge_cells(f'B{row}:D{row}')
            ws.cell(row=row, column=2, value=value).font = self.normal_font
            ws.cell(row=row, column=2).alignment = self.left_align
            row += 1

        row += 1  # 空一行

        # ---- 信号统计汇总表 ----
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

            # 统一设置对齐、边框和交替行背景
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
        """生成单个信号的详情页

        每个信号一个 Sheet，包含：
            - 信号数据表（时间戳 + 信号值）
            - 信号趋势折线图

        为了避免 Excel 文件过大，最多写入 10000 行数据，
        数据量超过时会自动降采样。

        Args:
            sheet_name: 工作表名称（Excel 限制最多 31 字符，会自动截断）
            timestamps: 时间戳列表（秒）
            values: 信号值列表
            signal_name: 信号名称，用于标题和图表
            unit: 信号单位

        注意：
            Excel 工作表名称不能超过 31 个字符，且不能包含特殊字符
            （\ / ? * [ ]），本方法会自动截断但不会过滤特殊字符
        """
        # 创建新工作表，表名截断到 31 字符（Excel 限制）
        ws = self.wb.create_sheet(title=sheet_name[:31])

        # ---- 标题 ----
        ws.merge_cells('A1:B1')
        cell = ws['A1']
        cell.value = f"{signal_name} 详细数据"
        cell.font = self.title_font
        cell.fill = self.title_fill
        cell.alignment = self.center_align
        ws.row_dimensions[1].height = 30

        # ---- 表头 ----
        ws.cell(row=3, column=1, value="时间 (s)").font = self.header_font
        ws.cell(row=3, column=1).fill = self.header_fill
        ws.cell(row=3, column=1).alignment = self.center_align
        ws.cell(row=3, column=1).border = self.thin_border

        # 第二列表头（信号名 + 单位）
        val_header = signal_name
        if unit:
            val_header += f" ({unit})"
        ws.cell(row=3, column=2, value=val_header).font = self.header_font
        ws.cell(row=3, column=2).fill = self.header_fill
        ws.cell(row=3, column=2).alignment = self.center_align
        ws.cell(row=3, column=2).border = self.thin_border

        # ---- 数据写入 ----
        # 为避免 Excel 文件过大，限制最多 10000 行
        # 数据多时采用等间隔抽样
        max_rows = min(len(timestamps), 10000)
        step = max(1, len(timestamps) // 10000)  # 抽样步长

        row = 4  # 数据从第 4 行开始
        for i in range(0, len(timestamps), step):
            if row > 10003:
                break  # 安全限制，最多 10000 行数据

            # 写入时间戳和信号值（保留 6 位小数）
            ws.cell(row=row, column=1, value=round(timestamps[i], 6)).font = self.normal_font
            ws.cell(row=row, column=2, value=round(values[i], 6)).font = self.normal_font

            # 设置样式
            for col in [1, 2]:
                ws.cell(row=row, column=col).alignment = self.center_align
                ws.cell(row=row, column=col).border = self.thin_border
                # 交替行背景色（斑马纹）
                if (row - 4) % 2 == 1:
                    ws.cell(row=row, column=col).fill = self.alt_fill

            row += 1

        # ---- 添加折线图 ----
        chart = LineChart()
        chart.title = f"{signal_name} 趋势图"
        chart.style = 10  # 图表样式（1-48，选一个比较好看的）
        chart.y_axis.title = signal_name + (f" ({unit})" if unit else "")
        chart.x_axis.title = "时间 (s)"
        chart.width = 15    # 图表宽度（单位：厘米）
        chart.height = 8    # 图表高度

        # 设置数据范围（第二列，包含表头）
        data = Reference(ws, min_col=2, min_row=3, max_row=row - 1)
        # 设置分类（X 轴）范围（第一列，不包含表头）
        cats = Reference(ws, min_col=1, min_row=4, max_row=row - 1)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)

        # 将图表添加到工作表的 D2 位置
        ws.add_chart(chart, "D2")

        # 调整列宽
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 18

    def save(self, filepath: str) -> str:
        """保存报告文件

        Args:
            filepath: 保存的文件路径（.xlsx）

        Returns:
            保存的文件路径

        示例：
            >>> generator.save("test_report.xlsx")
        """
        self.wb.save(filepath)
        return filepath

    def compute_statistics(self, values: List[float]) -> Dict[str, float]:
        """计算信号的统计指标

        这是一个工具方法，计算常用的统计量，
        生成汇总页时可以直接使用。

        Args:
            values: 信号值列表

        Returns:
            统计指标字典，包含：
                - min: 最小值
                - max: 最大值
                - mean: 平均值
                - std: 标准差
                - median: 中位数
                - count: 样本数
        """
        arr = np.array(values)
        return {
            "min": float(np.min(arr)),
            "max": float(np.max(arr)),
            "mean": float(np.mean(arr)),
            "std": float(np.std(arr)),
            "median": float(np.median(arr)),
            "count": len(values),
        }
