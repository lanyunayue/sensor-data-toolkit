"""
配置管理模块
支持 YAML 格式配置文件的加载与访问
作者：巫伟鑫
"""

import os
from typing import Any, Dict, Optional

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


class Config:
    """配置管理器

    支持属性式访问和字典式访问两种方式：
        config.section.key
        config["section"]["key"]
    """

    def __init__(self, config_dict: Dict[str, Any] = None):
        self._data = config_dict or {}

    @classmethod
    def from_yaml(cls, filepath: str) -> "Config":
        """从 YAML 文件加载配置"""
        if not HAS_YAML:
            raise ImportError("需要安装 PyYAML: pip install pyyaml")

        if not os.path.exists(filepath):
            raise FileNotFoundError(f"配置文件不存在: {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        return cls(data)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Config":
        """从字典创建配置"""
        return cls(data)

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项，支持点分隔的嵌套键"""
        keys = key.split(".")
        value = self._data

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        if isinstance(value, dict):
            return Config(value)
        return value

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return self._data

    def __getattr__(self, name: str) -> Any:
        """属性式访问"""
        if name.startswith("_"):
            return super().__getattr__(name)

        if name not in self._data:
            raise AttributeError(f"配置项不存在: {name}")

        value = self._data[name]
        if isinstance(value, dict):
            return Config(value)
        return value

    def __getitem__(self, key: str) -> Any:
        """字典式访问"""
        if key not in self._data:
            raise KeyError(f"配置项不存在: {key}")

        value = self._data[key]
        if isinstance(value, dict):
            return Config(value)
        return value

    def __contains__(self, key: str) -> bool:
        return key in self._data

    def __repr__(self) -> str:
        return f"Config({self._data})"
