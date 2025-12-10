"""
图片管理器
"""
import pygame
from typing import Dict, Optional, Tuple, List,Any
from pathlib import Path
from .resource_loader import ResourceLoader, ResourceType, ResourceInfo


class ImageManager(ResourceLoader):
    """图片管理器"""
    
    def __init__(self, assets_base_path: Optional[str] = None):
        super().__init__(assets_base_path)
        
        # 图片加载选项
        self.convert_alpha = True
        self.scale_filter = pygame.transform.smoothscale  # 平滑缩放
        self.rotation_filter = pygame.transform.rotate
        
        # 图片缓存
        self.image_cache: Dict[str, pygame.Surface] = {}
        
        # 默认占位符图片
        self._create_placeholder()
    
    def _create_placeholder(self) -> None:
        """创建占位符图片"""
        placeholder = pygame.Surface((64, 64), pygame.SRCALPHA)
        placeholder.fill((50, 50, 50, 200))
        
        # 绘制网格
        for x in range(0, 64, 16):
            pygame.draw.line(placeholder, (100, 100, 100), (x, 0), (x, 64))
        for y in range(0, 64, 16):
            pygame.draw.line(placeholder, (100, 100, 100), (0, y), (64, y))
        
        # 绘制问号
        font = pygame.font.Font(None, 24)
        text = font.render("?", True, (200, 200, 200))
        text_rect = text.get_rect(center=(32, 32))
        placeholder.blit(text, text_rect)
        
        # 边框
        pygame.draw.rect(placeholder, (200, 200, 200), placeholder.get_rect(), 2)
        
        self.placeholder = placeholder
    
    def load_image(self, key: str, force_reload: bool = False) -> Optional[pygame.Surface]:
        """加载图片"""
        # 检查缓存
        if not force_reload and key in self.image_cache:
            return self.image_cache[key]
        
        # 检查资源信息
        if key not in self.resources:
            print(f"错误: 图片 '{key}' 未注册")
            return self.placeholder
        
        info = self.resources[key]
        
        # 检查文件是否存在
        if not Path(info.path).exists():
            print(f"错误: 图片文件不存在: {info.path}")
            return self.placeholder
        
        try:
            # 加载图片
            if self.convert_alpha:
                image = pygame.image.load(info.path).convert_alpha()
            else:
                image = pygame.image.load(info.path).convert()
            
            # 应用元数据中的处理
            if info.metadata.get('flip_horizontal', False):
                image = pygame.transform.flip(image, True, False)
            if info.metadata.get('flip_vertical', False):
                image = pygame.transform.flip(image, False, True)
            
            # 缓存图片
            self.image_cache[key] = image
            info.loaded = True
            info.data = image
            
            print(f"加载图片: {key} ({image.get_width()}x{image.get_height()})")
            return image
            
        except pygame.error as e:
            print(f"加载图片失败 {key}: {e}")
            return self.placeholder
    
    def load_images(self, image_dict: Dict[str, str]) -> None:
        """批量加载图片"""
        for key, relative_path in image_dict.items():
            self.add_resource(key, relative_path, ResourceType.IMAGE)
            self.load_image(key)
    
    def get_image(self, key: str) -> Optional[pygame.Surface]:
        """获取图片（如果未加载则自动加载）"""
        return self.load_image(key)
    
    def scale_image(self, key: str, width: int, height: int) -> pygame.Surface:
        """缩放图片"""
        image = self.get_image(key)
        if image is None:
            return self.placeholder
        
        return self.scale_filter(image, (width, height))
    
    def rotate_image(self, key: str, angle: float) -> pygame.Surface:
        """旋转图片"""
        image = self.get_image(key)
        if image is None:
            return self.placeholder
        
        return self.rotation_filter(image, angle)
    
    def create_sprite_sheet(self, key: str, frame_width: int, frame_height: int) -> List[pygame.Surface]:
        """从图片创建精灵表"""
        image = self.get_image(key)
        if image is None:
            return []
        
        frames = []
        image_width, image_height = image.get_size()
        
        for y in range(0, image_height, frame_height):
            for x in range(0, image_width, frame_width):
                if x + frame_width <= image_width and y + frame_height <= image_height:
                    frame = pygame.Surface((frame_width, frame_height), pygame.SRCALPHA)
                    frame.blit(image, (0, 0), (x, y, frame_width, frame_height))
                    frames.append(frame)
        
        return frames
    
    def create_animation(self, key: str, frame_count: int, 
                        frame_width: int, frame_height: int,
                        frame_duration: int = 100) -> Dict[str, Any]:
        """创建动画"""
        frames = self.create_sprite_sheet(key, frame_width, frame_height)
        if len(frames) < frame_count:
            print(f"警告: 精灵图帧数不足 {key}: {len(frames)} < {frame_count}")
        
        return {
            'frames': frames[:frame_count],
            'frame_duration': frame_duration,
            'current_frame': 0,
            'last_update': pygame.time.get_ticks()
        }
    
    def create_button_images(self, width: int, height: int, 
                            base_color: Tuple[int, int, int],
                            hover_color: Tuple[int, int, int],
                            border_color: Tuple[int, int, int],
                            border_radius: int = 8) -> Dict[str, pygame.Surface]:
        """创建按钮图片"""
        images = {}
        
        # 正常状态
        normal = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(normal, base_color, normal.get_rect(), border_radius=border_radius)
        pygame.draw.rect(normal, border_color, normal.get_rect(), 2, border_radius=border_radius)
        images['normal'] = normal
        
        # 悬停状态
        hover = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(hover, hover_color, hover.get_rect(), border_radius=border_radius)
        pygame.draw.rect(hover, border_color, hover.get_rect(), 3, border_radius=border_radius)
        images['hover'] = hover
        
        # 按下状态
        pressed = pygame.Surface((width, height), pygame.SRCALPHA)
        pressed_color = tuple(max(0, c - 30) for c in base_color)
        pygame.draw.rect(pressed, pressed_color, pressed.get_rect(), border_radius=border_radius)
        pygame.draw.rect(pressed, border_color, pressed.get_rect(), 2, border_radius=border_radius)
        images['pressed'] = pressed
        
        return images
    
    def cleanup(self) -> None:
        """清理图片资源"""
        self.image_cache.clear()
        super().cleanup()
        print("图片管理器已清理")