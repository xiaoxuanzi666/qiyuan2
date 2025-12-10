"""
背包系统 - 优化版
"""
import pygame
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum

class ItemRarity(Enum):
    """物品稀有度"""
    COMMON = "common"      # 白色
    UNCOMMON = "uncommon"  # 绿色
    RARE = "rare"         # 蓝色
    EPIC = "epic"         # 紫色
    LEGENDARY = "legendary" # 橙色

class ItemType(Enum):
    """物品类型"""
    WEAPON = "weapon"
    ARMOR = "armor"
    CONSUMABLE = "consumable"
    MATERIAL = "material"
    ACCESSORY = "accessory"
    QUEST = "quest"

class EquipmentSlot(Enum):
    """装备槽位"""
    WEAPON = "weapon"
    HELMET = "helmet"
    ARMOR = "armor"
    BOOTS = "boots"
    ACCESSORY_1 = "accessory1"
    ACCESSORY_2 = "accessory2"


@dataclass
class ItemData:
    """物品数据"""
    id: int
    name: str
    type: ItemType
    rarity: ItemRarity = ItemRarity.COMMON
    description: str = ""
    max_stack: int = 1
    icon_key: Optional[str] = None
    equip_slot: Optional[EquipmentSlot] = None
    stats: Dict[str, int] = None
    
    def __post_init__(self):
        if self.stats is None:
            self.stats = {}


