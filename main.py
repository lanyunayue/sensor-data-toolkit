"""
车载传感器数据采集与分析工具包 - 主程序入口
============================================

本文件是整个工具包的命令行入口，使用 argparse 实现子命令架构，
提供以下三个主要功能：
    1. parse  - 解析 CAN 数据文件，输出统计信息
    2. plot   - 绘制信号波形图
    3. report - 生成 Excel 测试报告

使用方式：
    python main.py <子命令> [参数]

示例：
    python main.py parse -i test.asc --dbc demo.dbc
    python main.py plot -i test.asc --dbc demo.dbc -s "Signal_A,Signal_B"
    python main.py report -i test.asc --dbc demo.dbc -o report.xlsx

作者：巫伟鑫
日期：2025-06-15
"""

import argparse
import sys
import os


def cmd_parse(args):
    """parse 子命令处理函数 - 解析 CAN 数据文件

    读取 CAN 数据文件，解析报文，并输出基本统计信息。
    如果提供了 DBC 文件，还会加载并显示 DBC 定义的报文和信号数量。

    输出内容：
        - 报文总数
        - 时间范围（起始时间 - 结束时间）
        - 唯一报文 ID 数量
        - （DBC 模式）报文定义数、信号定义数

    Args:
        args: argparse 解析后的命令行参数对象
            - input: 输入文件路径
            - dbc: DBC 文件路径（可选）
    """
    from can_parser.can_reader import CANReader
    from can_parser.signal_extractor import SignalExtractor

    print(f"正在解析文件: {args.input}")
    reader = CANReader(args.input)
    print(f"  共解析到 {len(reader)} 条 CAN 报文")
    print(f"  时间范围: {reader.get_time_range()[0]:.3f} - {reader.get_time_range()[1]:.3f} s")
    print(f"  报文 ID 数量: {len(reader.get_unique_ids())}")

    # 如果指定了 DBC 文件，加载并显示统计
    if args.dbc:
        print(f"\n加载 DBC 文件: {args.dbc}")
        extractor = SignalExtractor()
        extractor.load_dbc(args.dbc)
        print(f"  共加载 {len(extractor.messages)} 个报文定义")

        # 统计所有信号的总数
        total_signals = sum(len(m.signals) for m in extractor.messages.values())
        print(f"  共加载 {total_signals} 个信号定义")

    print("\n解析完成！")


def cmd_plot(args):
    """plot 子命令处理函数 - 绘制信号波形图

    读取 CAN 数据文件和 DBC 文件，提取指定信号的数据并绘制对比图。
    支持多个信号在同一张图中对比显示。

    Args:
        args: argparse 解析后的命令行参数对象
            - input: 输入文件路径
            - dbc: DBC 文件路径（必填）
            - signals: 信号名列表，逗号分隔
            - output: 输出图片路径（可选）
            - no_show: 不显示图表窗口（批量处理时用）
    """
    from can_parser.can_reader import CANReader
    from can_parser.signal_extractor import SignalExtractor
    from sensor_visualization.plotter import SignalPlotter

    print(f"正在解析文件: {args.input}")
    reader = CANReader(args.input)

    # 绘图必须要有 DBC 才能解析信号
    if not args.dbc:
        print("错误：绘图需要 DBC 文件来解析信号")
        return

    extractor = SignalExtractor()
    extractor.load_dbc(args.dbc)

    # 解析信号名列表（逗号分隔）
    signal_names = [s.strip() for s in args.signals.split(",")]
    print(f"要绘制的信号: {signal_names}")

    plotter = SignalPlotter()
    signals_data = {}

    # 逐个提取信号数据
    for sig_name in signal_names:
        timestamps = []
        values = []
        for msg in reader:
            val = extractor.extract_signal(msg, sig_name)
            if val is not None:
                timestamps.append(msg.timestamp)
                values.append(val)

        if values:
            signals_data[sig_name] = (timestamps, values)
            print(f"  {sig_name}: {len(values)} 个数据点")
        else:
            print(f"  {sig_name}: 未找到数据（请检查信号名是否正确）")

    if signals_data:
        output_file = args.output or "signal_plot.png"
        plotter.plot_multi_signals(
            signals_data,
            title="信号波形对比",
            save_path=output_file,
            show=not args.no_show
        )
        print(f"\n图表已保存到: {output_file}")
    else:
        print("\n没有可绘制的信号数据，请检查 DBC 文件和信号名是否正确")


