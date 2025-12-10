"""
天赋系统 - 优化版
"""
import random
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
from game.core.event_bus import EventBus, GameEvents

class TalentRarity(Enum):
    """天赋稀有度"""
    COMMON = "common"    # 白色 - 70%
    RARE = "rare"        # 蓝色 - 25%
    EPIC = "epic"        # 紫色 - 5%


@dataclass
class TalentEffect:
    """天赋效果"""
    attack: int = 0
    defense: int = 0
    health: int = 0
    mana: int = 0
    speed: int = 0
    luck: int = 0
    critical_chance: float = 0.0
    critical_damage: float = 0.0
    description: str = ""


@dataclass
class TalentData:
    """天赋数据"""
    id: int
    name: str
    rarity: TalentRarity
    description: str
    effect: TalentEffect
    max_level: int = 1


class Talent:
    """天赋类"""
    
    def __init__(self, data: TalentData, level: int = 1):
        """初始化天赋"""
        self.data = data
        self.level = min(level, data.max_level)
        self.is_active = True
    
    @property
    def id(self) -> int:
        return self.data.id
    
    @property
    def name(self) -> str:
        return self.data.name
    
    @property
    def rarity(self) -> TalentRarity:
        return self.data.rarity
    
    @property
    def description(self) -> str:
        return self.data.description
    
    @property
    def effect(self) -> TalentEffect:
        return self.data.effect
    
    def get_scaled_effect(self) -> TalentEffect:
        """获取缩放后的效果（根据等级）"""
        if self.level == 1:
            return self.effect
        
        # 线性缩放效果
        scaled = TalentEffect()
        for attr_name in TalentEffect.__annotations__.keys():
            if attr_name == 'description':
                continue
                
            base_value = getattr(self.effect, attr_name)
            scaled_value = base_value * self.level
            
            # 特殊处理百分比值
            if attr_name in ['critical_chance', 'critical_damage']:
                scaled_value = min(scaled_value, 1.0)  # 上限100%
            
            setattr(scaled, attr_name, scaled_value)
        
        scaled.description = self.effect.description
        return scaled
    
    def level_up(self) -> bool:
        """升级天赋"""
        if self.level >= self.data.max_level:
            return False
        
        self.level += 1
        return True
    
    def get_rarity_color(self) -> Tuple[int, int, int]:
        """获取稀有度颜色"""
        colors = {
            TalentRarity.COMMON: (200, 200, 200),  # 白色
            TalentRarity.RARE: (0, 100, 255),      # 蓝色
            TalentRarity.EPIC: (180, 0, 255)       # 紫色
        }
        return colors.get(self.rarity, (200, 200, 200))
    
    def get_rarity_name(self) -> str:
        """获取稀有度中文名称"""
        names = {
            TalentRarity.COMMON: "普通",
            TalentRarity.RARE: "稀有",
            TalentRarity.EPIC: "史诗"
        }
        return names.get(self.rarity, "未知")


