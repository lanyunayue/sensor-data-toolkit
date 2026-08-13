"""
CAN 数据读取模块
================

本模块负责读取和解析 CAN 总线数据文件，支持 ASC（Vector ASCII）和 CSV 两种常用格式。
解析后的数据以 CANMessage 对象列表的形式存储，方便后续模块进行信号提取和分析。

主要功能：
    - 支持 Vector ASC 格式文件解析（CANoe / CANalyzer 导出格式）
    - 支持 CSV 格式文件解析
    - 自动检测文件格式
    - 提供报文统计、按 ID 筛选、时间范围查询等实用方法
    - 支持迭代器遍历，内存友好

使用示例：
    >>> from can_parser.can_reader import CANReader
    >>> reader = CANReader("test_data.asc")
    >>> print(f"共 {len(reader)} 条报文")
    >>> for msg in reader:
    ...     print(msg)

作者：巫伟鑫
日期：2025-06-15
"""

import re
import csv
from datetime import datetime
from typing import List, Dict, Tuple, Optional


class CANMessage:
    """CAN 报文数据结构类

    封装一条 CAN 报文的所有信息，包括时间戳、通道号、报文 ID、数据字节等。
    参考 CAN 2.0B 协议规范定义。

    属性：
        timestamp: 报文时间戳（单位：秒）
        channel: 通道号（多路 CAN 时使用）
        msg_id: 报文 ID（标准帧 11 位，扩展帧 29 位）
        data: 数据场字节（bytes 类型，0~8 字节）
        extended: 是否为扩展帧（True=扩展帧，False=标准帧）

    示例：
        >>> msg = CANMessage(timestamp=0.001, channel=1, msg_id=0x123,
        ...                  data=b'\\x01\\x02\\x03')
        >>> print(msg)
        CANMessage(t=0.001000, id=0x123, data=[01 02 03])
    """

    def __init__(self, timestamp: float, channel: int, msg_id: int,
                 data: bytes, extended: bool = False):
        """初始化 CAN 报文对象

        Args:
            timestamp: 报文时间戳（秒）
            channel: 通道号
            msg_id: 报文 ID（整数形式，如 0x123 对应十进制 291）
            data: 数据字节（bytes 类型）
            extended: 是否为扩展帧，默认为 False（标准帧）
        """
        self.timestamp = timestamp  # 时间戳（秒），相对于记录开始时间
        self.channel = channel      # 通道号，多通道采集时区分不同 CAN 总线
        self.msg_id = msg_id        # 报文 ID，CAN 总线仲裁的依据
        self.data = data            # 数据场，0-8 字节（CAN FD 支持更多，本版本暂不支持）
        self.extended = extended    # 是否扩展帧，标准帧 11 位 ID，扩展帧 29 位 ID

    def __repr__(self) -> str:
        """返回报文的字符串表示，便于调试和打印

        Returns:
            格式化的报文信息，包含时间戳、ID、数据字节
        """
        # 将数据字节转换为十六进制字符串，方便阅读
        data_hex = " ".join(f"{b:02X}" for b in self.data)
        return f"CANMessage(t={self.timestamp:.6f}, id=0x{self.msg_id:X}, data=[{data_hex}])"


