"""
CAN 信号提取模块
根据 DBC 文件定义从报文中提取物理信号值
作者：巫伟鑫
"""

import re
import struct
from typing import Dict, List, Optional, Tuple
from .can_reader import CANMessage


class DBCSignal:
    """DBC 信号定义"""

    def __init__(self, name: str, start_bit: int, bit_len: int,
                 is_little_endian: bool = True, is_signed: bool = False,
                 factor: float = 1.0, offset: float = 0.0,
                 min_val: float = 0.0, max_val: float = 0.0,
                 unit: str = ""):
        self.name = name
        self.start_bit = start_bit      # 起始位
        self.bit_len = bit_len          # 位长度
        self.is_little_endian = is_little_endian  # 字节序
        self.is_signed = is_signed      # 是否有符号
        self.factor = factor            # 系数
        self.offset = offset            # 偏移量
        self.min_val = min_val          # 最小值
        self.max_val = max_val          # 最大值
        self.unit = unit                # 单位

    def __repr__(self):
        return f"DBCSignal({self.name}, {self.start_bit}|{self.bit_len})"


class DBCMessage:
    """DBC 报文定义"""

    def __init__(self, msg_id: int, name: str, dlc: int, sender: str = ""):
        self.msg_id = msg_id
        self.name = name
        self.dlc = dlc
        self.sender = sender
        self.signals: Dict[str, DBCSignal] = {}

    def add_signal(self, signal: DBCSignal):
        self.signals[signal.name] = signal


class SignalExtractor:
    """信号提取器"""

    def __init__(self):
        self.messages: Dict[int, DBCMessage] = {}  # msg_id -> DBCMessage

    def load_dbc(self, dbc_path: str):
        """从 DBC 文件加载信号定义"""
        with open(dbc_path, "r", errors="ignore") as f:
            content = f.read()

        # 解析报文定义: BO_ 123 MessageName: 8 Sender
        msg_pattern = re.compile(
            r'^BO_\s+(\d+)\s+(\w+)\s*:\s*(\d+)\s+(\w*)',
            re.MULTILINE
        )

        # 解析信号定义: SG_ SignalName : StartBit|BitLen@ByteOrder+/- (Factor,Offset) [Min|Max] "Unit" Receiver
        sig_pattern = re.compile(
            r'^\s+SG_\s+(\w+)\s*:\s*(\d+)\|(\d+)@(\d)([+-])\s*\(([\d.eE+-]+),([\d.eE+-]+)\)\s*\[([\d.eE+-]+)\|([\d.eE+-]+)\]\s*"([^"]*)"\s+(\w+)',
            re.MULTILINE
        )

        current_msg_id = None

        lines = content.split("\n")
        for line in lines:
            msg_match = msg_pattern.match(line)
            if msg_match:
                msg_id = int(msg_match.group(1))
                msg_name = msg_match.group(2)
                dlc = int(msg_match.group(3))
                sender = msg_match.group(4)
                dbc_msg = DBCMessage(msg_id, msg_name, dlc, sender)
                self.messages[msg_id] = dbc_msg
                current_msg_id = msg_id
                continue

            sig_match = sig_pattern.match(line)
            if sig_match and current_msg_id is not None:
                sig_name = sig_match.group(1)
                start_bit = int(sig_match.group(2))
                bit_len = int(sig_match.group(3))
                byte_order = int(sig_match.group(4))  # 0=大端(Motorola), 1=小端(Intel)
                sign = sig_match.group(5)  # +=无符号, -=有符号
                factor = float(sig_match.group(6))
                offset = float(sig_match.group(7))
                min_val = float(sig_match.group(8))
                max_val = float(sig_match.group(9))
                unit = sig_match.group(10)

                signal = DBCSignal(
                    name=sig_name,
                    start_bit=start_bit,
                    bit_len=bit_len,
                    is_little_endian=(byte_order == 1),
                    is_signed=(sign == "-"),
                    factor=factor,
                    offset=offset,
                    min_val=min_val,
                    max_val=max_val,
                    unit=unit
                )
                self.messages[current_msg_id].add_signal(signal)

    def extract_signal(self, msg: CANMessage, signal_name: str) -> Optional[float]:
        """从 CAN 报文中提取指定信号的物理值"""
        if msg.msg_id not in self.messages:
            return None

        dbc_msg = self.messages[msg.msg_id]
        if signal_name not in dbc_msg.signals:
            return None

        sig = dbc_msg.signals[signal_name]
        raw_value = self._extract_raw_value(msg.data, sig)

        if raw_value is None:
            return None

        # 转换为物理值: physical = raw * factor + offset
        physical = raw_value * sig.factor + sig.offset
        return physical

    def _extract_raw_value(self, data: bytes, sig: DBCSignal) -> Optional[int]:
        """从数据字节中提取原始值"""
        if len(data) * 8 < sig.start_bit + sig.bit_len:
            return None

        # 转换为位串（大端位序）
        bit_str = ""
        for byte in data:
            bit_str += f"{byte:08b}"

        if sig.is_little_endian:
            # Intel 格式（小端）
            # 起始位是字节内最低位，需要特殊处理
            # 简化处理：按位提取
            value = 0
            for i in range(sig.bit_len):
                bit_pos = sig.start_bit + i
                if bit_pos < len(bit_str):
                    bit = int(bit_str[-(bit_pos + 1)])  # 从最低位开始
                    value |= (bit << i)
        else:
            # Motorola 格式（大端）
            value = 0
            for i in range(sig.bit_len):
                bit_pos = sig.start_bit + i
                if bit_pos < len(bit_str):
                    bit = int(bit_str[bit_pos])
                    value = (value << 1) | bit

        # 处理有符号
        if sig.is_signed:
            # 检查符号位
            sign_bit = 1 << (sig.bit_len - 1)
            if value & sign_bit:
                value = value - (1 << sig.bit_len)

        return value

    def extract_all_signals(self, msg: CANMessage) -> Dict[str, float]:
        """提取报文中的所有信号"""
        result = {}
        if msg.msg_id not in self.messages:
            return result

        dbc_msg = self.messages[msg.msg_id]
        for sig_name in dbc_msg.signals:
            val = self.extract_signal(msg, sig_name)
            if val is not None:
                result[sig_name] = val

        return result

    def get_signal_timeseries(self, messages: List[CANMessage],
                               signal_name: str) -> Tuple[List[float], List[float]]:
        """获取指定信号的时间序列"""
        timestamps = []
        values = []

        for msg in messages:
            val = self.extract_signal(msg, signal_name)
            if val is not None:
                timestamps.append(msg.timestamp)
                values.append(val)

        return timestamps, values
