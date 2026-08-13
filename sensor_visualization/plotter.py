"""
信号波形绘图工具
================

本模块提供基于 Matplotlib 的信号可视化功能，支持多种车载测试常用的图表类型。
包括时序图、多信号对比图、雷达目标极坐标图、统计分析图等。

主要功能：
    - 单信号时序图（plot_timeseries）
    - 多信号对比图（plot_multi_signals）
    - 雷达目标极坐标散点图（plot_radar_targets）
    - 信号统计分析图：直方图 + 箱线图（plot_statistics）
    - 自动配置中文字体，支持中文标签显示
    - 支持图片导出（PNG 等格式）

设计说明：
    封装为 SignalPlotter 类，方便复用和扩展。
    所有绘图方法都返回 matplotlib Figure 对象，便于进一步自定义。

作者：巫伟鑫
日期：2025-07-01
"""

import matplotlib.pyplot as plt
import matplotlib
from typing import List, Dict, Tuple, Optional
import numpy as np

# ============================================================
# 中文字体配置
# ============================================================
# Matplotlib 默认不支持中文显示，需要手动配置中文字体。
# 按优先级尝试不同的中文字体，找到第一个可用的。
# Windows: SimHei（黑体）、Microsoft YaHei（微软雅黑）
# macOS: Arial Unicode MS、PingFang SC
# Linux: WenQuanYi Micro Hei、Noto Sans CJK SC
# ============================================================
try:
    matplotlib.rcParams['font.sans-serif'] = [
        'SimHei',           # 黑体（Windows 常见）
        'Microsoft YaHei',  # 微软雅黑（Windows 常见）
        'Arial Unicode MS', # macOS
        'PingFang SC',      # 苹方（macOS）
        'WenQuanYi Micro Hei',  # 文泉驿微米黑（Linux）
        'Noto Sans CJK SC',     # Noto 字体（跨平台）
    ]
    # 解决负号显示为方块的问题
    matplotlib.rcParams['axes.unicode_minus'] = False
except:
    # 配置失败时静默跳过，不影响核心功能
    pass