class TalentSystem:
    """天赋系统管理类"""
    
    # 天赋池配置
    TALENT_POOL: Dict[TalentRarity, List[TalentData]] = {
        TalentRarity.COMMON: [
            TalentData(
                id=1,
                name="剑术大师",
                rarity=TalentRarity.COMMON,
                description="剑类武器伤害提升20%",
                effect=TalentEffect(attack=10)
            ),
            TalentData(
                id=2,
                name="魔法天才",
                rarity=TalentRarity.COMMON,
                description="魔法学习速度加快，MP恢复提升",
                effect=TalentEffect(mana=10)
            ),
            TalentData(
                id=3,
                name="幸运星",
                rarity=TalentRarity.COMMON,
                description="幸运值大幅提升，稀有物品掉落率增加",
                effect=TalentEffect(luck=15)
            ),
            TalentData(
                id=4,
                name="疾风步",
                rarity=TalentRarity.COMMON,
                description="移动速度提升，闪避率增加",
                effect=TalentEffect(speed=10)
            ),
            TalentData(
                id=5,
                name="钢铁意志",
                rarity=TalentRarity.COMMON,
                description="防御力大幅提升，异常状态抗性增强",
                effect=TalentEffect(defense=15)
            ),
        ],
        
        TalentRarity.RARE: [
            TalentData(
                id=101,
                name="时空穿梭",
                rarity=TalentRarity.RARE,
                description="获得时空穿梭能力，行动速度极快",
                effect=TalentEffect(speed=20, critical_chance=0.1)
            ),
            TalentData(
                id=102,
                name="元素掌控",
                rarity=TalentRarity.RARE,
                description="全元素抗性提升，元素魔法精通",
                effect=TalentEffect(defense=10, health=10)
            ),
            TalentData(
                id=103,
                name="神圣庇护",
                rarity=TalentRarity.RARE,
                description="获得神圣庇护，防御力极强",
                effect=TalentEffect(defense=25, health=20)
            ),
            TalentData(
                id=104,
                name="恶魔契约",
                rarity=TalentRarity.RARE,
                description="与恶魔签订契约，攻击力极强",
                effect=TalentEffect(attack=25, critical_damage=0.2)
            ),
            TalentData(
                id=105,
                name="龙族血脉",
                rarity=TalentRarity.RARE,
                description="拥有龙族血脉，全属性提升",
                effect=TalentEffect(attack=10, defense=10, health=10, mana=10)
            ),
        ],
        
        TalentRarity.EPIC: [
            TalentData(
                id=201,
                name="创世之力",
                rarity=TalentRarity.EPIC,
                description="获得创世之力，全属性极强",
                effect=TalentEffect(attack=20, defense=20, health=20, mana=20),
                max_level=3
            ),
            TalentData(
                id=202,
                name="命运编织",
                rarity=TalentRarity.EPIC,
                description="能够编织命运，幸运值极高",
                effect=TalentEffect(luck=30, critical_chance=0.15),
                max_level=2
            ),
            TalentData(
                id=203,
                name="永恒不朽",
                rarity=TalentRarity.EPIC,
                description="获得永恒不朽的能力",
                effect=TalentEffect(health=50, defense=30),
                max_level=1
            ),
            TalentData(
                id=204,
                name="混沌本源",
                rarity=TalentRarity.EPIC,
                description="掌握混沌本源力量",
                effect=TalentEffect(attack=30, critical_damage=0.3),
                max_level=2
            ),
        ]
    }
    
    # 稀有度权重
    RARITY_WEIGHTS: Dict[TalentRarity, int] = {
        TalentRarity.COMMON: 70,
        TalentRarity.RARE: 25,
        TalentRarity.EPIC: 5
    }
    
    def __init__(self, event_bus: Optional[EventBus] = None, max_talents: int = 3):
        """初始化天赋系统"""
        self.event_bus = event_bus
        self.max_talents = max_talents
        self.talents: List[Talent] = []
        
        # 已抽取的天赋ID记录（防止重复）
        self.drawn_talent_ids: set = set()
    
    def draw_random_talent(self) -> Optional[Talent]:
        """抽取随机天赋"""
        # 检查天赋数量限制
        if len(self.talents) >= self.max_talents:
            return None
        
        # 选择稀有度
        rarities = list(self.RARITY_WEIGHTS.keys())
        weights = list(self.RARITY_WEIGHTS.values())
        rarity = random.choices(rarities, weights=weights, k=1)[0]
        
        # 获取该稀有度的天赋列表
        available_talents = self.TALENT_POOL[rarity]
        
        # 过滤掉已经抽取的天赋
        available_talents = [t for t in available_talents if t.id not in self.drawn_talent_ids]
        
        # 如果所有天赋都已抽取，重置（除了已装备的）
        if not available_talents:
            self.drawn_talent_ids = {talent.id for talent in self.talents}
            available_talents = self.TALENT_POOL[rarity]
            available_talents = [t for t in available_talents if t.id not in self.drawn_talent_ids]
        
        # 随机选择天赋
        if not available_talents:
            return None
        
        talent_data = random.choice(available_talents)
        talent = Talent(talent_data)
        
        # 记录抽取
        self.drawn_talent_ids.add(talent.id)
        
        # 触发事件
        if self.event_bus:
            self.event_bus.publish(GameEvents.TALENT_DRAW, {
                'talent': talent,
                'player_talents': len(self.talents) + 1
            })
        
        return talent
    
    def add_talent(self, talent: Talent) -> bool:
        """添加天赋"""
        # 检查数量限制
        if len(self.talents) >= self.max_talents:
            return False
        
        # 检查是否重复
        for existing_talent in self.talents:
            if existing_talent.id == talent.id:
                # 已存在，尝试升级
                return existing_talent.level_up()
        
        # 添加新天赋
        self.talents.append(talent)
        return True
    
    def remove_talent(self, talent_id: int) -> bool:
        """移除天赋"""
        for i, talent in enumerate(self.talents):
            if talent.id == talent_id:
                self.talents.pop(i)
                self.drawn_talent_ids.discard(talent_id)
                return True
        return False
    
    def get_talent(self, talent_id: int) -> Optional[Talent]:
        """获取天赋"""
        for talent in self.talents:
            if talent.id == talent_id:
                return talent
        return None
    
    def get_active_talents(self) -> List[Talent]:
        """获取激活的天赋"""
        return [talent for talent in self.talents if talent.is_active]
    
    def get_total_effects(self) -> TalentEffect:
        """获取所有天赋的总效果"""
        total_effect = TalentEffect()
        
        for talent in self.get_active_talents():
            effect = talent.get_scaled_effect()
            
            # 累加所有效果
            for attr_name in TalentEffect.__annotations__.keys():
                if attr_name == 'description':
                    continue
                
                base_value = getattr(total_effect, attr_name)
                add_value = getattr(effect, attr_name)
                setattr(total_effect, attr_name, base_value + add_value)
        
        total_effect.description = f"总计 {len(self.talents)} 个天赋的效果"
        return total_effect
    
    def reset(self) -> None:
        """重置天赋系统"""
        self.talents.clear()
        self.drawn_talent_ids.clear()
    
    def can_draw_more(self) -> bool:
        """检查是否可以继续抽取"""
        return len(self.talents) < self.max_talents
    
    def get_talent_count(self) -> int:
        """获取天赋数量"""
        return len(self.talents)
    
    def get_available_slots(self) -> int:
        """获取可用天赋槽位"""
        return self.max_talents - len(self.talents)
    
    def serialize(self) -> Dict[str, Any]:
        """序列化天赋系统数据"""
        return {
            'max_talents': self.max_talents,
            'talents': [
                {
                    'id': talent.id,
                    'level': talent.level,
                    'is_active': talent.is_active
                }
                for talent in self.talents
            ],
            'drawn_talent_ids': list(self.drawn_talent_ids)
        }
    
    def deserialize(self, data: Dict[str, Any]) -> None:
        """反序列化天赋系统数据"""
        self.max_talents = data.get('max_talents', 3)
        self.talents = []
        self.drawn_talent_ids = set()
        
        # 需要天赋数据库来根据ID创建天赋
        # 这里简化处理
        for talent_data in data.get('talents', []):
            talent_id = talent_data.get('id')
            # 在实际应用中，需要从数据库查找天赋数据
            pass
        
        self.drawn_talent_ids = set(data.get('drawn_talent_ids', []))