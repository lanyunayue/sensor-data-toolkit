"""
CAN 信号提取模块
================

本模块负责根据 DBC（数据库 CAN）文件定义，从 CAN 报文中提取物理信号值。
支持 DBC 文件的解析加载，以及信号的原始值提取和物理值转换。

主要功能：
    - DBC 文件解析与加载（支持报文定义、信号定义）
    - 信号原始值提取（支持 Intel/Motorola 字节序）
    - 物理值转换（系数 + 偏移量）
    - 有符号/无符号信号处理
    - 批量信号提取与时间序列生成

DBC 基础知识：
    DBC 是 Vector 定义的 CAN 数据库文件格式，描述了 CAN 总线上的报文和信号定义。
    每个报文（Message）包含多个信号（Signal），每个信号有自己的：
    - 起始位（start_bit）：信号在数据场中的起始位置
    - 位长度（bit_len）：信号占用的位数
    - 字节序（byte_order）：Intel（小端）或 Motorola（大端）
    - 系数（factor）和偏移量（offset）：物理值 = 原始值 * 系数 + 偏移量
    - 单位（unit）：物理值的单位
    - 取值范围（min/max）

作者：巫伟鑫
日期：2025-06-25
"""

import re
import struct
from typing import Dict, List, Optional, Tuple
from .can_reader import CANMessage


class DBCSignal:
    """DBC 信号定义类

    描述一个 CAN 信号的完整定义，包括位位置、字节序、系数、偏移量等参数。
    对应 DBC 文件中的 SG_ 行。

    属性：
        name: 信号名称
        start_bit: 起始位（0~63，具体编号方式取决于字节序）
        bit_len: 位长度（1~64 位）
        is_little_endian: 是否小端（True=Intel格式，False=Motorola格式）
        is_signed: 是否有符号（True=有符号，False=无符号）
        factor: 系数（物理值计算用）
        offset: 偏移量（物理值计算用）
        min_val: 最小值
        max_val: 最大值
        unit: 单位（如 "km/h", "°C" 等）

    物理值计算公式：
        physical_value = raw_value * factor + offset
    """

    def __init__(self, name: str, start_bit: int, bit_len: int,
                 is_little_endian: bool = True, is_signed: bool = False,
                 factor: float = 1.0, offset: float = 0.0,
                 min_val: float = 0.0, max_val: float = 0.0,
                 unit: str = ""):
        """初始化 DBC 信号定义

        Args:
            name: 信号名称
            start_bit: 起始位
            bit_len: 位长度
            is_little_endian: 是否小端（Intel 格式），默认 True
            is_signed: 是否有符号，默认 False（无符号）
            factor: 系数，默认 1.0
            offset: 偏移量，默认 0.0
            min_val: 最小值，默认 0.0
            max_val: 最大值，默认 0.0
            unit: 单位，默认空字符串
        """
        self.name = name                        # 信号名称
        self.start_bit = start_bit              # 起始位（在数据场中的位置）
        self.bit_len = bit_len                  # 位长度（信号占用多少位）
        self.is_little_endian = is_little_endian  # 字节序：True=小端(Intel), False=大端(Motorola)
        self.is_signed = is_signed              # 是否有符号：True=有符号, False=无符号
        self.factor = factor                    # 系数 factor
        self.offset = offset                    # 偏移量 offset
        self.min_val = min_val                  # 最小值
        self.max_val = max_val                  # 最大值
        self.unit = unit                        # 单位

    def __repr__(self) -> str:
        """返回信号的字符串表示

        Returns:
            格式化的信号信息，包含名称、起始位、位长度
        """
        return f"DBCSignal({self.name}, {self.start_bit}|{self.bit_len})"


