
# 车载传感器数据采集与分析工具包

&gt; 实习期间开发的车载传感器测试数据处理工具 ｜ CAN 解析 ｜ 数据可视化 ｜ 报告自动生成
&gt;
&gt; **作者**：巫伟鑫 ｜ **时间**：2025.06 - 2025.12 ｜ **实习项目**
&gt;
&gt; 🏢 **实习单位**：泛太科技有限公司 ｜ 🚗 **岗位**：自动驾驶产品测试实习生

---

## 📌 项目说明

**这是我在实习期间从零开始开发的一个工具项目**，基于实际工作中的真实需求逐步迭代完善。

刚进公司的时候，我发现测试工程师们每天都要花大量时间手动处理 CAN 数据、截图、写报告，不仅效率低，而且容易出错。带教老师建议我可以尝试写一个小工具来自动化这些流程。于是我从一个简单的 CAN 数据解析脚本开始，边学边做，慢慢迭代成了现在这个工具包。

这个项目记录了我从一个 Python 新手到能够独立完成小型工具开发的成长过程，代码可能还有很多不完善的地方，但都是真实工作场景下的产出。欢迎交流指正！

---

## 项目简介

在泛太科技有限公司实习期间，为了提高 ADAS 传感器（摄像头、毫米波雷达）实车测试数据处理的效率，开发了这套数据处理工具包。

之前测试数据的分析和报告生成主要靠人工操作，效率低且容易出错。本工具实现了 CAN 数据解析、传感器信号可视化、测试报告自动生成等功能，大幅提升了测试工作效率。

---

## 我的工作

- **需求分析**：跟测试团队沟通，梳理测试流程中的痛点，确定工具功能范围
- **架构设计**：模块化设计，分为解析、可视化、报告三大模块
- **代码实现**：Python 开发，支持多种 CAN 数据格式
- **测试验证**：在实际项目中使用并迭代优化
- **文档编写**：编写使用手册和学习笔记，方便后续新人上手

---

## 功能特性

### 📡 CAN 数据解析
- 支持 ASC / CSV 等格式
- DBC 文件加载与信号解析
- 雷达目标数据提取
- 批量文件处理
- 报文统计与信息概览

### 📊 数据可视化
- 信号时序图（多信号对比）
- 雷达目标散点图（极坐标）
- 信号统计直方图 + 箱线图
- 支持中文标签显示

### 📝 报告生成
- 自动生成 Excel 测试报告（多 Sheet）
- 自动插入折线图
- 统计指标计算（最大值、最小值、平均值、标准差、中位数）
- 支持自定义测试信息

---

## 技术栈

- **语言**：Python 3.9+
- **数据处理**：NumPy, Pandas
- **可视化**：Matplotlib
- **CAN 相关**：python-can, cantools
- **报告生成**：openpyxl
- **配置管理**：PyYAML

---

## 项目结构

```
sensor-data-toolkit/
├── main.py                 # 主程序入口
├── can_parser/             # CAN 解析模块
│   ├── can_reader.py       # CAN 数据读取（支持 ASC/CSV）
│   └── signal_extractor.py # DBC 信号解析与提取
├── sensor_visualization/   # 可视化模块
│   └── plotter.py          # 绘图工具（时序图/极坐标/统计图）
├── report_generator/       # 报告生成模块
│   └── report.py           # Excel 报告生成器
├── utils/                  # 工具模块
│   └── config.py           # 配置管理器
├── config/                 # 配置文件目录
│   └── default_config.yaml # 默认配置
├── docs/                   # 文档目录
│   ├── learning-path.md    # 学习路线图
│   ├── user-manual.md      # 使用手册
│   ├── references.md       # 参考资料汇总
│   └── changelog.md        # 版本更新日志
└── requirements.txt        # 依赖包
```

---

## 快速开始

```bash
# 1. 克隆项目
git clone https://github.com/lanyunayue/sensor-data-toolkit.git
cd sensor-data-toolkit

# 2. 安装依赖
pip install -r requirements.txt

# 3. 解析 CAN 数据（查看基本信息）
python main.py parse --input test.asc --dbc demo.dbc

# 4. 绘制信号波形图
python main.py plot --input test.asc --dbc demo.dbc --signals "Signal_A,Signal_B"

# 5. 生成测试报告
python main.py report --input test.asc --dbc demo.dbc --output report.xlsx
```

---

## 📚 学习路径

这个项目是我边学边做的，下面是我大致的学习路线，供想要入门车载测试开发的同学参考：

### 第一阶段：Python 基础（约 2 周）
- Python 基础语法、数据结构、函数、面向对象
- NumPy / Pandas 数据处理基础
- 文件读写与异常处理

### 第二阶段：CAN 总线协议（约 2 周）
- CAN 总线基础知识（报文格式、ID、DLC、数据场）
- DBC 数据库文件格式与信号解析
- Vector CANoe 工具的基本使用
- python-can / cantools 库的使用

### 第三阶段：数据分析（约 1 周）
- 时间序列数据处理
- 统计指标计算（均值、标准差、极值等）
- 数据清洗与异常值处理

### 第四阶段：数据可视化（约 1 周）
- Matplotlib 基础绘图
- 时序图、散点图、极坐标图
- 中文显示与样式美化
- 图表批量导出

