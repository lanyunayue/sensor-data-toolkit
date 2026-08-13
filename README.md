
# 车载传感器数据采集与分析工具包

> 实习期间开发的车载传感器测试数据处理工具 ｜ CAN 解析 ｜ 数据可视化 ｜ 报告生成
>
> **作者**：巫伟鑫 ｜ **时间**：2025.06 - 2025.08 ｜ **实习项目**

---

## 项目简介

在江苏泛太科技有限公司实习期间，为了提高车载传感器（毫米波雷达、摄像头）算法测试的效率，开发了这套数据处理工具包。

之前测试数据的分析和报告生成主要靠人工操作，效率低且容易出错。本工具实现了 CAN 数据解析、传感器信号可视化、测试报告自动生成等功能，大幅提升了测试工作效率。

---

## 我的工作

- 需求分析：梳理测试流程中的痛点，确定工具功能范围
- 架构设计：模块化设计，分为解析、可视化、报告三大模块
- 代码实现：Python 开发，支持多种 CAN 数据格式
- 测试验证：在实际项目中使用并迭代优化

---

## 功能特性

### 📡 CAN 数据解析
- 支持 ASC / BLF / CSV 等格式
- DBC 文件加载与信号解析
- 雷达目标数据提取
- 批量文件处理

### 📊 数据可视化
- 信号时序图（多信号对比）
- 雷达目标散点图
- 极坐标图（雷达目标分布）
- 交互式数据回放

### 📝 报告生成
- 自动生成 Excel 测试报告（多 Sheet）
- 自动插入图表
- 统计指标计算（最大值、最小值、平均值、标准差）

---

## 技术栈

- **语言**：Python 3.9+
- **数据处理**：NumPy, Pandas
- **可视化**：Matplotlib
- **CAN 相关**：python-can, cantools
- **报告生成**：openpyxl
- **配置**：PyYAML

---

## 项目结构

```
sensor-data-toolkit/
├── main.py                 # 主程序入口
├── can_parser/             # CAN 解析模块
│   ├── can_reader.py       # CAN 数据读取
│   └── dbc_loader.py       # DBC 文件加载
├── sensor_visualization/   # 可视化模块
│   ├── plotter.py          # 绘图工具
│   └── replay.py           # 数据回放
├── report_generator/       # 报告生成模块
│   └── report.py           # 报告生成器
├── config/                 # 配置文件
└── requirements.txt        # 依赖包
```

---

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 解析 CAN 数据
python main.py parse --input test.asc --dbc demo.dbc

# 绘制信号波形
python main.py plot --input test.asc --signals "Signal_A,Signal_B"

# 生成测试报告
python main.py report --input test.asc --dbc demo.dbc --output report.xlsx
```

---

## 项目收益

- 测试数据分析效率提升 **80%+**
- 报告生成时间从 2 小时缩短到 5 分钟
- 减少人工操作导致的错误
- 标准化测试报告格式

---

## 关于作者

巫伟鑫 | 深圳信息职业技术大学 | 智能网联汽车工程技术（鸿蒙班）

💼 江苏泛太科技有限公司 车载传感器算法测试实习生

📧 wwxwuweixin@qq.com | 🌐 github.com/lanyunayue

---

**如果这个项目对你有帮助，欢迎点个 Star ⭐**
