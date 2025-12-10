"""
屏幕管理器 - 专注于窗口和显示管理（状态类架构兼容）
"""
import pygame
from typing import Tuple, Optional
from game.core.game_settings import GameSettings


class ScreenManager:
    """屏幕管理器 - 状态类架构兼容版"""
    
    def __init__(self, settings: GameSettings):
        """初始化屏幕管理器"""
        self.settings = settings
        self.screen: Optional[pygame.Surface] = None
        self.fullscreen: bool = False
        self.original_size: Tuple[int, int] = (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
        
        # 支持的屏幕分辨率列表
        self.supported_resolutions = [
            (800, 600),
            (1024, 768),
            (1280, 720),
            (1366, 768),
            (1600, 900),
            (1920, 1080)
        ]
        
        # 当前分辨率索引
        self.current_resolution_index = 0
    
    def initialize(self) -> bool:
        """初始化屏幕"""
        try:
            # 尝试获取当前显示信息
            info = pygame.display.Info()
            print(f"显示信息: {info.current_w}x{info.current_h}, {info.bitsize}位色")
            
            # 设置窗口模式
            flags = pygame.DOUBLEBUF | pygame.HWSURFACE | pygame.RESIZABLE
            self.screen = pygame.display.set_mode(
                (self.settings.SCREEN_WIDTH, self.settings.SCREEN_HEIGHT),
                flags
            )
            
            # 设置窗口属性
            pygame.display.set_caption(self.settings.GAME_TITLE)
            
            # 尝试设置窗口图标
            self._set_window_icon()
            
            # 隐藏鼠标（如果需要）
            # pygame.mouse.set_visible(False)
            
            print(f"屏幕初始化成功: {self.settings.SCREEN_WIDTH}x{self.settings.SCREEN_HEIGHT}")
            return True
            
        except pygame.error as e:
            print(f"屏幕初始化失败: {e}")
            return False
    
    def _set_window_icon(self) -> None:
        """设置窗口图标（如果有图标文件）"""
        try:
            # 可以在这里加载图标文件
            # 例如: icon = pygame.image.load("path/to/icon.png")
            # pygame.display.set_icon(icon)
            pass
        except Exception as e:
            print(f"设置窗口图标失败: {e}")
    
    def toggle_fullscreen(self) -> bool:
        """切换全屏模式"""
        self.fullscreen = not self.fullscreen
        
        try:
            flags = pygame.DOUBLEBUF | pygame.HWSURFACE
            if self.fullscreen:
                # 切换到全屏模式
                flags |= pygame.FULLSCREEN
                self.original_size = (self.settings.SCREEN_WIDTH, self.settings.SCREEN_HEIGHT)
                
                # 获取当前显示器的分辨率
                info = pygame.display.Info()
                width, height = info.current_w, info.current_h
            else:
                # 切换到窗口模式
                width, height = self.original_size
            
            self.screen = pygame.display.set_mode((width, height), flags)
            self.settings.SCREEN_WIDTH = width
            self.settings.SCREEN_HEIGHT = height
            
            print(f"切换到{'全屏' if self.fullscreen else '窗口'}模式: {width}x{height}")
            return True
            
        except pygame.error as e:
            print(f"切换全屏失败: {e}")
            self.fullscreen = not self.fullscreen  # 恢复状态
            return False
    
    def set_resolution(self, width: int, height: int) -> bool:
        """设置指定分辨率"""
        try:
            # 检查是否支持该分辨率
            if (width, height) not in self.supported_resolutions:
                print(f"不支持的屏幕分辨率: {width}x{height}")
                return False
            
            flags = pygame.DOUBLEBUF | pygame.HWSURFACE | pygame.RESIZABLE
            if self.fullscreen:
                flags |= pygame.FULLSCREEN
            
            self.screen = pygame.display.set_mode((width, height), flags)
            self.settings.SCREEN_WIDTH = width
            self.settings.SCREEN_HEIGHT = height
            
            if not self.fullscreen:
                self.original_size = (width, height)
            
            print(f"设置分辨率: {width}x{height}")
            return True
            
        except pygame.error as e:
            print(f"设置分辨率失败: {e}")
            return False
    
    def cycle_resolution(self) -> bool:
        """循环切换下一个分辨率"""
        self.current_resolution_index = (self.current_resolution_index + 1) % len(self.supported_resolutions)
        width, height = self.supported_resolutions[self.current_resolution_index]
        return self.set_resolution(width, height)
    
    def get_center(self) -> Tuple[int, int]:
        """获取屏幕中心坐标"""
        if self.screen:
            return (self.screen.get_width() // 2, self.screen.get_height() // 2)
        return (self.settings.SCREEN_WIDTH // 2, self.settings.SCREEN_HEIGHT // 2)
    
    def get_size(self) -> Tuple[int, int]:
        """获取屏幕尺寸"""
        if self.screen:
            return self.screen.get_size()
        return (self.settings.SCREEN_WIDTH, self.settings.SCREEN_HEIGHT)
    
    def get_width(self) -> int:
        """获取屏幕宽度"""
        if self.screen:
            return self.screen.get_width()
        return self.settings.SCREEN_WIDTH
    
    def get_height(self) -> int:
        """获取屏幕高度"""
        if self.screen:
            return self.screen.get_height()
        return self.settings.SCREEN_HEIGHT
    
    def clear(self, color: Optional[Tuple[int, int, int]] = None) -> None:
        """清屏"""
        if color is None:
            color = self.settings.COLORS['background']
        
        if self.screen:
            self.screen.fill(color)
    
    def update_display(self) -> None:
        """更新显示（双缓冲交换）"""
        pygame.display.flip()
    
    def set_caption(self, caption: str) -> None:
        """设置窗口标题"""
        pygame.display.set_caption(caption)
    
    def get_fps(self) -> int:
        """获取当前FPS（需要Clock对象）"""
        # 这个方法需要在外部提供clock对象
        return 0
    
    def create_surface(self, width: int, height: int, alpha: bool = False) -> pygame.Surface:
        """创建新的Surface"""
        if alpha:
            return pygame.Surface((width, height), pygame.SRCALPHA)
        else:
            return pygame.Surface((width, height))
    
    def scale_surface(self, surface: pygame.Surface, width: int, height: int) -> pygame.Surface:
        """缩放Surface"""
        return pygame.transform.scale(surface, (width, height))
    
    def save_screenshot(self, filename: str = "screenshot.png") -> bool:
        """保存屏幕截图"""
        try:
            pygame.image.save(self.screen, filename)
            print(f"截图已保存: {filename}")
            return True
        except Exception as e:
            print(f"保存截图失败: {e}")
            return False
    
    def cleanup(self) -> None:
        """清理资源"""
        # 如果需要，可以在这里添加清理代码
        pass
    
    def is_resizable(self) -> bool:
        """检查窗口是否可调整大小"""
        return hasattr(self.screen, 'get_flags') and (self.screen.get_flags() & pygame.RESIZABLE)
    
    def get_supported_resolutions(self) -> list:
        """获取支持的分辨率列表"""
        return self.supported_resolutions.copy()
    
    def get_current_resolution(self) -> Tuple[int, int]:
        """获取当前分辨率"""
        return self.get_size()