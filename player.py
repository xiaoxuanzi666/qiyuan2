"""
玩家系统 - 优化版
"""
import pygame
from typing import Dict, Any, List, Optional, Tuple
from game.core.game_settings import GameSettings
from game.core.event_bus import EventBus, GameEvents

class Player:
    """玩家状态管理类"""
    
    def __init__(self, event_bus: Optional[EventBus] = None):
        """初始化玩家"""
        self.settings = GameSettings()
        
        # 基础属性
        self.max_health: int = self.settings.PLAYER_INITIAL_STATS['max_health']
        self.current_health: int = self.settings.PLAYER_INITIAL_STATS['current_health']
        self.max_mana: int = self.settings.PLAYER_INITIAL_STATS['max_mana']
        self.current_mana: int = self.settings.PLAYER_INITIAL_STATS['current_mana']
        self.max_exp: int = self.settings.PLAYER_INITIAL_STATS['max_exp']
        self.current_exp: int = self.settings.PLAYER_INITIAL_STATS['current_exp']
        self.level: int = self.settings.PLAYER_INITIAL_STATS['level']
        self.attack_power: int = self.settings.PLAYER_INITIAL_STATS['attack_power']
        
        # 战斗状态
        self.is_dying: bool = False
        self.dying_timer: int = 0
        
        # 天赋系统
        self.talents: List[Dict[str, Any]] = []
        
        # 装备系统
        self.equipment: Dict[str, Optional[Any]] = {
            'weapon': None,
            'helmet': None,
            'armor': None,
            'boots': None,
            'accessory1': None,
            'accessory2': None
        }
        
        # 背包引用
        self.backpack: Optional[Any] = None
        
        # 位置和移动
        self.position: List[float] = [0.0, 0.0]
        self.velocity: List[float] = [0.0, 0.0]
        self.speed: float = 5.0
        self.radius: float = 20.0
        
        # 无敌机制
        self.hit_count: int = 0
        self.last_hit_time: int = 0
        self.is_invincible: bool = False
        self.invincible_start_time: int = 0
        self.invincible_duration: int = self.settings.INVINCIBLE_DURATION
        self.cooldown_start_time: int = 0
        self.cooldown_duration: int = self.settings.INVINCIBLE_COOLDOWN
        
        # 头像
        self.avatar_key: str = "default_avatar"
        
        # 事件总线
        self.event_bus: Optional[EventBus] = event_bus
        
        # 临时数据
        self._temp_data: Dict[str, Any] = {}
    
    def update(self, dt: int) -> None:
        """更新玩家状态"""
        # 更新濒死状态
        if self.is_dying:
            self.dying_timer += 1
            if self.dying_timer >= 60:  # 每60帧（约1秒）扣1点血
                self.take_damage(1)
                self.dying_timer = 0
        
        # 更新无敌状态
        self.update_invincibility()
        
        # 更新位置（如果移动中）
        self._update_position(dt)
    
    def _update_position(self, dt: float) -> None:
        """更新位置"""
        # 简单的位置更新
        self.position[0] += self.velocity[0] * dt * 0.001  # dt是毫秒，转换为秒
        self.position[1] += self.velocity[1] * dt * 0.001
    
    def take_damage(self, damage_amount: int) -> bool:
        """受到伤害，返回是否死亡"""
        if damage_amount <= 0:
            return False
        
        # 检查是否无敌
        if self.is_invincible:
            return False
        
        current_time = pygame.time.get_ticks()
        
        # 检查冷却期
        in_cooldown = current_time - self.cooldown_start_time < self.cooldown_duration
        
        if in_cooldown:
            # 冷却期直接受伤
            self.current_health = max(0, self.current_health - damage_amount)
        else:
            # 正常受伤机制
            if current_time - self.last_hit_time > 3000:  # 3秒重置
                self.hit_count = 0
            
            self.hit_count += 1
            self.last_hit_time = current_time
            self.current_health = max(0, self.current_health - damage_amount)
            
            # 检查是否触发无敌
            if self.hit_count >= 3:
                self.activate_invincibility()
        
        # 检查濒死状态
        if 0 < self.current_health <= 2:
            self.is_dying = True
            self.dying_timer = 0
        
        # 检查死亡
        died = self.current_health <= 0
        if died:
            self.is_dying = False
        
        # 触发事件
        if self.event_bus:
            self.event_bus.publish(GameEvents.PLAYER_DAMAGE, {
                'amount': damage_amount,
                'current_health': self.current_health,
                'died': died
            })
        
        return died
    
    def heal(self, heal_amount: int) -> int:
        """治疗恢复血量，返回实际治疗量"""
        if heal_amount <= 0:
            return 0
        
        old_health = self.current_health
        self.current_health = min(self.max_health, self.current_health + heal_amount)
        actual_heal = self.current_health - old_health
        
        # 解除濒死状态
        if self.current_health > 2:
            self.is_dying = False
            self.dying_timer = 0
        
        # 触发事件
        if self.event_bus:
            self.event_bus.publish(GameEvents.PLAYER_HEAL, {
                'amount': actual_heal,
                'current_health': self.current_health
            })
        
        return actual_heal
    
    def add_exp(self, exp_amount: int) -> None:
        """增加经验值"""
        if exp_amount <= 0:
            return
        
        self.current_exp += exp_amount
        
        # 检查升级
        while self.current_exp >= self.max_exp:
            self.level_up()
    
    def level_up(self) -> None:
        """升级"""
        self.level += 1
        self.current_exp -= self.max_exp
        self.max_exp = int(self.max_exp * 1.5)  # 升级经验增加50%
        
        # 升级奖励
        self.max_health += 5
        self.current_health = self.max_health
        self.is_dying = False
        
        # 法力解锁
        if self.level >= 3:
            self.max_mana = max(self.max_mana, 50)
            self.current_mana = self.max_mana
        
        # 攻击力提升
        self.attack_power += int(self.attack_power * 0.1)  # 提升10%
        
        # 触发事件
        if self.event_bus:
            self.event_bus.publish(GameEvents.PLAYER_LEVEL_UP, {
                'level': self.level,
                'max_health': self.max_health,
                'attack_power': self.attack_power
            })
    
    def activate_invincibility(self) -> None:
        """激活无敌状态"""
        current_time = pygame.time.get_ticks()
        self.is_invincible = True
        self.invincible_start_time = current_time
        self.hit_count = 0  # 重置受伤计数
    
    def update_invincibility(self) -> None:
        """更新无敌状态"""
        if not self.is_invincible:
            return
        
        current_time = pygame.time.get_ticks()
        
        # 检查无敌状态是否结束
        if current_time - self.invincible_start_time >= self.invincible_duration:
            self.is_invincible = False
            self.cooldown_start_time = current_time
    
    def is_in_cooldown(self) -> bool:
        """检查是否在冷却期"""
        current_time = pygame.time.get_ticks()
        return current_time - self.cooldown_start_time < self.cooldown_duration
    
    def get_invincibility_info(self) -> Dict[str, Any]:
        """获取无敌状态信息"""
        current_time = pygame.time.get_ticks()
        
        if self.is_invincible:
            remaining_time = max(0, self.invincible_duration - (current_time - self.invincible_start_time))
            return {
                'type': 'invincible',
                'remaining_ms': remaining_time,
                'remaining_seconds': remaining_time / 1000.0,
                'text': f"无敌: {remaining_time/1000:.1f}秒",
                'color': (0, 255, 0)  # 绿色
            }
        elif self.is_in_cooldown():
            remaining_time = max(0, self.cooldown_duration - (current_time - self.cooldown_start_time))
            return {
                'type': 'cooldown',
                'remaining_ms': remaining_time,
                'remaining_seconds': remaining_time / 1000.0,
                'text': f"冷却: {remaining_time/1000:.1f}秒",
                'color': (255, 165, 0)  # 橙色
            }
        else:
            return {
                'type': 'normal',
                'hit_count': self.hit_count,
                'text': f"连击: {self.hit_count}/3",
                'color': (200, 200, 200)  # 灰色
            }
    
    def set_avatar(self, avatar_key: str) -> None:
        """设置头像"""
        self.avatar_key = avatar_key
    
    def get_health_percentage(self) -> float:
        """获取血量百分比 (0.0-1.0)"""
        if self.max_health <= 0:
            return 0.0
        return self.current_health / float(self.max_health)
    
    def get_mana_percentage(self) -> float:
        """获取法力百分比 (0.0-1.0)"""
        if self.max_mana <= 0:
            return 0.0
        return self.current_mana / float(self.max_mana)
    
    def get_exp_percentage(self) -> float:
        """获取经验百分比 (0.0-1.0)"""
        if self.max_exp <= 0:
            return 0.0
        return self.current_exp / float(self.max_exp)
    
    def get_stats_summary(self) -> Dict[str, Any]:
        """获取玩家状态摘要"""
        return {
            'level': self.level,
            'health': f"{self.current_health}/{self.max_health}",
            'mana': f"{self.current_mana}/{self.max_mana}",
            'exp': f"{self.current_exp}/{self.max_exp}",
            'attack': self.attack_power,
            'talents': len(self.talents),
            'is_dying': self.is_dying,
            'is_invincible': self.is_invincible,
            'avatar': self.avatar_key
        }
    
    def reset(self) -> None:
        """重置玩家状态"""
        # 重置所有属性到初始值
        self.__init__(event_bus=self.event_bus)
    
    def serialize(self) -> Dict[str, Any]:
        """序列化玩家数据（用于保存）"""
        return {
            'level': self.level,
            'max_health': self.max_health,
            'current_health': self.current_health,
            'max_mana': self.max_mana,
            'current_mana': self.current_mana,
            'max_exp': self.max_exp,
            'current_exp': self.current_exp,
            'attack_power': self.attack_power,
            'talents': self.talents,
            'avatar_key': self.avatar_key,
            'equipment': self.equipment,
            'position': self.position
        }
    
    def deserialize(self, data: Dict[str, Any]) -> None:
        """反序列化玩家数据（用于加载）"""
        self.level = data.get('level', 1)
        self.max_health = data.get('max_health', 10)
        self.current_health = data.get('current_health', 10)
        self.max_mana = data.get('max_mana', 0)
        self.current_mana = data.get('current_mana', 0)
        self.max_exp = data.get('max_exp', 100)
        self.current_exp = data.get('current_exp', 0)
        self.attack_power = data.get('attack_power', 666)
        self.talents = data.get('talents', [])
        self.avatar_key = data.get('avatar_key', 'default_avatar')
        self.equipment = data.get('equipment', {
            'weapon': None, 'helmet': None, 'armor': None,
            'boots': None, 'accessory1': None, 'accessory2': None
        })
        self.position = data.get('position', [0.0, 0.0])
        
        # 确保状态正确
        self.is_dying = self.current_health <= 2 and self.current_health > 0