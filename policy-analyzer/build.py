#!/usr/bin/env python3
"""
构建脚本 - 生成政策分析系统exe
"""

import os
import sys
import subprocess
import shutil

def check_pyinstaller():
    """检查PyInstaller是否安装"""
    try:
        subprocess.run(['pyinstaller', '--version'], capture_output=True, check=True)
        print("[OK] PyInstaller 已安装")
        return True
    except:
        print("[X] PyInstaller 未安装，正在安装...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller'], check=True)
        print("[OK] PyInstaller 安装完成")
        return True

def clean():
    """清理旧构建"""
    dirs_to_clean = ['build', 'dist', '__pycache__']
    for d in dirs_to_clean:
        if os.path.exists(d):
            print(f"清理 {d}/")
            shutil.rmtree(d)

def build():
    """执行构建"""
    print("\n" + "=" * 50)
    print("开始构建exe文件...")
    print("=" * 50 + "\n")
    
    # 检查PyInstaller
    if not check_pyinstaller():
        print("[错误] PyInstaller安装失败")
        return False
    
    # 清理
    clean()
    
    # 执行构建
    print("\n执行 PyInstaller...")
    result = subprocess.run([
        'pyinstaller',
        '--clean',
        '--noconfirm',
        '--onedir',
        'main.py'
    ], capture_output=False)
    
    if result.returncode == 0:
        print("\n" + "=" * 50)
        print("构建成功!")
        print("=" * 50)
        print(f"\nexe位置: {os.path.abspath('dist/PolicyAnalyzer/PolicyAnalyzer.exe')}")
        print("\n运行程序后会自动打开浏览器访问 http://localhost:5000")
        return True
    else:
        print("\n[错误] 构建失败")
        return False

def main():
    print("政策文件分析系统 - 构建脚本")
    print("-" * 50)
    
    # 安装依赖
    print("\n安装Python依赖...")
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
    
    # 构建
    build()
    
    print("\n按回车键退出...")
    input()

if __name__ == '__main__':
    main()