class Item:
    """物品类"""
    
    def __init__(self, data: ItemData, count: int = 1):
        """初始化物品"""
        self.data = data
        self.count = min(count, data.max_stack)
        self.is_equipped = False
        self.icon: Optional[pygame.Surface] = None
    
    @property
    def id(self) -> int:
        return self.data.id
    
    @property
    def name(self) -> str:
        return self.data.name
    
    @property
    def type(self) -> ItemType:
        return self.data.type
    
    @property
    def rarity(self) -> ItemRarity:
        return self.data.rarity
    
    @property
    def description(self) -> str:
        return self.data.description
    
    @property
    def equip_slot(self) -> Optional[EquipmentSlot]:
        return self.data.equip_slot
    
    @property
    def stats(self) -> Dict[str, int]:
        return self.data.stats.copy()
    
    def can_stack_with(self, other: 'Item') -> bool:
        """检查是否可以堆叠"""
        return (self.id == other.id and 
                self.type in [ItemType.CONSUMABLE, ItemType.MATERIAL])
    
    def is_equipable(self) -> bool:
        """检查是否可装备"""
        return self.equip_slot is not None
    
    def get_rarity_color(self) -> Tuple[int, int, int]:
        """获取稀有度颜色"""
        colors = {
            ItemRarity.COMMON: (200, 200, 200),      # 白色
            ItemRarity.UNCOMMON: (0, 255, 0),        # 绿色
            ItemRarity.RARE: (0, 100, 255),         # 蓝色
            ItemRarity.EPIC: (180, 0, 255),         # 紫色
            ItemRarity.LEGENDARY: (255, 165, 0)     # 橙色
        }
        return colors.get(self.rarity, (200, 200, 200))
    
    def load_icon(self, resource_manager) -> None:
        """加载图标"""
        if self.data.icon_key:
            self.icon = resource_manager.get_image(self.data.icon_key)
    
    def draw_icon(self, surface: pygame.Surface, x: int, y: int, size: int = 48) -> None:
        """绘制物品图标"""
        # 绘制背景框
        color = self.get_rarity_color()
        pygame.draw.rect(surface, color, (x, y, size, size), 2)
        
        # 绘制图标
        if self.icon:
            scaled_icon = pygame.transform.scale(self.icon, (size-4, size-4))
            surface.blit(scaled_icon, (x+2, y+2))
        else:
            # 绘制占位符
            pygame.draw.rect(surface, (50, 50, 50), (x+2, y+2, size-4, size-4))
            
            # 绘制物品名称首字母
            font = pygame.font.Font(None, 20)
            text = font.render(self.name[0], True, (255, 255, 255))
            text_rect = text.get_rect(center=(x + size//2, y + size//2))
            surface.blit(text, text_rect)
        
        # 显示数量（如果可堆叠）
        if self.count > 1 and self.data.max_stack > 1:
            font = pygame.font.Font(None, 16)
            count_text = font.render(str(self.count), True, (255, 255, 255))
            surface.blit(count_text, (x + size - 15, y + size - 15))


class Backpack:
    """背包类"""
    
    def __init__(self, capacity: int = 30):
        """初始化背包"""
        self.capacity = capacity
        self.items: List[Item] = []
        self.equipped_items: Dict[EquipmentSlot, Optional[Item]] = {
            EquipmentSlot.WEAPON: None,
            EquipmentSlot.HELMET: None,
            EquipmentSlot.ARMOR: None,
            EquipmentSlot.BOOTS: None,
            EquipmentSlot.ACCESSORY_1: None,
            EquipmentSlot.ACCESSORY_2: None
        }
        
        # 初始化一些默认物品
        self._initialize_default_items()
    
    def _initialize_default_items(self) -> None:
        """初始化默认物品"""
        default_items = [
            ItemData(1, "木剑", ItemType.WEAPON, ItemRarity.COMMON, 
                    "新手木剑", equip_slot=EquipmentSlot.WEAPON,
                    stats={"attack": 5}),
            ItemData(2, "布衣", ItemType.ARMOR, ItemRarity.COMMON,
                    "新手布衣", equip_slot=EquipmentSlot.ARMOR,
                    stats={"defense": 3}),
            ItemData(3, "草鞋", ItemType.ARMOR, ItemRarity.COMMON,
                    "新手草鞋", equip_slot=EquipmentSlot.BOOTS,
                    stats={"speed": 1}),
            ItemData(4, "治疗药水", ItemType.CONSUMABLE, ItemRarity.COMMON,
                    "恢复50点生命值", max_stack=99),
            ItemData(5, "魔力药水", ItemType.CONSUMABLE, ItemRarity.COMMON,
                    "恢复30点魔法值", max_stack=99),
        ]
        
        for item_data in default_items:
            self.add_item(Item(item_data))
    
    def add_item(self, item: Item) -> bool:
        """添加物品到背包"""
        # 检查是否已满
        if len(self.items) >= self.capacity:
            return False
        
        # 尝试堆叠
        if item.type in [ItemType.CONSUMABLE, ItemType.MATERIAL]:
            for existing_item in self.items:
                if existing_item.can_stack_with(item):
                    space_available = existing_item.data.max_stack - existing_item.count
                    if space_available > 0:
                        amount_to_add = min(item.count, space_available)
                        existing_item.count += amount_to_add
                        item.count -= amount_to_add
                        
                        if item.count <= 0:
                            return True
        
        # 添加新物品（如果还有剩余）
        if item.count > 0:
            self.items.append(item)
            return True
        
        return False
    
    def remove_item(self, item_index: int, count: int = 1) -> bool:
        """移除物品"""
        if not (0 <= item_index < len(self.items)):
            return False
        
        item = self.items[item_index]
        
        if item.count > count:
            item.count -= count
        else:
            # 如果已装备，先卸下
            if item.is_equipped:
                self.unequip_item_by_index(item_index)
            
            self.items.pop(item_index)
        
        return True
    
    def get_item(self, item_index: int) -> Optional[Item]:
        """获取物品"""
        if 0 <= item_index < len(self.items):
            return self.items[item_index]
        return None
    
    def equip_item(self, item_index: int) -> bool:
        """装备物品"""
        item = self.get_item(item_index)
        if not item or not item.is_equipable():
            return False
        
        slot = item.equip_slot
        if not slot:
            return False
        
        # 卸下当前装备
        current_equipped = self.equipped_items[slot]
        if current_equipped:
            current_equipped.is_equipped = False
        
        # 装备新物品
        self.equipped_items[slot] = item
        item.is_equipped = True
        
        return True
    
    def unequip_item(self, slot: EquipmentSlot) -> bool:
        """卸下装备"""
        item = self.equipped_items[slot]
        if not item:
            return False
        
        item.is_equipped = False
        self.equipped_items[slot] = None
        return True
    
    def unequip_item_by_index(self, item_index: int) -> bool:
        """通过索引卸下装备"""
        item = self.get_item(item_index)
        if not item or not item.is_equipped:
            return False
        
        # 查找装备槽位
        for slot, equipped_item in self.equipped_items.items():
            if equipped_item == item:
                return self.unequip_item(slot)
        
        return False
    
    def get_equipment_stats(self) -> Dict[str, int]:
        """获取装备总属性"""
        total_stats = {}
        
        for item in self.equipped_items.values():
            if item and item.stats:
                for stat, value in item.stats.items():
                    total_stats[stat] = total_stats.get(stat, 0) + value
        
        return total_stats
    
    def use_consumable(self, item_index: int) -> bool:
        """使用消耗品"""
        item = self.get_item(item_index)
        if not item or item.type != ItemType.CONSUMABLE:
            return False
        
        # 使用消耗品
        # 这里可以根据物品ID执行不同的效果
        
        # 减少数量
        return self.remove_item(item_index, 1)
    
    def find_item_by_id(self, item_id: int) -> Optional[int]:
        """查找物品索引"""
        for i, item in enumerate(self.items):
            if item.id == item_id:
                return i
        return None
    
    def get_free_space(self) -> int:
        """获取剩余空间"""
        return self.capacity - len(self.items)
    
    def is_full(self) -> bool:
        """检查背包是否已满"""
        return len(self.items) >= self.capacity
    
    def sort_by_type(self) -> None:
        """按类型排序"""
        type_order = {
            ItemType.WEAPON: 0,
            ItemType.ARMOR: 1,
            ItemType.ACCESSORY: 2,
            ItemType.CONSUMABLE: 3,
            ItemType.MATERIAL: 4,
            ItemType.QUEST: 5
        }
        
        self.items.sort(key=lambda x: (type_order.get(x.type, 99), x.rarity.value, x.name))
    
    def serialize(self) -> Dict[str, Any]:
        """序列化背包数据"""
        return {
            'capacity': self.capacity,
            'items': [
                {
                    'id': item.id,
                    'count': item.count,
                    'is_equipped': item.is_equipped
                }
                for item in self.items
            ],
            'equipped_items': {
                slot.value: (item.id if item else None)
                for slot, item in self.equipped_items.items()
            }
        }
    
    def deserialize(self, data: Dict[str, Any], item_database) -> None:
        """反序列化背包数据"""
        # 需要item_database来根据ID创建物品
        # 这里简化处理
        pass