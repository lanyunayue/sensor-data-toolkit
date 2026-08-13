
# 📚 参考资料汇总

&gt; 开发过程中参考过的文档、教程、开源项目和书籍，整理出来方便大家查阅
&gt;
&gt; **整理人**：巫伟鑫 ｜ **更新时间**：2025-08-20

---

## 目录

1. [官方文档](#1-官方文档)
2. [GitHub 开源项目](#2-github-开源项目)
3. [学习教程](#3-学习教程)
4. [推荐书籍](#4-推荐书籍)
5. [技术博客与社区](#5-技术博客与社区)
6. [工具软件](#6-工具软件)

---

## 1. 官方文档

### 1.1 Python 相关

| 项目 | 官方地址 | 说明 |
|------|---------|------|
| Python 官方文档 | https://docs.python.org/zh-cn/3/ | Python 语言官方文档 |
| NumPy 官方文档 | https://numpy.org/doc/ | 数值计算库 |
| Pandas 官方文档 | https://pandas.pydata.org/docs/ | 数据分析库 |
| Matplotlib 官方文档 | https://matplotlib.org/stable/contents.html | 数据可视化库 |
| Matplotlib Gallery | https://matplotlib.org/stable/gallery/index.html | 图表示例库（强烈推荐） |
| openpyxl 官方文档 | https://openpyxl.readthedocs.io/ | Excel 操作库 |
| PyYAML 官方文档 | https://pyyaml.org/wiki/PyYAMLDocumentation | YAML 解析库 |

### 1.2 CAN 总线相关

| 项目 | 官方地址 | 说明 |
|------|---------|------|
| python-can | https://python-can.readthedocs.io/ | CAN 总线 Python 库，支持多种接口和文件格式 |
| cantools | https://cantools.readthedocs.io/ | CAN 工具集，DBC/KCD/LDF 等文件解析 |
| canmatrix | https://canmatrix.readthedocs.io/ | CAN 矩阵文件处理库 |
| Vector CANoe | https://www.vector.com/cn/zh/products/products-a-z/software/canoe/ | 汽车总线开发测试工具（行业标准） |
| Vector CANalyzer | https://www.vector.com/cn/zh/products/products-a-z/software/canalyzer/ | 总线分析工具 |

### 1.3 标准与规范

| 标准 | 说明 |
|------|------|
| ISO 11898 | 道路车辆 - 控制器局域网（CAN） |
| ISO 15765 | 道路车辆 - CAN 诊断协议（UDS 基础） |
| SAE J1939 | 商用车控制系统局域网 |
| DBC 文件格式规范 | Vector 官方定义的数据库文件格式 |

---

## 2. GitHub 开源项目

### 2.1 CAN 相关工具

| 项目 | Star | 地址 | 简介 |
|------|------|------|------|
| python-can | ⭐ 1.3k+ | https://github.com/hardbyte/python-can | CAN 总线 Python 开发库，功能全面，社区活跃 |
| cantools | ⭐ 700+ | https://github.com/cantools/cantools | CAN 工具集，支持 DBC/KCD/LDF 等多种格式 |
| canmatrix | ⭐ 300+ | https://github.com/ebroecker/canmatrix | CAN 矩阵文件处理，格式转换工具 |
| CANalyzat0r | ⭐ 500+ | https://github.com/schutzwerk/CANalyzat0r | 汽车安全测试的 CAN 分析工具 |
| CANtact | ⭐ 400+ | https://github.com/linklayer/cantact | 开源 CAN 接口硬件 + 软件 |
| SavvyCAN | ⭐ 1.1k+ | https://github.com/collin80/SavvyCAN | 跨平台 CAN 总线分析工具（C++/Qt） |
| can-viewer | ⭐ 100+ | https://github.com/danielsnider/can-viewer | 基于 Python 的 CAN 数据可视化工具 |

### 2.2 汽车电子相关

| 项目 | Star | 地址 | 简介 |
|------|------|------|------|
| UDSonCAN | ⭐ 200+ | - | UDS 诊断协议栈实现 |
| AutoSAR-Adaptive | - | - | AutoSAR 自适应平台相关 |
| OpenPilot | ⭐ 40k+ | https://github.com/commaai/openpilot | 开源自动驾驶辅助系统 |
| Apollo | ⭐ 25k+ | https://github.com/ApolloAuto/apollo | 百度阿波罗自动驾驶平台 |

### 2.3 测试工具参考

| 项目 | Star | 地址 | 简介 |
|------|------|------|------|
| pytest | ⭐ 11k+ | https://github.com/pytest-dev/pytest | Python 测试框架 |
| allure | ⭐ 3k+ | https://github.com/allure-framework/allure2 | 测试报告框架 |
| robotframework | ⭐ 3k+ | https://github.com/robotframework/robotframework | 自动化测试框架 |

### 2.4 参考学习的项目

这些项目是我在开发过程中重点参考的，代码质量较高，值得学习：

1. **python-can** - 代码结构清晰，模块化设计做得很好，接口抽象合理
2. **cantools** - DBC 解析的实现很完善，可以学习正则表达式的高级用法
3. **SavvyCAN** - 功能强大的 CAN 分析工具，学习 Qt GUI 开发的好例子

---

## 3. 学习教程

### 3.1 B站视频教程

| 教程名称 | UP主 | 适合阶段 | 备注 |
|---------|------|---------|------|
| Python 入门教程 | 黑马程序员 | 入门 | 讲得很细，适合零基础 |
| Python 数据分析 | 莫烦Python | 进阶 | NumPy / Pandas / Matplotlib |
| Matplotlib 绘图教程 | 莫烦Python | 进阶 | 可视化入门必看 |
| CAN总线入门教程 | 硬码农二牛哥 | 入门 | 讲 CAN 基础原理，通俗易懂 |
| CANoe 入门教程 | 车载测试联盟 | 入门 | CANoe 工具使用 |
| openpyxl 操作 Excel | 小杨老师 | 入门 | Excel 自动化 |

### 3.2 在线课程

| 平台 | 课程名称 | 说明 |
|------|---------|------|
| 慕课网 | Python 数据分析实战 | Pandas + Matplotlib |
| 网易云课堂 | CAN 总线技术精讲 | 硬件+协议+实战 |
| Coursera | Python for Everybody | Python 入门（英文） |

### 3.3 文字教程

| 网站/专栏 | 地址 | 说明 |
|----------|------|------|
| 菜鸟教程 Python | https://www.runoob.com/python/ | Python 基础语法速查 |
| 菜鸟教程 NumPy | https://www.runoob.com/numpy/ | NumPy 入门教程 |
| W3Cschool Python | https://www.w3cschool.cn/python/ | 交互式学习 |
| 廖雪峰 Python 教程 | https://www.liaoxuefeng.com/ | 经典入门教程 |
| Matplotlib 中文教程 | - | CSDN / 知乎上有很多 |

---

## 4. 推荐书籍

### 4.1 Python 基础

| 书名 | 作者 | 推荐指数 | 说明 |
|------|------|---------|------|
| 《Python编程：从入门到实践》 | Eric Matthes | ⭐⭐⭐⭐⭐ | 零基础入门首选，有实战项目 |
| 《流畅的Python》 | Luciano Ramalho | ⭐⭐⭐⭐ | 进阶必读，深入理解 Python |
| 《Python Cookbook》 | David Beazley | ⭐⭐⭐⭐ | 实用技巧大全 |

### 4.2 数据处理与分析

| 书名 | 作者 | 推荐指数 | 说明 |
|------|------|---------|------|
| 《利用Python进行数据分析》 | Wes McKinney | ⭐⭐⭐⭐⭐ | Pandas 作者亲著，经典中的经典 |
| 《Python数据科学手册》 | Jake VanderPlas | ⭐⭐⭐⭐ | NumPy + Pandas + Matplotlib + Scikit-learn |
| 《统计学习方法》 | 李航 | ⭐⭐⭐⭐ | 机器学习算法基础 |

### 4.3 可视化

| 书名 | 作者 | 推荐指数 | 说明 |
|------|------|---------|------|
| 《Python数据可视化之matplotlib实践》 | 屈希峰 | ⭐⭐⭐⭐ | 入门级，例子多 |
| 《Matplotlib 3.0 Cookbook》 | Srinivasa Rao | ⭐⭐⭐ | 食谱式，查用方便 |

### 4.4 CAN 总线与汽车电子

| 书名 | 作者 | 推荐指数 | 说明 |
|------|------|---------|------|
| 《汽车CAN总线系统原理、设计与应用》 | 饶运涛 | ⭐⭐⭐⭐⭐ | 国内 CAN 总线经典教材 |
| 《CAN总线原理与应用》 | 邬宽明 | ⭐⭐⭐⭐ | 理论性较强 |
| 《汽车电子学》 | 康拉德·赖夫 | ⭐⭐⭐⭐ | 德国经典教材，内容全面 |
| 《车载网络技术》 | 秦贵和 | ⭐⭐⭐ | 车载网络入门 |
| 《UDS协议入门与实战》 | - | ⭐⭐⭐ | 诊断协议入门 |

### 4.5 软件工程

| 书名 | 作者 | 推荐指数 | 说明 |
|------|------|---------|------|
| 《代码整洁之道》 | Robert C. Martin | ⭐⭐⭐⭐⭐ | 写出好代码的必读 |
| 《重构》 | Martin Fowler | ⭐⭐⭐⭐ | 改善既有代码的设计 |
| 《设计模式》 | GoF | ⭐⭐⭐⭐ | 经典设计模式 |

---

## 5. 技术博客与社区

### 5.1 中文社区

| 名称 | 地址 | 说明 |
|------|------|------|
| CSDN | https://www.csdn.net/ | 最大的中文技术社区，搜问题首选 |
| 知乎 | https://www.zhihu.com/ | 高质量问答，适合深入了解 |
| 掘金 | https://juejin.cn/ | 偏前端，但也有不少 Python 文章 |
| 简书 | https://www.jianshu.com/ | 个人博客平台 |
| 博客园 | https://www.cnblogs.com/ | 老牌技术博客 |
| B站 | https://www.bilibili.com/ | 视频教程首选 |

### 5.2 英文社区

| 名称 | 地址 | 说明 |
|------|------|------|
| Stack Overflow | https://stackoverflow.com/ | 编程问题问答，几乎所有问题都能找到答案 |
| GitHub | https://github.com/ | 最大的开源代码托管平台 |
| Medium | https://medium.com/ | 技术博客平台 |
| Dev.to | https://dev.to/ | 开发者社区 |
| Reddit r/programming | https://www.reddit.com/r/programming/ | 编程板块 |

### 5.3 值得关注的技术博主

**知乎：**
- 张汉东 - Rust / Python 深度文章
- invalid s - 嵌入式 / 汽车电子
- 汽车电子联盟 - 汽车电子行业资讯

**CSDN：**
- 杰想工作室 - CAN 总线相关
- 嵌入式与汽车电子 - 车载开发

**B站：**
- 硬码农二牛哥 - CAN 总线入门
- 莫烦Python - Python 数据科学
- 黑马程序员 - 系统教程

---

## 6. 工具软件

### 6.1 开发工具

| 工具 | 用途 | 推荐 |
|------|------|------|
| VS Code | 代码编辑器 | ⭐⭐⭐⭐⭐ |
| PyCharm | Python IDE | ⭐⭐⭐⭐⭐ |
| Git | 版本控制 | ⭐⭐⭐⭐⭐ |
| GitHub Desktop | Git 图形界面 | ⭐⭐⭐⭐ |
| TortoiseGit | Git 图形界面 | ⭐⭐⭐⭐ |

### 6.2 CAN 工具

| 工具 | 厂商 | 用途 | 价格 |
|------|------|------|------|
| CANoe | Vector | 总线开发测试（行业标准） | 贵（几万到几十万） |
| CANalyzer | Vector | 总线分析 | 较贵 |
| CANape | Vector | 标定测量 | 贵 |
| PCAN-View | PEAK | 简单的 CAN 查看工具 | 硬件较便宜 |
| BusMaster | - | 开源 CAN 工具 | 免费 |
| SavvyCAN | - | 开源跨平台 CAN 分析 | 免费 |
| CANdevStudio | - | 开源 CAN 开发工具 | 免费 |

### 6.3 其他工具

| 工具 | 用途 |
|------|------|
| Everything | Windows 文件快速搜索 |
| Notepad++ | 文本编辑器（大文件打开利器） |
| Beyond Compare | 文件对比工具 |
| Xmind | 思维导图 |
| Snipaste | 截图贴图工具 |
| Typora / Obsidian | Markdown 编辑器 |

---

## 写在后面

这些资料都是我在实习过程中真正看过、用过的，不是随便网上搜来凑数的。每个人的学习习惯不同，适合我的不一定适合你，建议多尝试、找到最适合自己的学习方式。

最重要的还是**多动手实践**，看十遍教程不如自己写一遍代码。遇到问题先自己查资料尝试解决，实在解决不了再去问人，这样成长才最快。

如果大家有其他好的学习资源推荐，欢迎补充～

---

*最后更新：2025-08-20*