class SignalPlotter:
    """信号绘图工具类

    封装了常用的信号可视化方法，支持多种图表类型。
    可以通过构造函数设置默认图片尺寸。

    属性：
        figsize: 默认图片尺寸（宽度, 高度），单位为英寸

    使用示例：
        >>> plotter = SignalPlotter(figsize=(12, 6))
        >>> plotter.plot_timeseries(timestamps, values,
        ...                         signal_name="车速", unit="km/h")
    """

    def __init__(self, figsize: Tuple[int, int] = (12, 6)):
        """初始化绘图工具

        Args:
            figsize: 默认图片尺寸 (宽度, 高度)，单位英寸，默认 (12, 6)
        """
        self.figsize = figsize  # 默认图片尺寸

    def plot_timeseries(self, timestamps: List[float], values: List[float],
                        signal_name: str = "Signal", unit: str = "",
                        title: str = "", save_path: str = None,
                        show: bool = True) -> plt.Figure:
        """绘制单信号时序图

        绘制信号随时间变化的曲线，是车载测试中最常用的图表类型。
        横轴为时间（秒），纵轴为信号值。

        Args:
            timestamps: 时间戳列表（秒）
            values: 信号值列表
            signal_name: 信号名称，用于图例和 Y 轴标签
            unit: 信号单位，为空则不显示
            title: 图表标题，为空则使用默认标题
            save_path: 图片保存路径（可选），为 None 则不保存
            show: 是否显示图表窗口，默认为 True

        Returns:
            matplotlib Figure 对象，可用于进一步定制

        示例：
            >>> timestamps = [0.0, 0.1, 0.2, 0.3]
            >>> values = [10.0, 12.5, 15.0, 13.2]
            >>> plotter.plot_timeseries(timestamps, values,
            ...                         signal_name="车速", unit="km/h",
            ...                         save_path="speed.png")
        """
        # 创建画布和坐标轴
        fig, ax = plt.subplots(figsize=self.figsize)

        # 绘制折线图，linewidth=1.0 适合高密度数据
        ax.plot(timestamps, values, linewidth=1.0, label=signal_name)

        # 设置 Y 轴标签（包含单位）
        ylabel = signal_name
        if unit:
            ylabel += f" ({unit})"
        ax.set_ylabel(ylabel)
        ax.set_xlabel("时间 (s)")

        # 设置标题
        if title:
            ax.set_title(title)
        else:
            ax.set_title(f"{signal_name} 时序图")

        # 添加网格线（透明度 0.3，不干扰数据）
        ax.grid(True, alpha=0.3)
        # 添加图例
        ax.legend()

        # 自动调整布局，防止标签被截断
        plt.tight_layout()

        # 保存图片
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')

        # 显示图表
        if show:
            plt.show()

        return fig

    def plot_multi_signals(self, signals_data: Dict[str, Tuple[List[float], List[float]]],
                           title: str = "多信号对比",
                           save_path: str = None,
                           show: bool = True) -> plt.Figure:
        """绘制多个信号的对比图

        将多个信号绘制在同一张图中，便于对比分析信号之间的关系。
        每个信号使用不同的颜色区分。

        Args:
            signals_data: 信号数据字典
                格式: {信号名: (时间戳列表, 信号值列表)}
            title: 图表标题，默认"多信号对比"
            save_path: 图片保存路径（可选）
            show: 是否显示图表窗口，默认为 True

        Returns:
            matplotlib Figure 对象

        示例：
            >>> signals = {
            ...     "车速": (ts1, vals1),
            ...     "转速": (ts2, vals2),
            ... }
            >>> plotter.plot_multi_signals(signals, title="车速与转速对比")
        """
        fig, ax = plt.subplots(figsize=self.figsize)

        # 遍历所有信号，逐条绘制
        for name, (ts, vals) in signals_data.items():
            # alpha=0.8 半透明，多条线重叠时更易分辨
            ax.plot(ts, vals, linewidth=1.0, label=name, alpha=0.8)

        ax.set_xlabel("时间 (s)")
        ax.set_ylabel("信号值")
        ax.set_title(title)
        ax.grid(True, alpha=0.3)
        ax.legend()

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')

        if show:
            plt.show()

        return fig

    def plot_radar_targets(self, targets: List[Dict[str, float]],
                           title: str = "雷达目标分布",
                           max_range: float = 100.0,
                           save_path: str = None,
                           show: bool = True) -> plt.Figure:
        """绘制雷达目标极坐标散点图

        用于毫米波雷达目标的可视化，以极坐标方式展示目标的距离和角度。
        目标点的颜色表示速度大小，直观展示目标分布情况。

        Args:
            targets: 目标列表，每个目标是一个字典，包含以下字段：
                - distance: 距离（米）
                - angle: 角度（度），正为右，负为左
                - speed: 速度（m/s），用于颜色映射
            title: 图表标题，默认"雷达目标分布"
            max_range: 最大显示距离（米），默认 100 米
            save_path: 图片保存路径（可选）
            show: 是否显示图表窗口，默认为 True

        Returns:
            matplotlib Figure 对象

        示例：
            >>> targets = [
            ...     {"distance": 50.0, "angle": 10.0, "speed": 15.0},
            ...     {"distance": 30.0, "angle": -5.0, "speed": -2.0},
            ... ]
            >>> plotter.plot_radar_targets(targets, max_range=100)

        注意：
            极坐标 0 度在正上方（车辆正前方），顺时针方向角度增加
            这符合车载雷达的常规显示方式
        """
        # 创建正方形画布，极坐标图需要等比例
        fig = plt.figure(figsize=(8, 8))
        # 添加极坐标子图
        ax = fig.add_subplot(111, projection='polar')

        if targets:
            # 将角度从度转换为弧度（matplotlib 极坐标使用弧度）
            angles = [np.radians(t.get("angle", 0)) for t in targets]
            distances = [t.get("distance", 0) for t in targets]
            speeds = [t.get("speed", 0) for t in targets]

            # 绘制散点图，颜色映射速度
            # cmap='jet' - 彩虹色，从蓝到红表示速度从小到大
            # edgecolors='k' - 黑色边框，使点更清晰
            scatter = ax.scatter(angles, distances, c=speeds, cmap='jet',
                                 s=50, alpha=0.7, edgecolors='k', linewidths=0.5)
            # 添加颜色条，标注速度含义
            plt.colorbar(scatter, ax=ax, label='速度 (m/s)', pad=0.1)

        # 极坐标配置：0 度在正上方（北方），顺时针方向
        ax.set_theta_zero_location('N')  # 0度在上方（车辆正前方）
        ax.set_theta_direction(-1)       # 顺时针为正方向（默认是逆时针）
        ax.set_rmax(max_range)           # 设置最大显示距离
        ax.set_title(title, pad=20)      # 标题，pad 调整与图的间距
        ax.grid(True, alpha=0.3)         # 网格线

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')

        if show:
            plt.show()

        return fig

    def plot_statistics(self, values: List[float], signal_name: str = "Signal",
                        unit: str = "", bins: int = 50,
                        save_path: str = None,
                        show: bool = True) -> plt.Figure:
        """绘制信号统计分析图（直方图 + 箱线图 + 统计量）

        综合展示信号的统计分布特征，包含：
        - 左侧：直方图（显示数值分布情况）
        - 右侧：箱线图（显示四分位数和异常值）
        - 旁边：统计量文字说明（均值、标准差、极值等）

        常用于测试数据分析阶段，快速了解信号的统计特性。

        Args:
            values: 信号值列表
            signal_name: 信号名称
            unit: 信号单位
            bins: 直方图的柱数，默认 50
            save_path: 图片保存路径（可选）
            show: 是否显示图表窗口，默认为 True

        Returns:
            matplotlib Figure 对象

        示例：
            >>> values = [1.2, 2.5, 3.1, 2.8, 1.9, ...]
            >>> plotter.plot_statistics(values, signal_name="加速度",
            ...                         unit="m/s²")
        """
        # 创建 1 行 2 列的子图布局
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        # ---- 左侧：直方图 ----
        ax1.hist(values, bins=bins, edgecolor='black', alpha=0.7, color='steelblue')
        ax1.set_xlabel(f"{signal_name} ({unit})" if unit else signal_name)
        ax1.set_ylabel("频数")
        ax1.set_title("信号分布直方图")
        ax1.grid(True, alpha=0.3, axis='y')  # 只显示纵向网格线

        # ---- 右侧：箱线图 ----
        ax2.boxplot(values, vert=True, patch_artist=True,
                    boxprops=dict(facecolor='lightblue'))
        ax2.set_ylabel(f"{signal_name} ({unit})" if unit else signal_name)
        ax2.set_title("箱线图")
        ax2.grid(True, alpha=0.3, axis='y')

        # ---- 统计量文字（显示在图的右侧） ----
        arr = np.array(values)
        stats_text = (
            f"统计量:\n"
            f"  样本数: {len(values)}\n"
            f"  均值: {np.mean(arr):.4f}\n"
            f"  标准差: {np.std(arr):.4f}\n"
            f"  最小值: {np.min(arr):.4f}\n"
            f"  最大值: {np.max(arr):.4f}\n"
            f"  中位数: {np.median(arr):.4f}"
        )
        # 使用 fig.text 在画布上添加文本，bbox 添加背景框
        fig.text(0.95, 0.5, stats_text, fontsize=10,
                 va='center', ha='left',
                 bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')

        if show:
            plt.show()

        return fig