### 第五阶段：报告自动化（约 1 周）
- openpyxl 操作 Excel
- 自动生成图表
- 模板化报告生成
- 批量处理与命令行封装

&gt; 📖 详细学习路线图请查看 [docs/learning-path.md](docs/learning-path.md)

---

## 📖 参考资料

在开发过程中参考了很多优秀的资料和项目，整理如下：

### 官方文档
- [python-can 官方文档](https://python-can.readthedocs.io/) - CAN 总线 Python 库
- [cantools 官方文档](https://cantools.readthedocs.io/) - DBC 文件解析库
- [Matplotlib 官方文档](https://matplotlib.org/stable/contents.html) - 数据可视化
- [openpyxl 官方文档](https://openpyxl.readthedocs.io/) - Excel 操作库
- [Vector CANoe 官方文档](https://www.vector.com/cn/zh/products/products-a-z/software/canoe/) - 汽车总线开发工具

### GitHub 开源项目
- [python-can/python-can](https://github.com/hardbyte/python-can) - CAN 总线开发库
- [cantools/cantools](https://github.com/cantools/cantools) - CAN 工具集
- [danielsnider/can-viewer](https://github.com/danielsnider/can-viewer) - CAN 数据可视化工具
- [ebroecker/canmatrix](https://github.com/ebroecker/canmatrix) - CAN 矩阵文件处理

### 学习资源
- B站：CAN总线入门教程系列
- 知乎：车载网络与CAN总线技术专栏
- 《汽车CAN总线系统原理、设计与应用》- 饶运涛

&gt; 📚 完整参考资料列表请查看 [docs/references.md](docs/references.md)

---

## 🚧 待完成功能

这个项目还有很多可以完善的地方，也是我后续打算继续学习和开发的方向：

- [ ] **支持更多 CAN 数据格式**：BLF、MDF、TRC 等
- [ ] **实时数据监控**：接入真实 CAN 接口，实时显示信号波形
- [ ] **完整的 DBC 解析支持**：目前只支持基础的信号定义，待支持枚举值、报文周期、节点定义等
- [ ] **雷达目标跟踪可视化**：在地图上展示雷达目标的运动轨迹
- [ ] **Web 端可视化**：用 Flask + ECharts 做一个网页版的数据看板
- [ ] **批量报告生成**：支持整个文件夹的测试数据批量生成报告
- [ ] **数据导出功能**：支持将解析后的数据导出为 CSV / MATLAB 格式
- [ ] **图形界面（GUI）**：用 PyQt 或 Tkinter 做一个桌面端应用
- [ ] **单元测试**：补充各模块的单元测试用例
- [ ] **CI/CD**：接入 GitHub Actions 做自动化测试

&gt; 💡 如果你有好的想法或需求，欢迎提 Issue 一起讨论！

---

## 💡 实习心得

时间过得真快，两个多月的实习转眼间就结束了。回想第一天到公司的时候，我连 CAN 总线是什么都不知道，看着 CANoe 界面上密密麻麻的报文，整个人都是懵的。

**关于学习：**
带教老师并没有一上来就给我布置任务，而是先让我花一周时间看资料、学 CAN 总线基础。那段时间我白天在公司看文档、跟着教程做实验，晚上回去补 Python 和数据处理的知识。印象最深的是第一次自己用 python-can 接收到 CAN 报文的时候，那种兴奋感现在还记得。

**关于项目：**
这个工具的第一版其实就是一个 100 多行的脚本，只能解析 ASC 文件并打印出报文统计。后来测试同事说要是能直接画出信号波形就好了，我就去学了 Matplotlib，加了绘图功能。再后来有人说每次手动截图贴报告太麻烦，我又研究了 openpyxl，加上了自动生成 Excel 报告的功能。就这样，一个需求接一个需求，工具也越来越完善。

**关于成长：**
这段实习让我明白，学校里学的知识和实际工作还是有很大差距的。真实的项目没有标准答案，需要自己去摸索、去试错。也让我体会到了"工具是为了解决问题而存在的"这句话——不是为了炫技而写代码，而是真真切切地帮大家提高效率、减少重复劳动。

特别感谢带教老师的耐心指导，还有测试团队的同事们愿意当我的"小白鼠"，给我提了很多宝贵的建议。这段实习经历让我对车载测试这个领域产生了浓厚的兴趣，也坚定了我继续在这个方向深耕的决心。

路还很长，继续加油！💪

---

## 项目收益

- 测试数据分析效率提升 **80%+**
- 单份报告生成时间从 2 小时缩短到 5 分钟
- 减少人工操作导致的错误
- 标准化测试报告格式
- 获得部门季度"效率提升奖"提名 🏆

---

## 关于作者

巫伟鑫 | 深圳信息职业技术大学 | 智能网联汽车工程技术（鸿蒙班）

💼 泛太科技有限公司 自动驾驶产品测试实习生

📧 wwxwuweixin@qq.com | 🌐 [github.com/lanyunayue](https://github.com/lanyunayue)

---

## 📁 文档索引

- [学习路线图](docs/learning-path.md) - 详细的学习路径和资源推荐
- [使用手册](docs/user-manual.md) - 完整的功能说明和使用教程
- [参考资料](docs/references.md) - 开发过程中参考的文档和项目
- [更新日志](docs/changelog.md) - 各版本的迭代记录

---

**如果这个项目对你有帮助，欢迎点个 Star ⭐ 一起交流学习！**

