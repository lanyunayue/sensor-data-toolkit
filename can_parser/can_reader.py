"""
CAN 数据读取模块
支持 ASC/CSV 格式的 CAN 数据文件解析
作者：巫伟鑫
"""

import re
import csv
from datetime import datetime
from typing import List, Dict, Tuple, Optional


class CANMessage:
    """CAN 报文数据结构"""

    def __init__(self, timestamp: float, channel: int, msg_id: int,
                 data: bytes, extended: bool = False):
        self.timestamp = timestamp  # 时间戳（秒）
        self.channel = channel      # 通道号
        self.msg_id = msg_id        # 报文 ID
        self.data = data            # 数据字节
        self.extended = extended    # 是否扩展帧

    def __repr__(self):
        data_hex = " ".join(f"{b:02X}" for b in self.data)
        return f"CANMessage(t={self.timestamp:.6f}, id=0x{self.msg_id:X}, data=[{data_hex}])"


class CANReader:
    """CAN 数据读取器"""

    def __init__(self, filepath: str):
        self.filepath = filepath
        self.messages: List[CANMessage] = []
        self._parse()

    def _parse(self):
        """解析文件，根据扩展名选择解析方式"""
        ext = self.filepath.lower().rsplit(".", 1)[-1] if "." in self.filepath else ""

        if ext == "asc":
            self._parse_asc()
        elif ext == "csv":
            self._parse_csv()
        else:
            # 尝试自动检测
            with open(self.filepath, "r", errors="ignore") as f:
                first_line = f.readline()
                if ";" in first_line and "0x" in first_line.lower():
                    self._parse_asc()
                else:
                    self._parse_csv()

    def _parse_asc(self):
        """解析 Vector ASC 格式文件"""
        # 正则表达式匹配 CAN 报文行
        # 格式: 时间戳 通道  报文ID  Rx/DLC  数据字节
        pattern = re.compile(
            r'^\s*([\d.]+)\s+(\d+)\s+([\dA-Fa-f]+)\s+(?:Rx|Tx)\s+(\d+)\s+((?:[\dA-Fa-f]{2}\s*)+)',
            re.IGNORECASE
        )

        with open(self.filepath, "r", errors="ignore") as f:
            for line in f:
                m = pattern.match(line)
                if m:
                    timestamp = float(m.group(1))
                    channel = int(m.group(2))
                    msg_id = int(m.group(3), 16)
                    dlc = int(m.group(4))
                    data_str = m.group(5).strip()
                    data_bytes = bytes(int(b, 16) for b in data_str.split())

                    msg = CANMessage(
                        timestamp=timestamp,
                        channel=channel,
                        msg_id=msg_id,
                        data=data_bytes[:dlc]
                    )
                    self.messages.append(msg)

    def _parse_csv(self):
        """解析 CSV 格式 CAN 数据文件"""
        with open(self.filepath, "r", newline="", errors="ignore") as f:
            reader = csv.reader(f)
            header = next(reader, None)  # 跳过表头

            # 尝试确定各列索引
            ts_idx = 0
            id_idx = 1
            data_idx = 2

            for row in reader:
                if len(row) < 3:
                    continue

                try:
                    timestamp = float(row[ts_idx])
                    msg_id_str = row[id_idx].strip()
                    if msg_id_str.startswith("0x") or msg_id_str.startswith("0X"):
                        msg_id = int(msg_id_str, 16)
                    else:
                        msg_id = int(msg_id_str)

                    # 解析数据字节
                    data_part = row[data_idx].strip()
                    if " " in data_part:
                        data_bytes = bytes(int(b, 16) for b in data_part.split())
                    else:
                        # 连续十六进制字符串
                        data_bytes = bytes.fromhex(data_part)

                    msg = CANMessage(
                        timestamp=timestamp,
                        channel=0,
                        msg_id=msg_id,
                        data=data_bytes
                    )
                    self.messages.append(msg)
                except (ValueError, IndexError):
                    continue

    def get_messages_by_id(self, msg_id: int) -> List[CANMessage]:
        """按 ID 筛选报文"""
        return [m for m in self.messages if m.msg_id == msg_id]

    def get_unique_ids(self) -> List[int]:
        """获取所有唯一的报文 ID"""
        return sorted(set(m.msg_id for m in self.messages))

    def get_time_range(self) -> Tuple[float, float]:
        """获取时间范围"""
        if not self.messages:
            return (0.0, 0.0)
        return (self.messages[0].timestamp, self.messages[-1].timestamp)

    def __len__(self):
        return len(self.messages)

    def __iter__(self):
        return iter(self.messages)
