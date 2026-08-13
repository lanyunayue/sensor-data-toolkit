
# 📖 使用手册

&gt; 车载传感器数据采集与分析工具包 - 完整使用说明
&gt;
&gt; **版本**：v1.2.0 ｜ **更新时间**：2025-08-20 ｜ **作者**：巫伟鑫

---

## 目录

1. [环境准备](#1-环境准备)
2. [快速上手](#2-快速上手)
3. [CAN 数据解析](#3-can-数据解析)
4. [信号可视化](#4-信号可视化)
5. [报告生成](#5-报告生成)
6. [配置文件说明](#6-配置文件说明)
7. [常见问题](#7-常见问题)

---

## 1. 环境准备

### 1.1 系统要求
- **操作系统**：Windows 10/11（推荐）、macOS、Linux
- **Python 版本**：3.9 及以上
- **内存**：建议 4GB 以上（处理大数据文件时）

### 1.2 安装步骤

#### 第一步：克隆或下载项目
```bash
git clone https://github.com/lanyunayue/sensor-data-toolkit.git
cd sensor-data-toolkit
```

#### 第二步：（可选）创建虚拟环境
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

#### 第三步：安装依赖
```bash
pip install -r requirements.txt
```

依赖包清单：
| 包名 | 版本要求 | 用途 |
|------|---------|------|
| numpy | &gt;= 1.20.0 | 数值计算 |
| matplotlib | &gt;= 3.4.0 | 数据可视化 |
| pandas | &gt;= 1.3.0 | 数据处理 |
| openpyxl | &gt;= 3.0.0 | Excel 报告生成 |
| PyYAML | &gt;= 5.4.0 | 配置文件解析 |
| python-can | &gt;= 3.0.0 | CAN 总线处理 |
| cantools | &gt;= 35.0.0 | DBC 文件解析 |

#### 第四步：验证安装
```bash
python main.py --help
```
如果显示帮助信息，说明安装成功。

---

## 2. 快速上手

### 2.1 命令总览

工具支持三个主要命令：

| 命令 | 功能 | 常用场景 |
|------|------|---------|
| `parse` | 解析 CAN 数据文件，输出基本统计信息 | 快速查看数据概况 |
| `plot` | 绘制信号波形图 | 信号分析、问题定位 |
| `report` | 生成 Excel 测试报告 | 测试总结、文档输出 |

### 2.2 查看帮助

```bash
# 查看总帮助
python main.py --help

# 查看 parse 命令帮助
python main.py parse --help

# 查看 plot 命令帮助
python main.py plot --help

# 查看 report 命令帮助
python main.py report --help
```

---

## 3. CAN 数据解析

### 3.1 功能说明

`parse` 命令用于解析 CAN 数据文件，输出报文统计信息，支持 ASC 和 CSV 格式。如果提供 DBC 文件，还会显示 DBC 中定义的报文和信号数量。

### 3.2 命令格式

```bash
python main.py parse -i <输入文件> [--dbc <DBC文件>]
```

### 3.3 参数说明

| 参数 | 简写 | 必填 | 说明 |
|------|------|------|------|
| `--input` | `-i` | 是 | 输入 CAN 数据文件路径（支持 .asc / .csv） |
| `--dbc` | - | 否 | DBC 数据库文件路径 |

### 3.4 使用示例

#### 示例 1：仅解析数据文件（不使用 DBC）
```bash
python main.py parse -i test_data.asc
```

输出示例：
```
正在解析文件: test_data.asc
  共解析到 125680 条 CAN 报文
  时间范围: 0.000 - 60.000 s
  报文 ID 数量: 42

解析完成！
```

#### 示例 2：解析数据并加载 DBC
```bash
python main.py parse -i test_data.asc --dbc demo.dbc
```

输出示例：
```
正在解析文件: test_data.asc
  共解析到 125680 条 CAN 报文
  时间范围: 0.000 - 60.000 s
  报文 ID 数量: 42

加载 DBC 文件: demo.dbc
  共加载 28 个报文定义
  共加载 156 个信号定义

解析完成！
```

### 3.5 支持的数据格式

#### ASC 格式（Vector ASCII）
Vector 工具（CANoe / CANalyzer）导出的文本格式，内容示例：
```
date Mon Jun 10 10:00:00 2025
base hex  timestamps absolute
no internal events logged
// version 12.1.50
Begin TriggerBlock
   0.000000 1  123       Rx   d 8 00 00 00 00 00 00 00 00
   0.010000 1  456       Rx   d 8 AA BB CC DD EE FF 00 11
End TriggerBlock
```

#### CSV 格式
逗号分隔值格式，第一列为时间戳，第二列为报文 ID（十进制或十六进制），第三列为数据字节。

示例：
```
timestamp,id,data
0.0,0x123,00 00 00 00 00 00 00 00
0.01,0x456,AA BB CC DD EE FF 00 11
```

---

## 4. 信号可视化

### 4.1 功能说明

`plot` 命令用于绘制信号的时序波形图，支持多个信号在同一张图中对比显示。需要配合 DBC 文件使用。

### 4.2 命令格式

```bash
python main.py plot -i <输入文件> --dbc <DBC文件> -s <信号列表> [-o <输出图片>] [--no-show]
```

### 4.3 参数说明

| 参数 | 简写 | 必填 | 说明 |
|------|------|------|------|
| `--input` | `-i` | 是 | 输入 CAN 数据文件路径 |
| `--dbc` | - | 是 | DBC 数据库文件路径 |
| `--signals` | `-s` | 是 | 要绘制的信号名，多个用逗号分隔 |
| `--output` | `-o` | 否 | 输出图片路径（默认：signal_plot.png） |
| `--no-show` | - | 否 | 不显示图表窗口（批量处理时使用） |

### 4.4 使用示例

#### 示例 1：绘制单个信号
```bash
python main.py plot -i test.asc --dbc demo.dbc -s "VehicleSpeed"
```

#### 示例 2：绘制多个信号对比
```bash
python main.py plot -i test.asc --dbc demo.dbc -s "VehicleSpeed,EngineSpeed,AcceleratorPos"
```

#### 示例 3：保存图片且不显示窗口
```bash
python main.py plot -i test.asc --dbc demo.dbc -s "Signal_A" -o result.png --no-show
```

### 4.5 绘图功能说明

工具内置了 `SignalPlotter` 类，支持多种绘图方式：

| 方法 | 功能 | 适用场景 |
|------|------|---------|
| `plot_timeseries()` | 单信号时序图 | 查看单个信号的变化趋势 |
| `plot_multi_signals()` | 多信号对比图 | 多个信号之间的关联分析 |
| `plot_radar_targets()` | 雷达目标极坐标图 | 毫米波雷达目标分布可视化 |
| `plot_statistics()` | 直方图 + 箱线图 | 信号统计分布分析 |

### 4.6 中文显示

工具已内置中文字体配置，优先使用以下字体：
1. SimHei（黑体）
2. Microsoft YaHei（微软雅黑）
3. Arial Unicode MS

如果图表中中文显示为方框，请检查系统是否安装了中文字体。

---

## 5. 报告生成

### 5.1 功能说明

`report` 命令用于自动生成 Excel 格式的测试报告，包含测试汇总页和各信号详情页，自动计算统计指标并插入折线图。

### 5.2 命令格式

```bash
python main.py report -i <输入文件> --dbc <DBC文件> [-o <输出报告>]
```

### 5.3 参数说明

| 参数 | 简写 | 必填 | 说明 |
|------|------|------|------|
| `--input` | `-i` | 是 | 输入 CAN 数据文件路径 |
| `--dbc` | - | 是 | DBC 数据库文件路径 |
| `--output` | `-o` | 否 | 输出报告路径（默认：test_report.xlsx） |

### 5.4 使用示例

```bash
python main.py report -i test.asc --dbc demo.dbc -o test_report_20250801.xlsx
```

输出示例：
```
正在解析文件: test.asc
正在提取信号数据...
共提取到 156 个信号的数据

正在生成报告...
  生成 VehicleSpeed 详情页...
  生成 EngineSpeed 详情页...
  生成 AcceleratorPos 详情页...
  ...

报告已保存到: test_report_20250801.xlsx
```

### 5.5 报告结构

生成的 Excel 报告包含以下内容：

#### 测试汇总页（Sheet：测试汇总）
- 测试基本信息：测试名称、测试时间、测试人员、测试设备、数据文件、备注
- 信号统计表：所有信号的最小值、最大值、平均值、标准差、样本数、单位

#### 信号详情页（每个信号一个 Sheet）
- 信号详细数据表（时间戳 + 信号值，最多 10000 行）
- 信号趋势折线图
- 支持的数据行数限制可在配置文件中调整

### 5.6 报告样式

- **标题样式**：深蓝色背景 + 白色加粗字体
- **表头样式**：蓝色背景 + 白色加粗字体
- **数据行**：交替行背景色（斑马纹），便于阅读
- **字体**：微软雅黑
- **边框**：细实线边框

---

## 6. 配置文件说明

### 6.1 配置文件位置

默认配置文件位于 `config/default_config.yaml`，使用 YAML 格式。

### 6.2 配置项说明

```yaml
# CAN 解析配置
can_parser:
  default_byte_order: intel    # 默认字节序: intel (小端) 或 motorola (大端)
  timestamp_unit: s            # 时间戳单位: s (秒) 或 ms (毫秒)

# 可视化配置
visualization:
  figure_width: 12             # 图片宽度（英寸）
  figure_height: 6             # 图片高度（英寸）
  dpi: 150                     # 图片分辨率
  style: seaborn               # 绘图样式
  chinese_font: SimHei         # 中文字体

# 报告配置
report:
  max_rows_per_signal: 10000   # 每个信号最多写入的数据行数
  include_charts: true         # 是否包含图表
  output_format: xlsx          # 输出格式

# 数据处理配置
processing:
  moving_average_window: 5     # 滑动平均窗口大小
  outlier_threshold: 3.0       # 异常值检测阈值（标准差倍数）
```

### 6.3 使用自定义配置

可以通过代码加载自定义配置文件：

```python
from utils.config import Config

config = Config.from_yaml("my_config.yaml")

# 两种访问方式
print(config.can_parser.default_byte_order)  # 属性式访问
print(config["can_parser"]["default_byte_order"])  # 字典式访问
print(config.get("can_parser.default_byte_order"))  # 点分隔键访问
```

---

## 7. 常见问题

### Q1：运行时报错 "ModuleNotFoundError: No module named 'xxx'"

**原因**：依赖包没有安装或安装失败。

**解决方法**：
```bash
pip install -r requirements.txt
# 如果还不行，单独安装报错的包
pip install xxx
```

### Q2：图表中中文显示为方框或乱码

**原因**：系统缺少中文字体，或 Matplotlib 字体缓存有问题。

**解决方法**：
1. 确认系统安装了黑体（SimHei）或微软雅黑字体
2. 清除 Matplotlib 缓存：
   ```python
   import matplotlib
   print(matplotlib.get_cachedir())  # 找到缓存目录并删除
   ```
3. 重新运行程序

### Q3：DBC 文件加载后，信号解析出来的值不对

**可能原因**：
1. DBC 文件格式不完整，缺少某些定义
2. 字节序（Intel/Motorola）搞反了
3. 起始位的计算方式不同

**排查方法**：
1. 用 CANoe 加载同一个 DBC 和数据文件对比
2. 检查信号的字节序设置是否正确
3. 手动计算几个值进行验证

### Q4：数据文件太大，解析很慢或内存不足

**原因**：ASC 是文本格式，大文件解析确实比较慢。

**解决方法**：
1. 优先使用 BLF 等二进制格式（后续版本会支持）
2. 分段处理数据文件
3. 增加系统虚拟内存

### Q5：生成的 Excel 报告打开后提示文件损坏

**可能原因**：
1. 文件没有写完就被关闭了
2. 信号名称包含 Excel 不支持的特殊字符
3. 工作表名称超过 31 个字符（Excel 限制）

**解决方法**：
1. 确保程序正常执行完毕
2. 检查信号名称中是否有 `\ / ? * [ ]` 等特殊字符
3. 工具已自动截断过长的表名，如果仍有问题请手动检查

### Q6：支持哪些 CAN 数据格式？目前只支持 ASC 和 CSV 吗？

**答**：目前 v1.x 版本仅支持 ASC 和 CSV 两种文本格式。BLF、MDF、TRC 等格式在后续版本的开发计划中。

如果需要处理其他格式，可以先用 CANoe 或其他工具转换成 ASC 格式。

### Q7：能不能批量处理多个文件？

**答**：目前命令行工具暂不支持批量处理，可以自己写一个简单的脚本循环调用，例如：

```python
import os
import subprocess

input_dir = "data/"
dbc_file = "demo.dbc"

for filename in os.listdir(input_dir):
    if filename.endswith(".asc"):
        input_path = os.path.join(input_dir, filename)
        output_path = input_path.replace(".asc", "_report.xlsx")
        subprocess.run([
            "python", "main.py", "report",
            "-i", input_path,
            "--dbc", dbc_file,
            "-o", output_path
        ])
```

批量处理功能也在后续的开发计划中~

---

## 联系反馈

如果在使用过程中遇到问题，或者有好的建议，欢迎通过以下方式联系我：

- 📧 邮箱：wwxwuweixin@qq.com
- 🌐 GitHub：[github.com/lanyunayue](https://github.com/lanyunayue)
- 💬 提 Issue：直接在项目仓库提 Issue

我会尽量回复大家的问题，一起学习进步！
