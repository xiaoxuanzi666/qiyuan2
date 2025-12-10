"""
《起源》游戏 - 主程序入口
基于模块化架构重构的游戏启动器
"""

import sys
import pygame
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 初始化游戏核心模块
from game.core.game_settings import GameSettings
from game.core.screen_manager import ScreenManager
from game.core.resource_manager import ResourceManager
from game.core.state_manager import StateManager
from game.core.event_bus import EventBus
from game.ui.states.main_menu import MainMenuState

class Game:
    """游戏主控制器"""
    
    def __init__(self):
        """初始化游戏"""
        print("《起源》游戏启动中...")
        
        # 初始化 Pygame
        pygame.init()
        pygame.mixer.init()
        
        # 初始化核心组件
        self.settings = GameSettings()
        self.screen_manager = ScreenManager(self.settings)
        
        # 使用新的统一资源管理器
        self.resource_manager = ResourceManager()
        
        self.event_bus = EventBus()
        
        # 加载资源（现在资源管理器会自动加载）
        # 无需手动调用_load_resources()，资源管理器已内置
        
        # 初始化状态管理器
        self.state_manager = StateManager()
        
        # 设置初始状态（主菜单）
        initial_state = MainMenuState(
            screen_manager=self.screen_manager,
            resource_manager=self.resource_manager,
            event_bus=self.event_bus,
            state_manager=self.state_manager,
            settings=self.settings
        )
        self.state_manager.push_state(initial_state)
        
        # 游戏运行状态
        self.running = True
        self.clock = pygame.time.Clock()
        
        print("游戏初始化完成，进入主循环...")
    
    def _load_resources(self):
        """预加载游戏资源"""
        print("加载游戏资源...")
        
        # 加载图像资源
        images_to_load = {
            "main_menu_bg": "images/main_menu_bg.png",
            "new_game_bg": "images/new_game_bg.png",
            "default_avatar": "images/avars/default.png",
        }
        
        # 加载头像（动态加载编号1-5）
        avatars = {}
        for i in range(1, 6):
            avatar_path = f"images/avars/avatar{i}.png"
            try:
                avatars[f"avatar{i}"] = avatar_path
            except FileNotFoundError:
                print(f"警告: 头像文件 {avatar_path} 未找到")
        
        # 将头像添加到加载列表
        images_to_load.update(avatars)
        
        # 批量加载图片
        self.resource_manager.load_images(images_to_load)
        
        # 加载音频资源
        audio_to_load = {
            "main_menu_music": "music/main_menu.mp3",
            "game_theme_music": "music/game_theme.mp3",
            "button_click": "sounds/button_click.wav",
            "talent_draw": "sounds/talent_draw.wav"
        }
        
        # 批量加载音频
        self.resource_manager.load_audio(audio_to_load)
        
        # 设置音量
        pygame.mixer.music.set_volume(self.settings.MUSIC_VOLUME)
        
        print(f"资源加载完成: {len(self.resource_manager.images)} 张图片, "
              f"{len(self.resource_manager.sounds)} 个音效")
    
    def run(self):
        """运行游戏主循环"""
        try:
            while self.running:
                # 处理事件
                self._handle_events()
                
                # 更新游戏状态
                self._update()
                
                # 渲染
                self._render()
                
                # 控制帧率
                self.clock.tick(self.settings.FPS)
        
        except KeyboardInterrupt:
            print("\n游戏被用户中断")
        except Exception as e:
            print(f"游戏运行时发生错误: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.quit()
    
    def _handle_events(self):
        """处理系统事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            
            # 将事件传递给当前状态处理
            if self.state_manager.current_state:
                self.state_manager.current_state.handle_event(event)
            
            # 广播事件到事件总线
            self.event_bus.publish(event.type, event)
    
    def _update(self):
        """更新游戏逻辑"""
        # 更新当前状态
        if self.state_manager.current_state:
            self.state_manager.current_state.update()
        
        # 检查状态切换请求
        if self.state_manager.state_change_requested:
            self.state_manager.perform_state_change()
    
    def _render(self):
        """渲染游戏画面"""
        # 清屏
        self.screen_manager.screen.fill((0, 0, 0))
        
        # 渲染当前状态
        if self.state_manager.current_state:
            self.state_manager.current_state.render(self.screen_manager.screen)
        
        # 更新显示
        pygame.display.flip()
    
    def quit(self):
        """退出游戏，清理资源"""
        print("正在退出游戏...")
        
        # 停止所有音频
        pygame.mixer.music.stop()
        pygame.mixer.stop()
        
        # 清理资源
        self.resource_manager.cleanup()
        
        # 退出 Pygame
        pygame.quit()
        print("游戏已退出")


def main():
    """游戏主函数"""
    print("=" * 50)
    print("欢迎来到《起源》游戏")
    print("版本: 1.0.0")
    print("开发者: [青玄]")
    print("=" * 50)
    
    # 创建并运行游戏
    game = Game()
    game.run()


if __name__ == "__main__":
    main()