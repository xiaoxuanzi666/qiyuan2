"""
游戏配置设置 - 优化版
"""
import pygame
import os
from pathlib import Path

class GameSettings:
    """游戏设置类"""
    
    # 窗口设置
    SCREEN_WIDTH = 800
    SCREEN_HEIGHT = 550
    FPS = 60
    GAME_TITLE = "起源"
    
    # 颜色定义
    COLORS = {
        'background': (15, 25, 45),
        'primary': (41, 128, 185),
        'secondary': (52, 152, 219),
        'accent': (230, 126, 34),
        'text': (236, 240, 241),
        'button_default': (44, 62, 80),
        'button_hover': (52, 73, 94),
        'button_text': (255, 255, 255),
        'logo': (255, 255, 255),
        'danger': (231, 76, 60),
        'warning': (241, 196, 15),
        'success': (46, 204, 113),
        'info': (52, 152, 219)
    }
    
    # 按钮设置
    BUTTON_WIDTH = 250
    BUTTON_HEIGHT = 60
    BUTTON_MARGIN = 20
    
    # 音量设置
    MUSIC_VOLUME = 0.5
    SOUND_VOLUME = 0.7
    
    # 玩家初始设置
    PLAYER_INITIAL_STATS = {
        'max_health': 10,
        'current_health': 10,
        'max_mana': 0,
        'current_mana': 0,
        'max_exp': 100,
        'current_exp': 0,
        'level': 1,
        'attack_power': 666
    }
    
    # 游戏配置
    MAX_TALENTS = 3
    INVINCIBLE_DURATION = 5000  # 5秒无敌
    INVINCIBLE_COOLDOWN = 10000  # 10秒冷却
    
    # 默认字体
    DEFAULT_FONT_NAME = 'simhei'
    
    @classmethod
    def get_screen_center(cls):
        """获取屏幕中心坐标"""
        return (cls.SCREEN_WIDTH // 2, cls.SCREEN_HEIGHT // 2)
    
    @classmethod
    def get_color(cls, color_name, default=None):
        """获取颜色"""
        return cls.COLORS.get(color_name, default or (255, 255, 255))