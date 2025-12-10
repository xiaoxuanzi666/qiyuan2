"""
游戏核心逻辑 - 优化版
"""
import pygame
from typing import Optional, Dict, Any
from game.core.game_settings import GameSettings
from game.core.player import Player
from game.core.backpack import Backpack
from game.core.talent_system import TalentSystem
from game.core.resource_manager import ResourceManager
from game.core.event_bus import EventBus, GameEvents

class GameCore:
    """游戏核心逻辑 - 专注于游戏状态和逻辑"""
    
    def __init__(self, resource_manager: ResourceManager, event_bus: EventBus):
        """初始化游戏核心"""
        self.resource_manager = resource_manager
        self.event_bus = event_bus
        
        # 游戏组件
        self.player: Optional[Player] = None
        self.backpack: Optional[Backpack] = None
        self.talent_system: Optional[TalentSystem] = None
        
        # 游戏状态
        self.is_running = False
        self.is_paused = False
        self.game_time = 0  # 游戏运行时间（毫秒）
        
        # 设置事件监听
        self._setup_event_listeners()
        
        print("游戏核心初始化完成")
    
    def _setup_event_listeners(self) -> None:
        """设置事件监听器"""
        # 游戏控制事件
        self.event_bus.subscribe(GameEvents.GAME_START, self.start_game)
        self.event_bus.subscribe(GameEvents.GAME_PAUSE, self.pause_game)
        self.event_bus.subscribe(GameEvents.GAME_RESUME, self.resume_game)
        self.event_bus.subscribe(GameEvents.GAME_OVER, self.game_over)
        self.event_bus.subscribe(GameEvents.GAME_RESTART, self.restart_game)
        
        # 玩家事件
        self.event_bus.subscribe(GameEvents.PLAYER_DAMAGE, self.on_player_damage)
        self.event_bus.subscribe(GameEvents.PLAYER_HEAL, self.on_player_heal)
        self.event_bus.subscribe(GameEvents.PLAYER_LEVEL_UP, self.on_player_level_up)
        self.event_bus.subscribe(GameEvents.PLAYER_DIE, self.on_player_die)
        
        # 音频事件
        self.event_bus.subscribe(GameEvents.PLAY_SOUND, self.on_play_sound)
        self.event_bus.subscribe(GameEvents.PLAY_MUSIC, self.on_play_music)
        self.event_bus.subscribe(GameEvents.STOP_MUSIC, self.on_stop_music)
    
    def start_game(self, data: Optional[Dict[str, Any]] = None) -> None:
        """开始新游戏"""
        print("开始新游戏")
        
        # 初始化玩家
        self.player = Player()
        
        # 初始化背包
        self.backpack = Backpack()
        
        # 初始化天赋系统
        self.talent_system = TalentSystem()
        
        # 设置初始道具（如果有）
        if data and 'initial_items' in data:
            for item in data['initial_items']:
                self.backpack.add_item(item)
        
        # 开始游戏
        self.is_running = True
        self.is_paused = False
        self.game_time = 0
        
        # 播放游戏音乐
        self.event_bus.publish(GameEvents.PLAY_MUSIC, "game_theme")
        
        # 通知游戏开始
        self.event_bus.publish(GameEvents.PLAYER_STATS_CHANGE, {
            'player': self.player,
            'backpack': self.backpack
        })
    
    def pause_game(self, data: Any = None) -> None:
        """暂停游戏"""
        if self.is_running and not self.is_paused:
            self.is_paused = True
            print("游戏暂停")
    
    def resume_game(self, data: Any = None) -> None:
        """恢复游戏"""
        if self.is_running and self.is_paused:
            self.is_paused = False
            print("游戏恢复")
    
    def game_over(self, data: Optional[Dict[str, Any]] = None) -> None:
        """游戏结束"""
        if self.is_running:
            self.is_running = False
            
            # 停止音乐
            self.event_bus.publish(GameEvents.STOP_MUSIC, None)
            
            # 发送游戏结束数据
            game_over_data = {
                'player': self.player,
                'backpack': self.backpack,
                'game_time': self.game_time
            }
            
            if data:
                game_over_data.update(data)
            
            print(f"游戏结束，持续时间: {self.game_time}ms")
    
    def restart_game(self, data: Any = None) -> None:
        """重新开始游戏"""
        print("重新开始游戏")
        self.game_over()
        self.start_game(data)
    
    def on_player_damage(self, data: Any) -> None:
        """处理玩家受伤"""
        if not self.is_running or self.is_paused:
            return
        
        amount = data.get('amount', 1) if isinstance(data, dict) else int(data or 1)
        
        if self.player:
            died = self.player.take_damage(amount)
            
            # 播放受伤音效
            # self.event_bus.publish(GameEvents.PLAY_SOUND, "player_hurt")
            
            # 通知状态变化
            self.event_bus.publish(GameEvents.PLAYER_STATS_CHANGE, {
                'player': self.player,
                'backpack': self.backpack
            })
            
            if died:
                self.event_bus.publish(GameEvents.PLAYER_DIE, {
                    'reason': '生命值耗尽',
                    'player': self.player
                })
    
    def on_player_heal(self, data: Any) -> None:
        """处理玩家治疗"""
        if not self.is_running or self.is_paused:
            return
        
        amount = data.get('amount', 1) if isinstance(data, dict) else int(data or 1)
        
        if self.player:
            self.player.heal(amount)
            
            # 通知状态变化
            self.event_bus.publish(GameEvents.PLAYER_STATS_CHANGE, {
                'player': self.player,
                'backpack': self.backpack
            })
    
    def on_player_level_up(self, data: Any) -> None:
        """处理玩家升级"""
        if not self.is_running or self.is_paused:
            return
        
        if self.player:
            self.player.level_up()
            
            # 播放升级音效
            # self.event_bus.publish(GameEvents.PLAY_SOUND, "level_up")
            
            # 通知状态变化
            self.event_bus.publish(GameEvents.PLAYER_STATS_CHANGE, {
                'player': self.player,
                'backpack': self.backpack
            })
    
    def on_player_die(self, data: Any) -> None:
        """处理玩家死亡"""
        if self.is_running:
            reason = data.get('reason', '未知原因') if isinstance(data, dict) else str(data or '未知原因')
            print(f"玩家死亡: {reason}")
            self.event_bus.publish(GameEvents.GAME_OVER, {'death_reason': reason})
    
    def on_play_sound(self, data: Any) -> None:
        """处理播放音效"""
        sound_key = data if isinstance(data, str) else data.get('sound', '')
        if sound_key:
            self.resource_manager.play_sound(sound_key)
    
    def on_play_music(self, data: Any) -> None:
        """处理播放音乐"""
        if isinstance(data, dict):
            music_key = data.get('music', '')
            loops = data.get('loops', -1)
            if music_key:
                self.resource_manager.play_music(music_key, loops)
        elif isinstance(data, str):
            self.resource_manager.play_music(data)
    
    def on_stop_music(self, data: Any) -> None:
        """处理停止音乐"""
        self.resource_manager.stop_music()
    
    def update(self, dt: int) -> None:
        """更新游戏逻辑"""
        if not self.is_running or self.is_paused:
            return
        
        # 更新游戏时间
        self.game_time += dt
        
        # 更新玩家
        if self.player:
            self.player.update(dt)
        
        # 其他游戏逻辑更新...
    
    def draw(self, screen: pygame.Surface) -> None:
        """绘制游戏（基础部分）"""
        if not self.is_running:
            return
        
        # 可以在这里绘制游戏背景、基础UI等
        # 具体游戏内容由各个游戏状态负责
        pass
    
    def handle_event(self, event: pygame.event.Event) -> None:
        """处理游戏事件"""
        if not self.is_running:
            return
        
        # 处理全局游戏事件
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                # ESC键暂停/恢复游戏
                if self.is_paused:
                    self.event_bus.publish(GameEvents.GAME_RESUME)
                else:
                    self.event_bus.publish(GameEvents.GAME_PAUSE)
            elif event.key == pygame.K_r:
                # R键重新开始
                self.event_bus.publish(GameEvents.GAME_RESTART)
    
    def get_game_state(self) -> Dict[str, Any]:
        """获取当前游戏状态"""
        return {
            'is_running': self.is_running,
            'is_paused': self.is_paused,
            'game_time': self.game_time,
            'player': self.player,
            'backpack': self.backpack
        }