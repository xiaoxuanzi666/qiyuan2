"""
统一资源管理器
整合图片、音频、字体等所有资源管理
"""
import pygame
from typing import Dict, Any, Optional, Tuple, List
from pathlib import Path

from .image_manager import ImageManager
from .audio_manager import AudioManager
from .font_manager import FontManager
from .game_settings import GameSettings


class ResourceManager:
    """统一资源管理器"""
    
    def __init__(self, assets_base_path: Optional[str] = None):
        """初始化资源管理器"""
        print("初始化统一资源管理器...")
        
        # 初始化各子管理器
        self.image_manager = ImageManager(assets_base_path)
        self.audio_manager = AudioManager(assets_base_path)
        self.font_manager = FontManager(assets_base_path)
        
        # 快捷访问别名
        self.images = self.image_manager
        self.audio = self.audio_manager
        self.fonts = self.font_manager
        
        # 通用资源目录
        self.assets_base = self.image_manager.assets_base
        
        # 默认资源加载
        self._load_default_resources()
        
        print("统一资源管理器初始化完成")
    
    def _load_default_resources(self) -> None:
        """加载默认资源"""
        print("加载默认资源...")
        
        # 加载图片资源
        images_to_load = {
            "main_menu_bg": "images/main_menu_bg.png",
            "new_game_bg": "images/new_game_bg.png",
            "default_avatar": "images/avars/default.png",
        }
        
        # 加载头像
        for i in range(1, 6):
            avatar_path = f"images/avars/avatar{i}.png"
            self.image_manager.add_resource(f"avatar{i}", avatar_path, 'image')
        
        # 批量加载图片
        self.image_manager.load_images(images_to_load)
        
        # 加载音频资源
        audio_to_load = {
            "main_menu_music": "music/main_menu.mp3",
            "game_theme_music": "music/game_theme.mp3",
            "button_click": "sounds/button_click.wav",
            "talent_draw": "sounds/talent_draw.wav"
        }
        
        # 注册音频资源
        for key, path in audio_to_load.items():
            if 'music' in key:
                self.audio_manager.add_resource(key, path, 'music')
            else:
                self.audio_manager.add_resource(key, path, 'sound')
        
        # 预加载常用字体
        self.font_manager.load_font('simhei', 24)
        self.font_manager.load_font('simhei', 36)
        self.font_manager.load_font('simhei', 48)
        
        print("默认资源加载完成")
    
    # ========== 图片管理快捷方法 ==========
    
    def get_image(self, key: str) -> Optional[pygame.Surface]:
        """获取图片（快捷方法）"""
        return self.image_manager.get_image(key)
    
    def load_images(self, image_dict: Dict[str, str]) -> None:
        """批量加载图片（快捷方法）"""
        self.image_manager.load_images(image_dict)
    
    def scale_image(self, key: str, width: int, height: int) -> pygame.Surface:
        """缩放图片（快捷方法）"""
        return self.image_manager.scale_image(key, width, height)
    
    # ========== 音频管理快捷方法 ==========
    
    def play_sound(self, key: str, loops: int = 0) -> None:
        """播放音效（快捷方法）"""
        self.audio_manager.play_sound(key, loops)
    
    def play_music(self, key: str, loops: int = -1) -> bool:
        """播放音乐（快捷方法）"""
        return self.audio_manager.play_music(key, loops)
    
    def stop_music(self) -> None:
        """停止音乐（快捷方法）"""
        self.audio_manager.stop_music()
    
    # ========== 字体管理快捷方法 ==========
    
    def load_font(self, name: str, size: int, bold: bool = False) -> pygame.font.Font:
        """加载字体（快捷方法）"""
        return self.font_manager.load_font(name, size, bold)
    
    def render_text(self, text: str, font_name: str, size: int,
                   color: Tuple[int, int, int] = (255, 255, 255)) -> pygame.Surface:
        """渲染文本（快捷方法）"""
        return self.font_manager.render_text(text, font_name, size, color)
    
    # ========== 资源管理 ==========
    
    def add_resource(self, key: str, path: str, resource_type: str) -> None:
        """添加资源"""
        if resource_type == 'image':
            self.image_manager.add_resource(key, path, 'image')
        elif resource_type == 'sound':
            self.audio_manager.add_resource(key, path, 'sound')
        elif resource_type == 'music':
            self.audio_manager.add_resource(key, path, 'music')
        elif resource_type == 'font':
            self.font_manager.add_resource(key, path, 'font')
        else:
            print(f"未知资源类型: {resource_type}")
    
    def resource_exists(self, key: str, resource_type: str) -> bool:
        """检查资源是否存在"""
        if resource_type == 'image':
            return self.image_manager.resource_exists(key)
        elif resource_type == 'sound':
            return key in self.audio_manager.resources
        elif resource_type == 'music':
            return key in self.audio_manager.music_tracks
        elif resource_type == 'font':
            return key in self.font_manager.resources
        return False
    
    def get_resource_count(self) -> Dict[str, int]:
        """获取各类资源数量"""
        return {
            'images': len(self.image_manager.resources),
            'sounds': len(self.audio_manager.sound_cache),
            'music': len(self.audio_manager.music_tracks),
            'fonts': len(self.font_manager.font_cache)
        }
    
    def create_placeholder_image(self, width: int, height: int, text: str = "") -> pygame.Surface:
        """创建占位符图片"""
        return self.image_manager.create_placeholder(width, height, text)
    
    def cleanup(self) -> None:
        """清理所有资源"""
        print("清理所有资源...")
        self.image_manager.cleanup()
        self.audio_manager.cleanup()
        self.font_manager.cleanup()
        print("所有资源已清理")
    
    def get_debug_info(self) -> Dict[str, Any]:
        """获取调试信息"""
        return {
            'assets_base': str(self.assets_base),
            'resource_counts': self.get_resource_count(),
            'current_music': self.audio_manager.current_music,
            'audio_available': self.audio_manager.audio_available,
            'system_fonts': len(self.font_manager.system_fonts)
        }
    
    def print_debug_info(self) -> None:
        """打印调试信息"""
        info = self.get_debug_info()
        print("\n=== 资源管理器调试信息 ===")
        print(f"资源目录: {info['assets_base']}")
        print(f"音频系统: {'可用' if info['audio_available'] else '不可用'}")
        print(f"当前音乐: {info['current_music'] or '无'}")
        
        counts = info['resource_counts']
        print(f"\n资源数量:")
        print(f"  图片: {counts['images']}")
        print(f"  音效: {counts['sounds']}")
        print(f"  音乐: {counts['music']}")
        print(f"  字体: {counts['fonts']}")
        print("==========================\n")