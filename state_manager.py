"""
游戏状态管理器 - 支持状态类架构（完整修复版）
"""
import pygame
from typing import Dict, Any, Optional, Type, List, Tuple
import importlib
import sys
from datetime import datetime


class GameState:
    """游戏状态基类"""
    
    def __init__(self, state_manager: 'StateManager', **kwargs):
        """初始化状态"""
        self.state_manager = state_manager
        self.name: str = ""
        self.is_active: bool = False
        self.data: Dict[str, Any] = kwargs
        
        # 组件引用 - 从state_manager中获取
        self.screen = state_manager.screen
        self.resource_manager = state_manager.resource_manager
        self.event_bus = state_manager.event_bus
        self.settings = state_manager.settings
        self.game_core = state_manager.game_core
        
        # 状态属性
        self.initialized: bool = False
        self.enter_time: Optional[float] = None
        
        print(f"创建状态: {self.__class__.__name__}") 
    
    def enter(self, data: Optional[Dict[str, Any]] = None) -> None:
        """进入状态时的初始化"""
        self.is_active = True
        if data:
            self.data.update(data)
        
        # 记录进入时间
        self.enter_time = pygame.time.get_ticks()
        
        # 确保只初始化一次
        if not self.initialized:
            self.initialize()
            self.initialized = True
        
        print(f"进入状态: {self.name}")
    
    def exit(self) -> None:
        """退出状态时的清理"""
        self.is_active = False
        
        # 计算状态持续时间
        if self.enter_time:
            duration = pygame.time.get_ticks() - self.enter_time
            print(f"退出状态: {self.name}, 持续时间: {duration:.2f}秒")
        else:
            print(f"退出状态: {self.name}")
    
    def initialize(self) -> None:
        """状态初始化（子类重写）"""
        pass
    
    def handle_event(self, event: pygame.event.Event) -> None:
        """处理事件（子类重写）"""
        pass
    
    def update(self, dt: int) -> None:
        """更新状态（子类重写）"""
        pass
    
    def render(self, surface: pygame.Surface) -> None:
        """渲染状态（子类重写）"""
        pass
    
    def on_pause(self) -> None:
        """状态暂停时调用"""
        print(f"状态暂停: {self.name}")
    
    def on_resume(self) -> None:
        """状态恢复时调用"""
        print(f"状态恢复: {self.name}")
    
    def get_state_info(self) -> Dict[str, Any]:
        """获取状态信息"""
        return {
            'name': self.name,
            'is_active': self.is_active,
            'data': self.data,
            'initialized': self.initialized,
            'enter_time': self.enter_time,
            'duration': pygame.time.get_ticks() - self.enter_time if self.enter_time else 0
        }


