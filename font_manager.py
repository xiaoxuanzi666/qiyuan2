"""
字体管理器
"""
import pygame
import os
from typing import Dict, Optional, Tuple, List
from pathlib import Path
from .resource_loader import ResourceLoader, ResourceType, ResourceInfo


class FontManager(ResourceLoader):
    """字体管理器"""
    
    def __init__(self, assets_base_path: Optional[str] = None):
        super().__init__(assets_base_path)
        
        # 字体缓存
        self.font_cache: Dict[str, pygame.font.Font] = {}
        self.system_fonts: List[str] = []
        
        # 默认字体设置
        self.default_font_name = 'simhei'
        self.default_font_size = 24
        
        # 加载系统字体
        self._load_system_fonts()
    
    def _load_system_fonts(self) -> None:
        """加载系统字体列表"""
        try:
            self.system_fonts = pygame.font.get_fonts()
            print(f"发现 {len(self.system_fonts)} 个系统字体")
        except:
            # 备用字体列表
            self.system_fonts = ['arial', 'simhei', 'microsoftyahei', 'simsun']
    
    def get_font_key(self, font_name: str, size: int, bold: bool = False, italic: bool = False) -> str:
        """生成字体缓存键"""
        return f"{font_name}_{size}_{bold}_{italic}"
    
    def load_font(self, font_name: str, size: int, 
                 bold: bool = False, italic: bool = False,
                 force_reload: bool = False) -> pygame.font.Font:
        """加载字体"""
        font_key = self.get_font_key(font_name, size, bold, italic)
        
        # 检查缓存
        if not force_reload and font_key in self.font_cache:
            return self.font_cache[font_key]
        
        # 检查是否为自定义字体文件
        if font_key in self.resources:
            info = self.resources[font_key]
            try:
                font = pygame.font.Font(info.path, size)
                self.font_cache[font_key] = font
                info.loaded = True
                info.data = font
                print(f"加载自定义字体: {font_name} ({size}px)")
                return font
            except Exception as e:
                print(f"加载自定义字体失败 {font_name}: {e}")
        
        # 使用系统字体
        try:
            # 尝试加载指定字体
            if font_name in self.system_fonts:
                font = pygame.font.SysFont(font_name, size, bold=bold, italic=italic)
            else:
                # 尝试常用中文字体
                for chinese_font in ['simhei', 'microsoftyahei', 'simsun']:
                    if chinese_font in self.system_fonts:
                        font = pygame.font.SysFont(chinese_font, size, bold=bold, italic=italic)
                        break
                else:
                    # 使用默认字体
                    font = pygame.font.Font(None, size)
            
            self.font_cache[font_key] = font
            print(f"加载系统字体: {font_name} ({size}px)")
            return font
            
        except Exception as e:
            print(f"加载字体失败 {font_name}: {e}")
            # 返回默认字体
            font = pygame.font.Font(None, size)
            self.font_cache[font_key] = font
            return font
    
    def load_font_file(self, key: str, file_path: str, size: int) -> Optional[pygame.font.Font]:
        """从文件加载字体"""
        font_key = self.get_font_key(key, size, False, False)
        
        # 添加资源信息
        self.add_resource(font_key, file_path, ResourceType.FONT)
        
        # 加载字体
        return self.load_font(key, size)
    
    def render_text(self, text: str, font_name: str, size: int,
                   color: Tuple[int, int, int] = (255, 255, 255),
                   bold: bool = False, italic: bool = False,
                   antialias: bool = True) -> pygame.Surface:
        """渲染文本"""
        font = self.load_font(font_name, size, bold, italic)
        return font.render(text, antialias, color)
    
    def render_text_with_outline(self, text: str, font_name: str, size: int,
                                text_color: Tuple[int, int, int] = (255, 255, 255),
                                outline_color: Tuple[int, int, int] = (0, 0, 0),
                                outline_width: int = 2,
                                bold: bool = False, italic: bool = False) -> pygame.Surface:
        """渲染带轮廓的文本"""
        font = self.load_font(font_name, size, bold, italic)
        
        # 计算文字大小
        text_surface = font.render(text, True, text_color)
        width = text_surface.get_width() + outline_width * 2
        height = text_surface.get_height() + outline_width * 2
        
        # 创建带轮廓的表面
        final_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        
        # 绘制轮廓
        for dx in [-outline_width, 0, outline_width]:
            for dy in [-outline_width, 0, outline_width]:
                if dx != 0 or dy != 0:
                    outline_surface = font.render(text, True, outline_color)
                    final_surface.blit(outline_surface, 
                                     (outline_width + dx, outline_width + dy))
        
        # 绘制主文本
        final_surface.blit(text_surface, (outline_width, outline_width))
        
        return final_surface
    
    def render_text_with_shadow(self, text: str, font_name: str, size: int,
                               text_color: Tuple[int, int, int] = (255, 255, 255),
                               shadow_color: Tuple[int, int, int] = (0, 0, 0),
                               shadow_offset: Tuple[int, int] = (2, 2),
                               bold: bool = False, italic: bool = False) -> pygame.Surface:
        """渲染带阴影的文本"""
        font = self.load_font(font_name, size, bold, italic)
        
        # 渲染阴影
        shadow_surface = font.render(text, True, shadow_color)
        
        # 渲染主文本
        text_surface = font.render(text, True, text_color)
        
        # 创建最终表面
        width = text_surface.get_width() + abs(shadow_offset[0])
        height = text_surface.get_height() + abs(shadow_offset[1])
        final_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        
        # 绘制阴影
        shadow_x = shadow_offset[0] if shadow_offset[0] > 0 else 0
        shadow_y = shadow_offset[1] if shadow_offset[1] > 0 else 0
        final_surface.blit(shadow_surface, (shadow_x, shadow_y))
        
        # 绘制主文本
        text_x = 0 if shadow_offset[0] > 0 else -shadow_offset[0]
        text_y = 0 if shadow_offset[1] > 0 else -shadow_offset[1]
        final_surface.blit(text_surface, (text_x, text_y))
        
        return final_surface
    
    def measure_text(self, text: str, font_name: str, size: int,
                    bold: bool = False, italic: bool = False) -> Tuple[int, int]:
        """测量文本尺寸"""
        font = self.load_font(font_name, size, bold, italic)
        return font.size(text)
    
    def wrap_text(self, text: str, font_name: str, size: int,
                 max_width: int, bold: bool = False, italic: bool = False) -> List[str]:
        """文本换行"""
        font = self.load_font(font_name, size, bold, italic)
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            # 测试添加单词后的宽度
            test_line = ' '.join(current_line + [word])
            width, _ = font.size(test_line)
            
            if width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines
    
    def cleanup(self) -> None:
        """清理字体资源"""
        self.font_cache.clear()
        super().cleanup()
        print("字体管理器已清理")