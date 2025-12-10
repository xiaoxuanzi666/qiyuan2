"""
音频管理器
"""
import pygame
from typing import Dict, Optional, List,Any
from pathlib import Path
from .resource_loader import ResourceLoader, ResourceType, ResourceInfo
from .game_settings import GameSettings


class AudioManager(ResourceLoader):
    """音频管理器"""
    
    def __init__(self, assets_base_path: Optional[str] = None):
        super().__init__(assets_base_path)
        
        # 音频设置
        self.master_volume = GameSettings.SOUND_VOLUME
        self.music_volume = GameSettings.MUSIC_VOLUME
        self.sound_volume = GameSettings.SOUND_VOLUME
        
        # 音频缓存
        self.sound_cache: Dict[str, pygame.mixer.Sound] = {}
        self.music_tracks: Dict[str, str] = {}  # 音乐文件路径缓存
        
        # 当前播放的音乐
        self.current_music: Optional[str] = None
        self.music_fading = False
        
        # 初始化音频系统
        self._init_audio()
    
    def _init_audio(self) -> None:
        """初始化音频系统"""
        if not pygame.mixer.get_init():
            try:
                # 初始化混音器
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
                print(f"音频系统初始化: {pygame.mixer.get_num_channels()} 个声道")
            except pygame.error as e:
                print(f"音频系统初始化失败: {e}")
                self.audio_available = False
                return
        
        self.audio_available = True
        self.set_master_volume(self.master_volume)
    
    def set_master_volume(self, volume: float) -> None:
        """设置主音量"""
        self.master_volume = max(0.0, min(1.0, volume))
        if self.audio_available:
            pygame.mixer.music.set_volume(self.master_volume * self.music_volume)
    
    def set_music_volume(self, volume: float) -> None:
        """设置音乐音量"""
        self.music_volume = max(0.0, min(1.0, volume))
        if self.audio_available:
            pygame.mixer.music.set_volume(self.master_volume * self.music_volume)
    
    def set_sound_volume(self, volume: float) -> None:
        """设置音效音量"""
        self.sound_volume = max(0.0, min(1.0, volume))
        if self.audio_available:
            for sound in self.sound_cache.values():
                sound.set_volume(self.master_volume * self.sound_volume)
    
    def load_sound(self, key: str, force_reload: bool = False) -> Optional[pygame.mixer.Sound]:
        """加载音效"""
        # 检查缓存
        if not force_reload and key in self.sound_cache:
            return self.sound_cache[key]
        
        # 检查资源信息
        if key not in self.resources:
            print(f"错误: 音效 '{key}' 未注册")
            return None
        
        info = self.resources[key]
        
        # 检查文件是否存在
        if not Path(info.path).exists():
            print(f"错误: 音效文件不存在: {info.path}")
            return None
        
        try:
            # 加载音效
            sound = pygame.mixer.Sound(info.path)
            sound.set_volume(self.master_volume * self.sound_volume)
            
            # 缓存音效
            self.sound_cache[key] = sound
            info.loaded = True
            info.data = sound
            
            print(f"加载音效: {key} ({info.path})")
            return sound
            
        except pygame.error as e:
            print(f"加载音效失败 {key}: {e}")
            return None
    
    def load_music(self, key: str, file_path: Optional[str] = None) -> bool:
        """加载音乐文件"""
        if key in self.music_tracks:
            return True
        
        if file_path:
            full_path = self.get_full_path(file_path)
        elif key in self.resources:
            info = self.resources[key]
            full_path = info.path
        else:
            print(f"错误: 音乐 '{key}' 未注册")
            return False
        
        # 检查文件是否存在
        if not Path(full_path).exists():
            print(f"错误: 音乐文件不存在: {full_path}")
            return False
        
        self.music_tracks[key] = full_path
        print(f"加载音乐: {key} -> {full_path}")
        return True
    
    def play_sound(self, key: str, loops: int = 0, fade_ms: int = 0) -> Optional[pygame.mixer.Channel]:
        """播放音效"""
        if not self.audio_available:
            return None
        
        sound = self.load_sound(key)
        if sound is None:
            return None
        
        try:
            channel = sound.play(loops=loops, fade_ms=fade_ms)
            return channel
        except pygame.error as e:
            print(f"播放音效失败 {key}: {e}")
            return None
    
    def play_music(self, key: str, loops: int = -1, fade_ms: int = 0) -> bool:
        """播放音乐"""
        if not self.audio_available:
            return False
        
        if self.current_music == key:
            return True
        
        # 停止当前音乐
        if self.current_music and fade_ms > 0:
            self.fadeout_music(fade_ms)
        else:
            pygame.mixer.music.stop()
        
        # 加载新音乐
        if not self.load_music(key):
            return False
        
        try:
            pygame.mixer.music.load(self.music_tracks[key])
            if fade_ms > 0:
                pygame.mixer.music.play(loops=loops, fade_ms=fade_ms)
            else:
                pygame.mixer.music.play(loops=loops)
            
            self.current_music = key
            pygame.mixer.music.set_volume(self.master_volume * self.music_volume)
            
            print(f"播放音乐: {key}")
            return True
            
        except pygame.error as e:
            print(f"播放音乐失败 {key}: {e}")
            return False
    
    def stop_music(self, fade_ms: int = 0) -> None:
        """停止音乐"""
        if self.current_music:
            if fade_ms > 0:
                pygame.mixer.music.fadeout(fade_ms)
            else:
                pygame.mixer.music.stop()
            self.current_music = None
    
    def pause_music(self) -> None:
        """暂停音乐"""
        if self.current_music and pygame.mixer.music.get_busy():
            pygame.mixer.music.pause()
    
    def unpause_music(self) -> None:
        """恢复音乐"""
        if self.current_music:
            pygame.mixer.music.unpause()
    
    def fadeout_music(self, fade_ms: int = 1000) -> None:
        """淡出音乐"""
        if self.current_music and pygame.mixer.music.get_busy():
            pygame.mixer.music.fadeout(fade_ms)
            self.current_music = None
    
    def stop_all_sounds(self) -> None:
        """停止所有音效"""
        pygame.mixer.stop()
    
    def create_sound_sequence(self, sound_keys: List[str], delays: List[int]) -> Dict[str, Any]:
        """创建音效序列"""
        return {
            'sounds': sound_keys,
            'delays': delays,
            'current_index': 0,
            'last_play_time': 0,
            'playing': False
        }
    
    def update_sound_sequence(self, sequence: Dict[str, Any]) -> None:
        """更新音效序列"""
        if not sequence['playing']:
            return
        
        current_time = pygame.time.get_ticks()
        if current_time - sequence['last_play_time'] >= sequence['delays'][sequence['current_index']]:
            sound_key = sequence['sounds'][sequence['current_index']]
            self.play_sound(sound_key)
            
            sequence['current_index'] += 1
            sequence['last_play_time'] = current_time
            
            if sequence['current_index'] >= len(sequence['sounds']):
                sequence['playing'] = False
                sequence['current_index'] = 0
    
    def start_sound_sequence(self, sequence: Dict[str, Any]) -> None:
        """开始播放音效序列"""
        sequence['playing'] = True
        sequence['current_index'] = 0
        sequence['last_play_time'] = pygame.time.get_ticks()
    
    def cleanup(self) -> None:
        """清理音频资源"""
        self.stop_music()
        self.stop_all_sounds()
        self.sound_cache.clear()
        self.music_tracks.clear()
        super().cleanup()
        print("音频管理器已清理")