class StateManager:
    """游戏状态管理器 - 完整版"""
    
    def __init__(self, screen: pygame.Surface, resource_manager, event_bus, 
                 settings, game_core=None):
        """初始化状态管理器"""
        self.screen = screen
        self.resource_manager = resource_manager
        self.event_bus = event_bus
        self.settings = settings
        self.game_core = game_core
        
        # 状态管理
        self.states: Dict[str, Type[GameState]] = {}  # 状态类字典
        self.state_instances: Dict[str, GameState] = {}  # 状态实例缓存
        self.current_state: Optional[GameState] = None
        self.previous_state: Optional[GameState] = None
        self.state_stack: List[GameState] = []
        
        # 状态切换标志
        self.state_change_requested: bool = False
        self.next_state_name: Optional[str] = None
        self.next_state_data: Optional[Dict[str, Any]] = None
        
        # 状态历史（用于调试）
        self.state_history: List[str] = []
        
        # 状态统计
        self.state_enter_time: Dict[str, float] = {}
        self.total_update_time: Dict[str, float] = {}
        
        # 初始化
        self.register_all_states()
        self._setup_event_listeners()
        
        print("状态管理器初始化完成")

    def register_all_states(self) -> None:
        """注册所有游戏状态"""
        # 修正后的状态注册表（匹配实际的文件名和类名）
        state_registry = {
            'main_menu': {
                'module': 'game.ui.states.main_menu',
                'class': 'MainMenuState'
            },
            'new_game': {
                'module': 'game.ui.states.menu_new',  # 注意：文件名是menu_new.py
                'class': 'NewGameState'
            },
            'avatar_selection': {
                'module': 'game.ui.states.menu_avatar',  # 文件名是menu_avatar.py
                'class': 'AvatarSelectionState'
            },
            'game_main': {
                'module': 'game.ui.states.menu_game',  # 我们刚创建的menu_game.py
                'class': 'GameMainState'
            },
            'level_selection': {
                'module': 'game.ui.states.menu_level',  # 文件名是menu_level.py
                'class': 'LevelSelectionState'
            },
            'backpack': {
                'module': 'game.ui.states.menu_backpack',  # 文件名是menu_backpack.py
                'class': 'BackpackState'
            },
            'game_over': {
                'module': 'game.ui.states.menu_ending',  # 文件名是menu_ending.py
                'class': 'GameOverState'
            },
            'talent_draw': {
                'module': 'game.ui.states.talent_draw',  # 我们刚创建的talent_draw.py
                'class': 'TalentDrawState'
            }
        }
    
        # 动态导入并注册状态类（代码保持不变）
        for state_name, config in state_registry.items():
            module_name = config['module']
            class_name = config['class']
            
            try:
                # 动态导入模块
                if module_name in sys.modules:
                    module = sys.modules[module_name]
                else:
                    module = importlib.import_module(module_name)
                
                # 获取类
                state_class = getattr(module, class_name)
                
                # 注册状态类
                self.states[state_name] = state_class
                print(f"✓ 注册状态: {state_name}")
                
            except ModuleNotFoundError as e:
                print(f"✗ 模块未找到: {module_name} ({state_name}) - {e}")
            except AttributeError as e:
                print(f"✗ 类未找到: {class_name} in {module_name} ({state_name}) - {e}")
            except Exception as e:
                print(f"✗ 注册状态 {state_name} 失败: {e}")
    
    def register_state(self, state_name: str, state_class: Type[GameState]) -> None:
        """手动注册单个状态"""
        self.states[state_name] = state_class
        print(f"手动注册状态: {state_name}")
    
    def _setup_event_listeners(self) -> None:
        """设置事件监听器"""
        from game.core.event_bus import GameEvents
        
        # 状态切换事件
        self.event_bus.subscribe(GameEvents.CHANGE_SCREEN, self.on_change_screen)
        self.event_bus.subscribe(GameEvents.GO_BACK, self.on_go_back)
        
        # 游戏控制事件
        self.event_bus.subscribe(GameEvents.GAME_PAUSE, self.on_game_pause)
        self.event_bus.subscribe(GameEvents.GAME_RESUME, self.on_game_resume)
        
        print("状态管理器事件监听器已设置")
    
    def on_change_screen(self, data: Any) -> None:
        """处理界面切换事件"""
        if isinstance(data, dict):
            screen_name = data.get('screen')
            kwargs = data.get('kwargs', {})
            self.change_state(screen_name, kwargs)
        elif isinstance(data, str):
            self.change_state(data)
    
    def on_go_back(self, data: Any) -> None:
        """处理返回事件"""
        self.pop_state()
    
    def on_game_pause(self, data: Any) -> None:
        """处理游戏暂停"""
        if self.current_state:
            self.current_state.on_pause()
    
    def on_game_resume(self, data: Any) -> None:
        """处理游戏恢复"""
        if self.current_state:
            self.current_state.on_resume()
    
    def create_state_instance(self, state_name: str, **kwargs) -> Optional[GameState]:
        """创建状态实例"""
        if state_name not in self.states:
            print(f"错误: 状态 '{state_name}' 未注册")
            return None
        
        # 尝试从缓存中获取
        if state_name in self.state_instances:
            print(f"使用缓存的状态实例: {state_name}")
            instance = self.state_instances[state_name]
            instance.data.update(kwargs)
            return instance
        
        try:
            # 创建新实例
            state_class = self.states[state_name]
            instance = state_class(self, **kwargs)
            instance.name = state_name
            
            # 缓存实例
            self.state_instances[state_name] = instance
            
            print(f"创建状态实例: {state_name}")
            return instance
            
        except Exception as e:
            print(f"创建状态实例失败 {state_name}: {e}")
            return None
    
    def push_state(self, state_name: str, data: Optional[Dict[str, Any]] = None) -> bool:
        """推入新状态（当前状态暂停）"""
        # 创建新状态
        new_state = self.create_state_instance(state_name, **(data or {}))
        if not new_state:
            return False
        
        # 暂停当前状态
        if self.current_state:
            self.current_state.on_pause()
            self.state_stack.append(self.current_state)
        
        # 更新状态引用
        self.previous_state = self.current_state
        self.current_state = new_state
        
        # 进入新状态
        self.current_state.enter(data)
        
        # 记录历史
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.state_history.append(f"{timestamp} 推入: {state_name}")
        if len(self.state_history) > 50:  # 限制历史记录长度
            self.state_history.pop(0)
        
        print(f"推入状态: {state_name} (堆栈大小: {len(self.state_stack)})")
        return True
    
    def change_state(self, state_name: str, data: Optional[Dict[str, Any]] = None) -> None:
        """请求切换状态（立即执行）"""
        # 直接执行状态切换
        self.perform_state_change(state_name, data)
    
    def perform_state_change(self, state_name: str, data: Optional[Dict[str, Any]] = None) -> bool:
        """执行状态切换"""
        # 退出当前状态
        if self.current_state:
            self.current_state.exit()
        
        # 创建新状态
        new_state = self.create_state_instance(state_name, **(data or {}))
        if not new_state:
            # 如果失败，尝试恢复原状态
            if self.current_state:
                self.current_state.enter()
            return False
        
        # 更新状态引用
        self.previous_state = self.current_state
        self.current_state = new_state
        
        # 清空状态堆栈（因为不是推入操作）
        self.state_stack.clear()
        
        # 进入新状态
        self.current_state.enter(data)
        
        # 记录历史
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.state_history.append(f"{timestamp} 切换到: {state_name}")
        if len(self.state_history) > 50:
            self.state_history.pop(0)
        
        print(f"切换到状态: {state_name}")
        return True
    
    def pop_state(self) -> bool:
        """弹出当前状态（返回上一个状态）"""
        if not self.state_stack:
            print("状态堆栈为空，无法弹出")
            return False
        
        # 退出当前状态
        if self.current_state:
            self.current_state.exit()
        
        # 恢复上一个状态
        self.previous_state = self.current_state
        self.current_state = self.state_stack.pop()
        
        # 恢复状态
        if self.current_state:
            self.current_state.on_resume()
        
        # 记录历史
        timestamp = datetime.now().strftime("%H:%M:%S")
        prev_name = self.previous_state.name if self.previous_state else "None"
        curr_name = self.current_state.name if self.current_state else "None"
        self.state_history.append(f"{timestamp} 弹出: {prev_name} -> {curr_name}")
        
        print(f"弹出状态，返回: {curr_name}")
        return True
    
    def handle_events(self, events: List[pygame.event.Event]) -> None:
        """处理事件列表"""
        for event in events:
            self.handle_event(event)
    
    def handle_event(self, event: pygame.event.Event) -> None:
        """处理单个事件"""
        # 首先处理全局事件
        if event.type == pygame.QUIT:
            # 退出事件由主循环处理
            return
        elif event.type == pygame.VIDEORESIZE:
            # 处理窗口大小调整
            self.on_window_resize(event.size)
        
        # 将事件传递给当前状态
        if self.current_state and self.current_state.is_active:
            self.current_state.handle_event(event)
    
    def on_window_resize(self, size: Tuple[int, int]) -> None:
        """处理窗口大小调整"""
        print(f"窗口大小调整: {size}")
        
        # 更新设置中的屏幕尺寸
        self.settings.SCREEN_WIDTH = size[0]
        self.settings.SCREEN_HEIGHT = size[1]
        
        # 通知当前状态窗口大小已改变
        if self.current_state:
            # 可以添加一个专门的方法来处理窗口大小改变
            if hasattr(self.current_state, 'on_window_resize'):
                self.current_state.on_window_resize(size)
    
    def update(self) -> None:
        """更新当前状态"""
        if self.current_state and self.current_state.is_active:
            # 计算时间增量（毫秒）
            current_time = pygame.time.get_ticks()
            last_update_time = getattr(self, '_last_update_time', current_time)
            dt = current_time - last_update_time
            self._last_update_time = current_time
            
            # 记录状态更新时间
            state_name = self.current_state.name
            if state_name not in self.total_update_time:
                self.total_update_time[state_name] = 0
            self.total_update_time[state_name] += dt / 1000.0  # 转换为秒
            
            # 更新状态
            self.current_state.update(dt)
    
    def render(self) -> None:
        """渲染当前状态"""
        if self.current_state and self.current_state.is_active:
            self.current_state.render(self.screen)
    
    def get_current_state_name(self) -> str:
        """获取当前状态名称"""
        if self.current_state:
            return self.current_state.name
        return "None"
    
    def get_previous_state_name(self) -> str:
        """获取上一个状态名称"""
        if self.previous_state:
            return self.previous_state.name
        return "None"
    
    def get_state_names(self) -> List[str]:
        """获取所有已注册的状态名称"""
        return list(self.states.keys())
    
    def has_state(self, state_name: str) -> bool:
        """检查是否注册了某个状态"""
        return state_name in self.states
    
    def clear_state_cache(self, state_name: Optional[str] = None) -> None:
        """清空状态实例缓存"""
        if state_name:
            if state_name in self.state_instances:
                del self.state_instances[state_name]
                print(f"清空状态缓存: {state_name}")
        else:
            self.state_instances.clear()
            print("清空所有状态缓存")
    
    def clear_stack(self) -> None:
        """清空状态堆栈"""
        self.state_stack.clear()
        print("清空状态堆栈")
    
    def get_stack_size(self) -> int:
        """获取状态堆栈大小"""
        return len(self.state_stack)
    
    def get_state_info(self, state_name: str) -> Optional[Dict[str, Any]]:
        """获取状态信息"""
        if state_name in self.states:
            info = {
                'name': state_name,
                'class': self.states[state_name].__name__,
                'has_instance': state_name in self.state_instances
            }
            
            # 如果有实例，添加更多信息
            if state_name in self.state_instances:
                instance = self.state_instances[state_name]
                info.update(instance.get_state_info())
            
            return info
        return None
    
    def get_state_instance(self, state_name: str) -> Optional[GameState]:
        """获取状态实例"""
        return self.state_instances.get(state_name)
    
    def debug_info(self) -> Dict[str, Any]:
        """获取调试信息"""
        return {
            'current_state': self.get_current_state_name(),
            'previous_state': self.get_previous_state_name(),
            'stack_size': len(self.state_stack),
            'registered_states': len(self.states),
            'cached_instances': len(self.state_instances),
            'state_history': self.state_history[-10:] if self.state_history else [],
            'total_update_time': self.total_update_time
        }
    
    def print_debug_info(self) -> None:
        """打印调试信息"""
        info = self.debug_info()
        print("\n=== 状态管理器调试信息 ===")
        print(f"当前状态: {info['current_state']}")
        print(f"上一个状态: {info['previous_state']}")
        print(f"状态堆栈大小: {info['stack_size']}")
        print(f"已注册状态数: {info['registered_states']}")
        print(f"缓存实例数: {info['cached_instances']}")
        
        print("\n状态历史:")
        for entry in info['state_history']:
            print(f"  {entry}")
        
        if info['total_update_time']:
            print("\n状态总更新时间:")
            for state, time in info['total_update_time'].items():
                print(f"  {state}: {time:.2f}秒")
        print("==========================\n")
    
    def force_cleanup(self) -> None:
        """强制清理所有状态"""
        print("强制清理所有状态...")
        
        # 退出当前状态
        if self.current_state:
            self.current_state.exit()
        
        # 清理堆栈中的所有状态
        for state in self.state_stack:
            if state.is_active:
                state.exit()
        
        # 清理缓存中的所有状态
        for state_name, state in self.state_instances.items():
            if state.is_active:
                state.exit()
        
        # 清理缓存
        self.clear_state_cache()
        self.clear_stack()
        
        # 重置引用
        self.current_state = None
        self.previous_state = None
        
        # 清空历史
        self.state_history.clear()
        
        print("状态清理完成")
    
    def switch_to_main_menu(self) -> None:
        """切换到主菜单（快捷方法）"""
        self.change_state('main_menu')
    
    def switch_to_game(self) -> None:
        """切换到游戏主界面（快捷方法）"""
        self.change_state('game_main')
    
    def open_backpack(self) -> None:
        """打开背包界面（推入方式）"""
        self.push_state('backpack')