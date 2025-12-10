"""
游戏启动器 - 简化版
功能：直接启动 main.py，不做复杂检查
"""

import os
import sys
import subprocess

def print_banner():
    """打印启动横幅"""
    print("=" * 40)
    print("      《起源》游戏启动器")
    print("=" * 40)
    print("版本: 简化版")
    print("功能: 直接启动游戏")
    print("-" * 40)

def check_main_file():
    """检查主文件是否存在"""
    if not os.path.exists("main.py"):
        print("错误: 未找到 main.py 文件")
        print("请确保 main.py 与启动器在同一目录下")
        return False
    return True

def run_game_simple():
    """直接运行游戏"""
    print("正在启动游戏...")
    print("-" * 30)
    
    try:
        # 直接运行main.py
        process = subprocess.run(
            [sys.executable, "main.py"],
            check=False  # 不检查返回码，让游戏自己处理
        )
        
        print("-" * 30)
        if process.returncode == 0:
            print("游戏正常退出")
        else:
            print(f"游戏退出，返回码: {process.returncode}")
        
        return True
        
    except FileNotFoundError:
        print("错误: 找不到Python解释器")
        return False
    except Exception as e:
        print(f"启动失败: {e}")
        return False

def main():
    """主函数"""
    print_banner()
    
    # 简单检查主文件
    if not check_main_file():
        input("\n按回车键退出...")
        return
    
    # 直接运行游戏
    run_game_simple()
    
    input("\n按回车键退出...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n启动被中断")
    except Exception as e:
        print(f"\n发生错误: {e}")
        input("按回车键退出...")