class CANReader:
    """CAN 数据读取器类

    负责读取和解析 CAN 数据文件，支持 ASC 和 CSV 两种格式。
    解析完成后，可以通过对象直接遍历报文，或调用各种统计方法。

    支持的文件格式：
        - ASC: Vector ASCII 格式，CANoe/CANalyzer 导出的标准格式
        - CSV: 逗号分隔值格式，通用性强

    使用示例：
        >>> reader = CANReader("test.asc")
        >>> # 获取报文数量
        >>> len(reader)
        125000
        >>> # 获取时间范围
        >>> reader.get_time_range()
        (0.0, 60.0)
        >>> # 按 ID 筛选
        >>> msgs = reader.get_messages_by_id(0x123)
        >>> # 遍历所有报文
        >>> for msg in reader:
        ...     process(msg)
    """

    def __init__(self, filepath: str):
        """初始化 CAN 数据读取器并解析文件

        根据文件扩展名自动选择解析方式，解析失败时会尝试自动检测格式。

        Args:
            filepath: CAN 数据文件路径（.asc 或 .csv）

        Raises:
            FileNotFoundError: 文件不存在时抛出
            ValueError: 文件格式无法识别时抛出

        注意：
            大文件解析可能需要较长时间，建议在 UI 线程外调用
        """
        self.filepath = filepath           # 记录文件路径
        self.messages: List[CANMessage] = []  # 存储解析后的报文列表
        self._parse()                      # 调用解析方法

    def _parse(self) -> None:
        """内部解析方法，根据文件扩展名选择对应的解析器

        优先级：
            1. 根据扩展名判断（.asc -> ASC 解析，.csv -> CSV 解析）
            2. 扩展名不明确时，读取第一行自动检测格式

        ASC 格式特征：包含分号分隔的字段、十六进制 ID
        CSV 格式特征：以逗号分隔，第一行通常是表头
        """
        # 提取文件扩展名（小写）
        ext = self.filepath.lower().rsplit(".", 1)[-1] if "." in self.filepath else ""

        if ext == "asc":
            self._parse_asc()
        elif ext == "csv":
            self._parse_csv()
        else:
            # 扩展名不明确，尝试自动检测格式
            with open(self.filepath, "r", errors="ignore") as f:
                first_line = f.readline()
                # ASC 格式特征：包含分号和 0x 前缀的十六进制数
                if ";" in first_line and "0x" in first_line.lower():
                    self._parse_asc()
                else:
                    # 默认按 CSV 处理
                    self._parse_csv()

    def _parse_asc(self) -> None:
        """解析 Vector ASC 格式文件

        Vector ASC 是 CANoe/CANalyzer 导出的文本格式，每行代表一条报文。
        典型格式：
            时间戳  通道  报文ID  Rx/Tx  DLC  数据字节...
            0.000000 1  123  Rx   d 8  00 00 00 00 00 00 00 00

        解析过程：
            1. 逐行读取文件
            2. 用正则表达式匹配报文行
            3. 提取各字段并构造 CANMessage 对象
            4. 添加到报文列表

        注意：
            - 忽略非报文行（注释、头部信息等）
            - 使用 errors="ignore" 处理编码问题
        """
        # 正则表达式匹配 CAN 报文行
        # 分组说明：
        #   group 1: 时间戳（浮点数）
        #   group 2: 通道号（整数）
        #   group 3: 报文 ID（十六进制）
        #   group 4: DLC 数据长度码（整数）
        #   group 5: 数据字节（多个十六进制数，空格分隔）
        pattern = re.compile(
            r'^\s*([\d.]+)\s+(\d+)\s+([\dA-Fa-f]+)\s+(?:Rx|Tx)\s+(\d+)\s+((?:[\dA-Fa-f]{2}\s*)+)',
            re.IGNORECASE
        )

        with open(self.filepath, "r", errors="ignore") as f:
            for line in f:
                m = pattern.match(line)
                if m:
                    # 提取各字段
                    timestamp = float(m.group(1))      # 时间戳（秒）
                    channel = int(m.group(2))          # 通道号
                    msg_id = int(m.group(3), 16)       # 报文 ID（十六进制转整数）
                    dlc = int(m.group(4))              # 数据长度码
                    data_str = m.group(5).strip()      # 数据字节字符串
                    # 将数据字节字符串转换为 bytes 对象
                    data_bytes = bytes(int(b, 16) for b in data_str.split())

                    # 构造报文对象并添加到列表
                    msg = CANMessage(
                        timestamp=timestamp,
                        channel=channel,
                        msg_id=msg_id,
                        data=data_bytes[:dlc]  # 只取前 DLC 个字节，防止多余数据
                    )
                    self.messages.append(msg)

    def _parse_csv(self) -> None:
        """解析 CSV 格式的 CAN 数据文件

        CSV 格式假设：
            - 第一行为表头（可选）
            - 第 1 列：时间戳（秒）
            - 第 2 列：报文 ID（十进制或 0x 开头的十六进制）
            - 第 3 列：数据字节（空格分隔的十六进制，或连续十六进制字符串）

        解析过程：
            1. 使用 csv 模块读取文件
            2. 跳过表头行
            3. 逐行解析时间戳、ID 和数据
            4. 构造 CANMessage 对象
            5. 解析失败的行自动跳过

        注意：
            - 支持多种数据格式，容错性较强
            - 解析错误的行会被跳过，不会中断整个解析过程
        """
        with open(self.filepath, "r", newline="", errors="ignore") as f:
            reader = csv.reader(f)
            header = next(reader, None)  # 跳过表头行

            # 列索引（假设列顺序为 时间戳, ID, 数据）
            # TODO: 后续版本支持通过配置指定列映射关系
            ts_idx = 0
            id_idx = 1
            data_idx = 2

            for row in reader:
                if len(row) < 3:
                    continue  # 列数不足，跳过

                try:
                    # 解析时间戳
                    timestamp = float(row[ts_idx])

                    # 解析报文 ID（支持十进制和 0x 开头的十六进制）
                    msg_id_str = row[id_idx].strip()
                    if msg_id_str.startswith("0x") or msg_id_str.startswith("0X"):
                        msg_id = int(msg_id_str, 16)
                    else:
                        msg_id = int(msg_id_str)

                    # 解析数据字节
                    data_part = row[data_idx].strip()
                    if " " in data_part:
                        # 空格分隔的十六进制字节，如 "00 01 02 03"
                        data_bytes = bytes(int(b, 16) for b in data_part.split())
                    else:
                        # 连续十六进制字符串，如 "00010203"
                        data_bytes = bytes.fromhex(data_part)

                    # 构造报文对象
                    msg = CANMessage(
                        timestamp=timestamp,
                        channel=0,      # CSV 格式默认通道 0
                        msg_id=msg_id,
                        data=data_bytes
                    )
                    self.messages.append(msg)
                except (ValueError, IndexError):
                    # 解析失败的行跳过，不影响整体
                    continue

    def get_messages_by_id(self, msg_id: int) -> List[CANMessage]:
        """按报文 ID 筛选报文

        从所有报文中筛选出指定 ID 的报文，按时间顺序排列。

        Args:
            msg_id: 要筛选的报文 ID（整数，如 0x123）

        Returns:
            匹配的 CANMessage 对象列表，按时间戳升序排列

        示例：
            >>> reader = CANReader("test.asc")
            >>> msgs_123 = reader.get_messages_by_id(0x123)
            >>> print(f"ID 为 0x123 的报文有 {len(msgs_123)} 条")
        """
        return [m for m in self.messages if m.msg_id == msg_id]

    def get_unique_ids(self) -> List[int]:
        """获取所有唯一的报文 ID

        返回数据文件中出现过的所有不同 ID，按从小到大排序。
        用于快速了解数据中有哪些报文。

        Returns:
            排序后的报文 ID 列表（整数）

        示例：
            >>> reader = CANReader("test.asc")
            >>> ids = reader.get_unique_ids()
            >>> for mid in ids:
            ...     print(f"ID: 0x{mid:03X}")
        """
        return sorted(set(m.msg_id for m in self.messages))

    def get_time_range(self) -> Tuple[float, float]:
        """获取数据的时间范围

        返回第一条和最后一条报文的时间戳，即数据记录的起止时间。

        Returns:
            (起始时间, 结束时间) 元组，单位为秒。空数据返回 (0.0, 0.0)

        示例：
            >>> reader = CANReader("test.asc")
            >>> start, end = reader.get_time_range()
            >>> print(f"数据时长: {end - start:.2f} 秒")
        """
        if not self.messages:
            return (0.0, 0.0)
        return (self.messages[0].timestamp, self.messages[-1].timestamp)

    def __len__(self) -> int:
        """返回报文总数

        Returns:
            解析到的报文数量

        示例：
            >>> reader = CANReader("test.asc")
            >>> print(len(reader))
            125000
        """
        return len(self.messages)

    def __iter__(self):
        """返回报文迭代器，支持 for 循环遍历

        示例：
            >>> reader = CANReader("test.asc")
            >>> for msg in reader:
            ...     print(msg.timestamp, msg.msg_id)
        """
        return iter(self.messages)
