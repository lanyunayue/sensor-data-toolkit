"""
车载传感器数据采集与分析工具包 - 主程序入口
作者：巫伟鑫
日期：2025-06-15

使用示例：
  python main.py parse --input test.asc --dbc demo.dbc
  python main.py plot --input test.asc --signals "Signal_A,Signal_B"
  python main.py report --input test.asc --dbc demo.dbc --output report.xlsx
"""

import argparse
import sys
import os


def cmd_parse(args):
    """解析 CAN 数据"""
    from can_parser.can_reader import CANReader
    from can_parser.signal_extractor import SignalExtractor

    print(f"正在解析文件: {args.input}")
    reader = CANReader(args.input)
    print(f"  共解析到 {len(reader)} 条 CAN 报文")
    print(f"  时间范围: {reader.get_time_range()[0]:.3f} - {reader.get_time_range()[1]:.3f} s")
    print(f"  报文 ID 数量: {len(reader.get_unique_ids())}")

    if args.dbc:
        print(f"\n加载 DBC 文件: {args.dbc}")
        extractor = SignalExtractor()
        extractor.load_dbc(args.dbc)
        print(f"  共加载 {len(extractor.messages)} 个报文定义")

        # 统计各报文的信号数
        total_signals = sum(len(m.signals) for m in extractor.messages.values())
        print(f"  共加载 {total_signals} 个信号定义")

    print("\n解析完成！")


def cmd_plot(args):
    """绘制信号波形"""
    from can_parser.can_reader import CANReader
    from can_parser.signal_extractor import SignalExtractor
    from sensor_visualization.plotter import SignalPlotter

    print(f"正在解析文件: {args.input}")
    reader = CANReader(args.input)

    if not args.dbc:
        print("错误：绘图需要 DBC 文件来解析信号")
        return

    extractor = SignalExtractor()
    extractor.load_dbc(args.dbc)

    signal_names = [s.strip() for s in args.signals.split(",")]
    print(f"要绘制的信号: {signal_names}")

    plotter = SignalPlotter()
    signals_data = {}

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
            print(f"  {sig_name}: 未找到数据")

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
        print("\n没有可绘制的信号数据")


def cmd_report(args):
    """生成测试报告"""
    from can_parser.can_reader import CANReader
    from can_parser.signal_extractor import SignalExtractor
    from report_generator.report import ReportGenerator
    import numpy as np

    print(f"正在解析文件: {args.input}")
    reader = CANReader(args.input)

    if not args.dbc:
        print("错误：生成报告需要 DBC 文件")
        return

    extractor = SignalExtractor()
    extractor.load_dbc(args.dbc)

    print("正在提取信号数据...")

    # 收集所有信号数据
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

    # 生成报告
    print("\n正在生成报告...")
    generator = ReportGenerator()

    # 计算统计信息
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

    # 汇总页
    test_info = {
        "test_name": os.path.basename(args.input),
        "data_file": args.input,
        "tester": "巫伟鑫",
    }
    generator.generate_summary_sheet(test_info, signals_stats)

    # 各信号详情页（最多 10 个信号，避免文件太大）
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

    # 保存
    output_file = args.output or "test_report.xlsx"
    generator.save(output_file)
    print(f"\n报告已保存到: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="车载传感器数据采集与分析工具包",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s parse -i test.asc --dbc demo.dbc
  %(prog)s plot -i test.asc --dbc demo.dbc -s "Signal_A,Signal_B"
  %(prog)s report -i test.asc --dbc demo.dbc -o report.xlsx
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # parse 子命令
    parse_parser = subparsers.add_parser("parse", help="解析 CAN 数据文件")
    parse_parser.add_argument("-i", "--input", required=True, help="输入文件 (ASC/CSV)")
    parse_parser.add_argument("--dbc", help="DBC 文件路径")
    parse_parser.set_defaults(func=cmd_parse)

    # plot 子命令
    plot_parser = subparsers.add_parser("plot", help="绘制信号波形")
    plot_parser.add_argument("-i", "--input", required=True, help="输入文件")
    plot_parser.add_argument("--dbc", required=True, help="DBC 文件路径")
    plot_parser.add_argument("-s", "--signals", required=True, help="信号名，多个用逗号分隔")
    plot_parser.add_argument("-o", "--output", help="输出图片路径")
    plot_parser.add_argument("--no-show", action="store_true", help="不显示图表")
    plot_parser.set_defaults(func=cmd_plot)

    # report 子命令
    report_parser = subparsers.add_parser("report", help="生成测试报告")
    report_parser.add_argument("-i", "--input", required=True, help="输入文件")
    report_parser.add_argument("--dbc", required=True, help="DBC 文件路径")
    report_parser.add_argument("-o", "--output", help="输出报告路径")
    report_parser.set_defaults(func=cmd_report)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