def cmd_report(args):
    """report 子命令处理函数 - 生成测试报告

    读取 CAN 数据文件和 DBC 文件，提取所有信号的数据，
    自动生成包含汇总页和信号详情页的 Excel 测试报告。

    报告结构：
        1. 测试汇总页 - 测试基本信息 + 所有信号的统计指标
        2. 信号详情页 - 每个信号一个 Sheet，包含数据表和折线图
           （最多生成 10 个信号的详情页，避免文件过大）

    Args:
        args: argparse 解析后的命令行参数对象
            - input: 输入文件路径
            - dbc: DBC 文件路径（必填）
            - output: 输出报告路径（可选，默认 test_report.xlsx）
    """
    from can_parser.can_reader import CANReader
    from can_parser.signal_extractor import SignalExtractor
    from report_generator.report import ReportGenerator
    import numpy as np

    print(f"正在解析文件: {args.input}")
    reader = CANReader(args.input)

    # 生成报告必须要有 DBC
    if not args.dbc:
        print("错误：生成报告需要 DBC 文件")
        return

    extractor = SignalExtractor()
    extractor.load_dbc(args.dbc)

    print("正在提取信号数据...")

    # 收集所有信号的时间序列数据
    all_signal_data = {}
    for msg in reader:
        if msg.msg_id in extractor.messages:
            dbc_msg = extractor.messages[msg.msg_id]
            for sig_name, sig in dbc_msg.signals.items():
                val = extractor.extract_signal(msg, sig_name)
                if val is not None:
                    if sig_name not in all_signal_data:
                        all_signal_data[sig_name] = {"ts": [], "vals": [], "unit": sig.unit}
                    all_signal_data[sig_name]["ts"].append(msg.timestamp)
                    all_signal_data[sig_name]["vals"].append(val)

    print(f"共提取到 {len(all_signal_data)} 个信号的数据")

    # ---- 生成报告 ----
    print("\n正在生成报告...")
    generator = ReportGenerator()

    # 计算各信号的统计指标
    signals_stats = {}
    for sig_name, data in all_signal_data.items():
        arr = np.array(data["vals"])
        signals_stats[sig_name] = {
            "min": float(np.min(arr)),
            "max": float(np.max(arr)),
            "mean": float(np.mean(arr)),
            "std": float(np.std(arr)),
            "count": len(arr),
            "unit": data["unit"],
        }

    # 生成测试汇总页
    test_info = {
        "test_name": os.path.basename(args.input),
        "data_file": args.input,
        "tester": "巫伟鑫",
    }
    generator.generate_summary_sheet(test_info, signals_stats)

    # 生成各信号详情页（最多 10 个，避免 Excel 文件太大）
    count = 0
    for sig_name, data in all_signal_data.items():
        if count >= 10:
            break
        print(f"  生成 {sig_name} 详情页...")
        generator.generate_signal_sheet(
            sheet_name=sig_name[:25],
            timestamps=data["ts"],
            values=data["vals"],
            signal_name=sig_name,
            unit=data["unit"],
        )
        count += 1

    # 保存报告
    output_file = args.output or "test_report.xlsx"
    generator.save(output_file)
    print(f"\n报告已保存到: {output_file}")


def main():
    """主函数 - 解析命令行参数并分发到对应的子命令处理函数

    使用 argparse 的子命令模式实现，每个子命令有独立的参数定义。
    支持的子命令：parse、plot、report
    """
    parser = argparse.ArgumentParser(
        description="车载传感器数据采集与分析工具包",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  %(prog)s parse -i test.asc --dbc demo.dbc      # 解析 CAN 数据
  %(prog)s plot -i test.asc --dbc demo.dbc -s "Signal_A,Signal_B"  # 绘制信号波形
  %(prog)s report -i test.asc --dbc demo.dbc -o report.xlsx  # 生成测试报告
        """
    )

    # 创建子命令解析器
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # ============================================================
    # parse 子命令
    # ============================================================
    parse_parser = subparsers.add_parser("parse", help="解析 CAN 数据文件，输出统计信息")
    parse_parser.add_argument("-i", "--input", required=True, help="输入文件路径 (支持 ASC/CSV 格式)")
    parse_parser.add_argument("--dbc", help="DBC 数据库文件路径（可选）")
    parse_parser.set_defaults(func=cmd_parse)

    # ============================================================
    # plot 子命令
    # ============================================================
    plot_parser = subparsers.add_parser("plot", help="绘制信号波形图")
    plot_parser.add_argument("-i", "--input", required=True, help="输入 CAN 数据文件路径")
    plot_parser.add_argument("--dbc", required=True, help="DBC 数据库文件路径")
    plot_parser.add_argument("-s", "--signals", required=True, help="要绘制的信号名，多个用逗号分隔")
    plot_parser.add_argument("-o", "--output", help="输出图片路径（默认 signal_plot.png）")
    plot_parser.add_argument("--no-show", action="store_true", help="不显示图表窗口（批量处理时使用）")
    plot_parser.set_defaults(func=cmd_plot)

    # ============================================================
    # report 子命令
    # ============================================================
    report_parser = subparsers.add_parser("report", help="生成 Excel 格式测试报告")
    report_parser.add_argument("-i", "--input", required=True, help="输入 CAN 数据文件路径")
    report_parser.add_argument("--dbc", required=True, help="DBC 数据库文件路径")
    report_parser.add_argument("-o", "--output", help="输出报告路径（默认 test_report.xlsx）")
    report_parser.set_defaults(func=cmd_report)

    # 解析命令行参数
    args = parser.parse_args()

    # 没有指定子命令时显示帮助
    if not args.command:
        parser.print_help()
        sys.exit(1)

    # 调用对应的子命令处理函数
    args.func(args)


if __name__ == "__main__":
    main()
