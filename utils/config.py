"""
配置管理模块
============

本模块提供统一的配置管理功能，支持从 YAML 文件或字典加载配置，
并提供属性式和字典式两种访问方式，方便在代码中使用。

主要功能：
    - 从 YAML 文件加载配置
    - 从字典创建配置
    - 支持属性式访问（config.section.key）
    - 支持字典式访问（config["section"]["key"]）
    - 支持点分隔的嵌套键访问（config.get("section.key")）
    - 嵌套配置自动转换为 Config 对象

设计说明：
    使用 YAML 作为配置文件格式，可读性好，支持注释。
    Config 类封装了配置数据，提供多种访问方式，使用灵活。

作者：巫伟鑫
日期：2025-08-10
"""

import os
from typing import Any, Dict, Optional

# PyYAML 是可选依赖
try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


class Config:
    """配置管理器类

    封装配置数据，提供多种访问方式，支持嵌套配置。

    访问方式：
        1. 属性式访问：config.section.key
        2. 字典式访问：config["section"]["key"]
        3. get 方法：config.get("section.key", default_value)

    嵌套的字典会自动转换为 Config 对象，保持访问方式一致。

    使用示例：
        >>> config = Config.from_yaml("config.yaml")
        >>> # 属性式访问
        >>> print(config.can_parser.default_byte_order)
        'intel'
        >>> # 字典式访问
        >>> print(config["visualization"]["dpi"])
        150
        >>> # get 方法（带默认值）
        >>> print(config.get("report.output_format", "xlsx"))
        'xlsx'
    """

    def __init__(self, config_dict: Dict[str, Any] = None):
        """初始化配置对象

        Args:
            config_dict: 配置字典，默认为空字典
        """
        self._data = config_dict or {}  # 内部存储的配置数据

    @classmethod
    def from_yaml(cls, filepath: str) -> "Config":
        """从 YAML 文件加载配置

        读取指定的 YAML 配置文件并解析为 Config 对象。

        Args:
            filepath: YAML 配置文件路径

        Returns:
            Config 对象

        Raises:
            ImportError: 未安装 PyYAML 时抛出
            FileNotFoundError: 配置文件不存在时抛出

        示例：
            >>> config = Config.from_yaml("default_config.yaml")
            >>> print(config.visualization.dpi)
            150
        """
        if not HAS_YAML:
            raise ImportError("需要安装 PyYAML: pip install pyyaml")

        if not os.path.exists(filepath):
            raise FileNotFoundError(f"配置文件不存在: {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        return cls(data)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Config":
        """从字典创建配置对象

        Args:
            data: 配置字典

        Returns:
            Config 对象

        示例：
            >>> data = {"can_parser": {"default_byte_order": "intel"}}
            >>> config = Config.from_dict(data)
            >>> print(config.can_parser.default_byte_order)
            'intel'
        """
        return cls(data)

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项，支持点分隔的嵌套键

        可以通过 "section.subsection.key" 的方式访问深层配置。
        如果键不存在，返回默认值而不是抛出异常。

        Args:
            key: 配置键名，支持点分隔的嵌套键（如 "can_parser.default_byte_order"）
            default: 键不存在时返回的默认值

        Returns:
            配置值。如果值是字典，会自动包装为 Config 对象返回

        示例：
            >>> config.get("can_parser.default_byte_order")
            'intel'
            >>> config.get("nonexistent.key", "fallback")
            'fallback'
        """
        # 按点分隔拆分键名
        keys = key.split(".")
        value = self._data

        # 逐层查找
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default  # 任一层找不到就返回默认值

        # 如果值是字典，包装为 Config 对象，保持访问方式一致
        if isinstance(value, dict):
            return Config(value)
        return value

    def to_dict(self) -> Dict[str, Any]:
        """转换为原始字典

        Returns:
            配置数据的字典形式
        """
        return self._data

    def __getattr__(self, name: str) -> Any:
        """属性式访问配置

        实现 config.section.key 形式的访问。
        嵌套的字典会自动转换为 Config 对象。

        Args:
            name: 属性名（配置键名）

        Returns:
            配置值

        Raises:
            AttributeError: 配置项不存在时抛出

        注意：
            以下划线开头的属性名不会被拦截，会走正常的属性访问路径
        """
        # 内部属性不拦截（如 _data）
        if name.startswith("_"):
            return super().__getattr__(name)

        if name not in self._data:
            raise AttributeError(f"配置项不存在: {name}")

        value = self._data[name]
        # 字典自动包装为 Config 对象
        if isinstance(value, dict):
            return Config(value)
        return value

    def __getitem__(self, key: str) -> Any:
        """字典式访问配置

        实现 config["key"] 形式的访问。

        Args:
            key: 配置键名

        Returns:
            配置值

        Raises:
            KeyError: 配置项不存在时抛出
        """
        if key not in self._data:
            raise KeyError(f"配置项不存在: {key}")

        value = self._data[key]
        # 字典自动包装为 Config 对象
        if isinstance(value, dict):
            return Config(value)
        return value

    def __contains__(self, key: str) -> bool:
        """in 运算符支持

        检查配置中是否包含指定的键。

        Args:
            key: 配置键名

        Returns:
            True 表示存在，False 表示不存在

        示例：
            >>> "can_parser" in config
            True
            >>> "nonexistent" in config
            False
        """
        return key in self._data

    def __repr__(self) -> str:
        """返回配置的字符串表示

        Returns:
            格式化的配置信息
        """
        return f"Config({self._data})"