class DBCMessage:
    """DBC 报文定义类

    描述一个 CAN 报文的完整定义，包含报文 ID、名称、DLC、发送节点和信号列表。
    对应 DBC 文件中的 BO_ 行及其下属的 SG_ 行。

    属性：
        msg_id: 报文 ID（整数）
        name: 报文名称
        dlc: 数据长度码（Data Length Code），即数据场字节数
        sender: 发送节点名称
        signals: 信号字典 {信号名: DBCSignal对象}

    示例：
        >>> msg = DBCMessage(msg_id=0x123, name="EngineData", dlc=8, sender="ECU")
        >>> msg.add_signal(signal)
        >>> print(len(msg.signals))
        3
    """

    def __init__(self, msg_id: int, name: str, dlc: int, sender: str = ""):
        """初始化 DBC 报文定义

        Args:
            msg_id: 报文 ID（整数）
            name: 报文名称
            dlc: 数据长度码（字节数）
            sender: 发送节点名称，默认为空
        """
        self.msg_id = msg_id        # 报文 ID
        self.name = name            # 报文名称
        self.dlc = dlc              # 数据长度码（字节数）
        self.sender = sender        # 发送节点
        self.signals: Dict[str, DBCSignal] = {}  # 信号字典，键为信号名

    def add_signal(self, signal: DBCSignal) -> None:
        """向报文中添加一个信号

        Args:
            signal: 要添加的 DBCSignal 对象
        """
        self.signals[signal.name] = signal


