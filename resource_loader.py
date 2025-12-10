"""
资源加载器基类
"""
import pygame
import os
import json
from pathlib import Path
from typing import Dict, Any, Optional, Union, List, Tuple
from dataclasses import dataclass
from enum import Enum


class ResourceType(Enum):
    """资源类型"""
    IMAGE = "image"
    SOUND = "sound"
    MUSIC = "music"
    FONT = "font"
    DATA = "data"
    ANIMATION = "animation"


@dataclass
class ResourceInfo:
    """资源信息"""
    key: str
    path: str
    type: ResourceType
    loaded: bool = False
    data: Any = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class ResourceLoader:
    """资源加载器基类"""
    
    def __init__(self, assets_base_path: Optional[str] = None):
        """初始化资源加载器"""
        # 确定资源根目录
        if assets_base_path:
            self.assets_base = Path(assets_base_path)
        else:
            # 从项目根目录开始查找assets文件夹
            current_dir = Path(__file__).parent
            project_root = current_dir.parent.parent  # game/core -> game -> 起源
            self.assets_base = project_root / "assets"
        
        # 确保资源目录存在
        if not self.assets_base.exists():
            print(f"警告: 资源目录不存在: {self.assets_base}")
            self.assets_base.mkdir(parents=True, exist_ok=True)
        
        print(f"资源基目录: {self.assets_base}")
        
        # 资源缓存
        self.resources: Dict[str, ResourceInfo] = {}
        
        # 加载配置文件
        self.load_config()
    
    def load_config(self) -> None:
        """加载资源配置文件"""
        config_path = self.assets_base / "config" / "resources.json"
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                self.load_from_config(config)
            except Exception as e:
                print(f"加载资源配置文件失败: {e}")
    
    def load_from_config(self, config: Dict[str, Any]) -> None:
        """从配置加载资源"""
        for resource_type, resources in config.items():
            try:
                type_enum = ResourceType(resource_type)
                for key, path in resources.items():
                    self.add_resource(key, path, type_enum)
            except ValueError:
                print(f"未知资源类型: {resource_type}")
    
    def add_resource(self, key: str, relative_path: str, 
                    resource_type: ResourceType,
                    metadata: Optional[Dict[str, Any]] = None) -> None:
        """添加资源到管理器"""
        full_path = str(self.assets_base / relative_path)
        self.resources[key] = ResourceInfo(
            key=key,
            path=full_path,
            type=resource_type,
            metadata=metadata or {}
        )
        print(f"添加资源: {key} -> {relative_path} ({resource_type.value})")
    
    def get_full_path(self, relative_path: str) -> str:
        """获取完整路径"""
        return str(self.assets_base / relative_path)
    
    def resource_exists(self, key: str) -> bool:
        """检查资源是否存在"""
        if key not in self.resources:
            return False
        
        info = self.resources[key]
        return Path(info.path).exists()
    
    def cleanup(self) -> None:
        """清理所有资源"""
        for info in self.resources.values():
            if info.loaded and info.data:
                # 根据类型进行清理
                if info.type == ResourceType.SOUND:
                    if isinstance(info.data, pygame.mixer.Sound):
                        info.data.stop()
                elif info.type == ResourceType.MUSIC:
                    pygame.mixer.music.stop()
        
        self.resources.clear()
        print("资源管理器已清理")