"""
事件总线系统 - 优化版
"""
from typing import Dict, List, Callable, Any, Optional
import pygame

class EventBus:
    """事件总线 - 优化版"""
    
    def __init__(self):
        """初始化事件总线"""
        self.listeners: Dict[str, List[Dict[str, Any]]] = {}
    
    def subscribe(self, event_type: str, callback: Callable, priority: int = 0) -> None:
        """订阅事件"""
        if event_type not in self.listeners:
            self.listeners[event_type] = []
        
        self.listeners[event_type].append({
            'callback': callback,
            'priority': priority
        })
        
        # 按优先级排序
        self.listeners[event_type].sort(key=lambda x: x['priority'], reverse=True)
    
    def unsubscribe(self, event_type: str, callback: Callable) -> None:
        """取消订阅事件"""
        if event_type in self.listeners:
            for i, listener in enumerate(self.listeners[event_type]):
                if listener['callback'] == callback:
                    self.listeners[event_type].pop(i)
                    break
    
    def publish(self, event_type: str, data: Any = None) -> None:
        """发布事件（同步处理）"""
        if event_type in self.listeners:
            for listener in self.listeners[event_type]:
                try:
                    listener['callback'](data)
                except Exception as e:
                    print(f"处理事件 {event_type} 时出错: {e}")
    
    def publish_later(self, event_type: str, data: Any = None) -> None:
        """延迟发布事件（在下一次主循环中处理）"""
        # 由于我们使用单线程同步模型，这里直接调用
        self.publish(event_type, data)
    
    def clear(self, event_type: Optional[str] = None) -> None:
        """清空事件监听器"""
        if event_type:
            if event_type in self.listeners:
                self.listeners[event_type].clear()
        else:
            self.listeners.clear()
    
    def has_listeners(self, event_type: str) -> bool:
        """检查是否有事件监听器"""
        return event_type in self.listeners and len(self.listeners[event_type]) > 0

# 事件类型常量
class GameEvents:
    """游戏事件类型"""
    
    # 游戏状态事件
    GAME_START = "game_start"
    GAME_PAUSE = "game_pause"
    GAME_RESUME = "game_resume"
    GAME_OVER = "game_over"
    GAME_RESTART = "game_restart"
    
    # 玩家事件
    PLAYER_DAMAGE = "player_damage"
    PLAYER_HEAL = "player_heal"
    PLAYER_LEVEL_UP = "player_level_up"
    PLAYER_DIE = "player_die"
    PLAYER_STATS_CHANGE = "player_stats_change"
    
    # 界面切换事件
    CHANGE_SCREEN = "change_screen"
    GO_BACK = "go_back"
    
    # UI事件
    BUTTON_CLICK = "button_click"
    TALENT_DRAW = "talent_draw"
    ITEM_SELECTED = "item_selected"
    
    # 音效事件
    PLAY_SOUND = "play_sound"
    PLAY_MUSIC = "play_music"
    STOP_MUSIC = "stop_music"
    SET_VOLUME = "set_volume"
    
    # 系统事件
    QUIT_GAME = "quit_game"
    TOGGLE_FULLSCREEN = "toggle_fullscreen"
    
    # Pygame事件（直接映射）
    KEYDOWN = pygame.KEYDOWN
    KEYUP = pygame.KEYUP
    MOUSEBUTTONDOWN = pygame.MOUSEBUTTONDOWN
    MOUSEBUTTONUP = pygame.MOUSEBUTTONUP
    MOUSEMOTION = pygame.MOUSEMOTION
    QUIT = pygame.QUIT

    # ... 现有的事件 ...
    
    # 添加缺失的事件定义
    AVATAR_SELECTED = "avatar_selected"
    TALENT_DRAW_COMPLETE = "talent_draw_complete"
    
    # 可以添加更多游戏特定事件
    OPEN_BACKPACK = "open_backpack"
    OPEN_TALENTS = "open_talents"
    EQUIP_ITEM = "equip_item"
    USE_ITEM = "use_item"