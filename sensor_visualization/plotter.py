"""
信号波形绘图工具
作者：巫伟鑫
"""

import matplotlib.pyplot as plt
import matplotlib
from typing import List, Dict, Tuple, Optional
import numpy as np

# 设置中文字体
try:
    matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
    matplotlib.rcParams['axes.unicode_minus'] = False
except:
    pass


class SignalPlotter:
    """信号绘图工具"""

    def __init__(self, figsize: Tuple[int, int] = (12, 6)):
        self.figsize = figsize

    def plot_timeseries(self, timestamps: List[float], values: List[float],
                        signal_name: str = "Signal", unit: str = "",
                        title: str = "", save_path: str = None,
                        show: bool = True) -> plt.Figure:
        """绘制信号时序图

        Args:
            timestamps: 时间戳列表
            values: 信号值列表
            signal_name: 信号名称
            unit: 单位
            title: 图表标题
            save_path: 保存路径（可选）
            show: 是否显示

        Returns:
            matplotlib Figure 对象
        """
        fig, ax = plt.subplots(figsize=self.figsize)

        ax.plot(timestamps, values, linewidth=1.0, label=signal_name)

        ylabel = signal_name
        if unit:
            ylabel += f" ({unit})"
        ax.set_ylabel(ylabel)
        ax.set_xlabel("时间 (s)")

        if title:
            ax.set_title(title)
        else:
            ax.set_title(f"{signal_name} 时序图")

        ax.grid(True, alpha=0.3)
        ax.legend()

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')

        if show:
            plt.show()

        return fig

    def plot_multi_signals(self, signals_data: Dict[str, Tuple[List[float], List[float]]],
                           title: str = "多信号对比",
                           save_path: str = None,
                           show: bool = True) -> plt.Figure:
        """绘制多个信号的对比图

        Args:
            signals_data: 字典 {信号名: (时间戳列表, 值列表)}
            title: 图表标题
            save_path: 保存路径
            show: 是否显示
        """
        fig, ax = plt.subplots(figsize=self.figsize)

        for name, (ts, vals) in signals_data.items():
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
        """绘制雷达目标散点图（极坐标）

        Args:
            targets: 目标列表，每个目标包含 distance, angle 等字段
            title: 图表标题
            max_range: 最大显示距离（米）
        """
        fig = plt.figure(figsize=(8, 8))
        ax = fig.add_subplot(111, projection='polar')

        if targets:
            angles = [np.radians(t.get("angle", 0)) for t in targets]
            distances = [t.get("distance", 0) for t in targets]
            speeds = [t.get("speed", 0) for t in targets]

            # 颜色表示速度
            scatter = ax.scatter(angles, distances, c=speeds, cmap='jet',
                                 s=50, alpha=0.7, edgecolors='k', linewidths=0.5)
            plt.colorbar(scatter, ax=ax, label='速度 (m/s)', pad=0.1)

        ax.set_theta_zero_location('N')  # 0度在上方
        ax.set_theta_direction(-1)       # 顺时针
        ax.set_rmax(max_range)
        ax.set_title(title, pad=20)
        ax.grid(True, alpha=0.3)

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
        """绘制信号统计信息（直方图 + 统计量）

        Args:
            values: 信号值列表
            signal_name: 信号名称
            unit: 单位
            bins: 直方图柱数
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        # 直方图
        ax1.hist(values, bins=bins, edgecolor='black', alpha=0.7, color='steelblue')
        ax1.set_xlabel(f"{signal_name} ({unit})" if unit else signal_name)
        ax1.set_ylabel("频数")
        ax1.set_title("信号分布直方图")
        ax1.grid(True, alpha=0.3, axis='y')

        # 箱线图 + 统计信息
        ax2.boxplot(values, vert=True, patch_artist=True,
                    boxprops=dict(facecolor='lightblue'))
        ax2.set_ylabel(f"{signal_name} ({unit})" if unit else signal_name)
        ax2.set_title("箱线图")
        ax2.grid(True, alpha=0.3, axis='y')

        # 统计量文字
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
        fig.text(0.95, 0.5, stats_text, fontsize=10,
                 va='center', ha='left',
                 bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')

        if show:
            plt.show()

        return fig