class SignalExtractor:
    """信号提取器类

    根据 DBC 文件定义，从 CAN 报文中提取信号的物理值。

    主要功能：
        1. 加载 DBC 文件，解析报文和信号定义
        2. 从单条报文中提取指定信号的值
        3. 从单条报文中提取所有信号的值
        4. 从报文列表中提取某个信号的时间序列

    使用示例：
        >>> extractor = SignalExtractor()
        >>> extractor.load_dbc("demo.dbc")
        >>> value = extractor.extract_signal(msg, "VehicleSpeed")
        >>> print(f"车速: {value} km/h")
    """

    def __init__(self):
        """初始化信号提取器

        创建一个空的信号提取器，需要调用 load_dbc() 加载 DBC 文件后才能使用。
        """
        self.messages: Dict[int, DBCMessage] = {}  # 报文字典：msg_id -> DBCMessage

    def load_dbc(self, dbc_path: str) -> None:
        """从 DBC 文件加载信号定义

        解析 DBC 文件，提取报文定义（BO_）和信号定义（SG_），
        存储到 self.messages 字典中。

        目前支持的 DBC 语法：
            - BO_ 报文定义行
            - SG_ 信号定义行（基本格式）

        暂不支持：
            - VAL_ 值表（枚举值）
            - BU_ 节点定义
            - BA_ 属性定义
            - 注释和其他高级特性

        Args:
            dbc_path: DBC 文件路径

        Raises:
            FileNotFoundError: DBC 文件不存在时抛出

        示例：
            >>> extractor = SignalExtractor()
            >>> extractor.load_dbc("vehicle.dbc")
            >>> print(f"加载了 {len(extractor.messages)} 个报文定义")
        """
        with open(dbc_path, "r", errors="ignore") as f:
            content = f.read()

        # 正则表达式：匹配报文定义行 BO_
        # 格式: BO_ 123 MessageName: 8 Sender
        # 分组: ID, 名称, DLC, 发送节点
        msg_pattern = re.compile(
            r'^BO_\s+(\d+)\s+(\w+)\s*:\s*(\d+)\s+(\w*)',
            re.MULTILINE
        )

        # 正则表达式：匹配信号定义行 SG_
        # 格式: SG_ SignalName : StartBit|BitLen@ByteOrder+/- (Factor,Offset) [Min|Max] "Unit" Receiver
        # 分组: 信号名, 起始位, 位长, 字节序, 符号, 系数, 偏移量, 最小值, 最大值, 单位, 接收节点
        # 字节序: 0=Motorola(大端), 1=Intel(小端)
        # 符号: +=无符号, -=有符号
        sig_pattern = re.compile(
            r'^\s+SG_\s+(\w+)\s*:\s*(\d+)\|(\d+)@(\d)([+-])\s*\(([\d.eE+-]+),([\d.eE+-]+)\)\s*\[([\d.eE+-]+)\|([\d.eE+-]+)\]\s*"([^"]*)"\s+(\w+)',
            re.MULTILINE
        )

        current_msg_id = None  # 当前正在解析的报文 ID

        lines = content.split("\n")
        for line in lines:
            # 尝试匹配报文定义行
            msg_match = msg_pattern.match(line)
            if msg_match:
                msg_id = int(msg_match.group(1))     # 报文 ID
                msg_name = msg_match.group(2)        # 报文名称
                dlc = int(msg_match.group(3))        # DLC
                sender = msg_match.group(4)          # 发送节点
                dbc_msg = DBCMessage(msg_id, msg_name, dlc, sender)
                self.messages[msg_id] = dbc_msg
                current_msg_id = msg_id
                continue

            # 尝试匹配信号定义行（必须在当前报文上下文内）
            sig_match = sig_pattern.match(line)
            if sig_match and current_msg_id is not None:
                sig_name = sig_match.group(1)          # 信号名称
                start_bit = int(sig_match.group(2))    # 起始位
                bit_len = int(sig_match.group(3))      # 位长度
                byte_order = int(sig_match.group(4))   # 字节序：0=大端(Motorola), 1=小端(Intel)
                sign = sig_match.group(5)              # 符号：+=无符号, -=有符号
                factor = float(sig_match.group(6))     # 系数
                offset = float(sig_match.group(7))     # 偏移量
                min_val = float(sig_match.group(8))    # 最小值
                max_val = float(sig_match.group(9))    # 最大值
                unit = sig_match.group(10)             # 单位

                # 构造信号对象并添加到报文中
                signal = DBCSignal(
                    name=sig_name,
                    start_bit=start_bit,
                    bit_len=bit_len,
                    is_little_endian=(byte_order == 1),  # 1=小端(Intel)
                    is_signed=(sign == "-"),              # -=有符号
                    factor=factor,
                    offset=offset,
                    min_val=min_val,
                    max_val=max_val,
                    unit=unit
                )
                self.messages[current_msg_id].add_signal(signal)

    def extract_signal(self, msg: CANMessage, signal_name: str) -> Optional[float]:
        """从 CAN 报文中提取指定信号的物理值

        提取过程：
            1. 根据报文 ID 查找对应的 DBC 报文定义
            2. 在报文定义中查找指定信号
            3. 从数据字节中提取信号的原始值（整数）
            4. 将原始值转换为物理值（乘以系数加偏移量）

        Args:
            msg: CANMessage 对象，要解析的 CAN 报文
            signal_name: 要提取的信号名称

        Returns:
            信号的物理值（float），如果找不到信号或解析失败返回 None

        示例：
            >>> extractor = SignalExtractor()
            >>> extractor.load_dbc("demo.dbc")
            >>> speed = extractor.extract_signal(msg, "VehicleSpeed")
            >>> if speed is not None:
            ...     print(f"车速: {speed} km/h")
        """
        # 检查报文 ID 是否在 DBC 定义中
        if msg.msg_id not in self.messages:
            return None

        dbc_msg = self.messages[msg.msg_id]
        # 检查信号名是否存在
        if signal_name not in dbc_msg.signals:
            return None

        sig = dbc_msg.signals[signal_name]
        # 提取原始值（整数）
        raw_value = self._extract_raw_value(msg.data, sig)

        if raw_value is None:
            return None

        # 转换为物理值: physical = raw * factor + offset
        # 这是 DBC 标准的物理值计算公式
        physical = raw_value * sig.factor + sig.offset
        return physical

    def _extract_raw_value(self, data: bytes, sig: DBCSignal) -> Optional[int]:
        """从数据字节中提取信号的原始值（整数）

        这是信号提取的核心算法，需要处理：
            1. 数据长度检查（信号是否超出数据场范围）
            2. 字节序处理（Intel 小端 / Motorola 大端）
            3. 位提取
            4. 有符号数处理（符号扩展）

        注意：
            这是本模块最容易出错的地方，字节序和位序的概念很容易搞混。
            Intel 格式（小端）：起始位是最低位，位编号从字节 0 的最低位开始
            Motorola 格式（大端）：起始位是最高位，位编号从字节 0 的最高位开始

        Args:
            data: 报文数据字节（bytes）
            sig: DBCSignal 对象，信号定义

        Returns:
            信号的原始整数值，数据不足时返回 None
        """
        # 检查数据长度是否足够
        if len(data) * 8 < sig.start_bit + sig.bit_len:
            return None

        # 将数据字节转换为二进制位字符串（大端位序，从左到右是高位到低位）
        # 例如 b'\x12\x34' -> '0001001000110100'
        bit_str = ""
        for byte in data:
            bit_str += f"{byte:08b}"

        if sig.is_little_endian:
            # ============================================================
            # Intel 格式（小端 / 低字节在前）
            # ============================================================
            # 位编号方式：从字节 0 的最低位开始，bit 0 是字节 0 的 bit 0
            # 位的排列：字节 0 的 bit 0 是整个数据的第 0 位
            #
            # 示例：一个 12 位的信号，起始位 4，Intel 格式
            # 字节 0 (bits 7-0):  [bit7 bit6 bit5 bit4 | bit3 bit2 bit1 bit0]
            #                                        ^起始位 (bit4)
            # 信号占用：字节 0 的 bit4~bit7（4位） + 字节 1 的 bit0~bit7（8位）= 12位
            #
            # 简化处理方式：从最低位开始逐位提取
            # ============================================================
            value = 0
            for i in range(sig.bit_len):
                # 计算当前位在位串中的位置
                # 小端模式下，bit_pos 位置的位是从最低位开始数的第 bit_pos 位
                # 所以在位串（大端表示）中，需要从右边（低位）往左数
                bit_pos = sig.start_bit + i
                if bit_pos < len(bit_str):
                    # 从位串的右边数第 (bit_pos + 1) 位
                    bit = int(bit_str[-(bit_pos + 1)])
                    value |= (bit << i)
        else:
            # ============================================================
            # Motorola 格式（大端 / 高字节在前）
            # ============================================================
            # 位编号方式：从字节 0 的最高位开始，bit 0 是字节 0 的 bit 7
            # 信号的起始位是最高位，后续位依次向低位排列
            #
            # 示例：一个 12 位的信号，起始位 4，Motorola 格式
            # 字节 0 (bits 7-0):  [bit7 bit6 bit5 bit4 | bit3 bit2 bit1 bit0]
            #                            ^起始位 (bit4 = 位置4)
            # 信号占用：字节 0 的 bit4~bit7（4位） + 字节 1 的 bit0~bit7（8位）= 12位
            # 但排列顺序是：字节0的高4位在前，字节1的8位在后
            #
            # 注意：Motorola 格式的位序比较复杂，不同工具的定义可能有差异
            # 这里采用的是 CANoe 中的标准定义方式
            # ============================================================
            value = 0
            for i in range(sig.bit_len):
                bit_pos = sig.start_bit + i
                if bit_pos < len(bit_str):
                    # 大端模式下，直接从左（高位）往右读
                    bit = int(bit_str[bit_pos])
                    value = (value << 1) | bit

        # 处理有符号数（符号扩展）
        if sig.is_signed:
            # 检查最高位（符号位）是否为 1
            sign_bit = 1 << (sig.bit_len - 1)
            if value & sign_bit:
                # 符号位为 1，是负数，需要进行符号扩展
                # 将 value 转换为对应的负数值
                value = value - (1 << sig.bit_len)

        return value

    def extract_all_signals(self, msg: CANMessage) -> Dict[str, float]:
        """提取报文中的所有信号值

        一次性提取一条报文中定义的所有信号，返回信号名到物理值的字典。
        比逐个调用 extract_signal() 效率更高。

        Args:
            msg: CANMessage 对象

        Returns:
            信号字典 {信号名: 物理值}，只包含解析成功的信号

        示例：
            >>> extractor = SignalExtractor()
            >>> extractor.load_dbc("demo.dbc")
            >>> signals = extractor.extract_all_signals(msg)
            >>> for name, val in signals.items():
            ...     print(f"{name}: {val}")
        """
        result = {}
        # 检查报文 ID 是否在定义中
        if msg.msg_id not in self.messages:
            return result

        dbc_msg = self.messages[msg.msg_id]
        # 遍历所有信号，逐个提取
        for sig_name in dbc_msg.signals:
            val = self.extract_signal(msg, sig_name)
            if val is not None:
                result[sig_name] = val

        return result

    def get_signal_timeseries(self, messages: List[CANMessage],
                               signal_name: str) -> Tuple[List[float], List[float]]:
        """获取指定信号的时间序列数据

        从一组报文中提取某个信号的所有值，返回时间戳列表和对应的值列表。
        用于绘图、统计分析等场景。

        Args:
            messages: CANMessage 对象列表
            signal_name: 要提取的信号名称

        Returns:
            (时间戳列表, 信号值列表) 元组，两个列表长度相同

        示例：
            >>> timestamps, values = extractor.get_signal_timeseries(
            ...     reader.messages, "VehicleSpeed")
            >>> print(f"共 {len(values)} 个数据点")
            >>> print(f"最大值: {max(values)}")
        """
        timestamps = []  # 时间戳列表
        values = []      # 信号值列表

        for msg in messages:
            val = self.extract_signal(msg, signal_name)
            if val is not None:
                timestamps.append(msg.timestamp)
                values.append(val)

        return timestamps, values
