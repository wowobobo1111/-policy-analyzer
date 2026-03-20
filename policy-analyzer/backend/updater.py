#!/usr/bin/env python3
"""
政策文件分析系统 - 自动更新模块
"""

import os
import sys
import json
import subprocess
import requests
import shutil
from pathlib import Path


VERSION = "1.0.0"
UPDATE_URL = "https://api.github.com/repos/YOUR_USERNAME/policy-analyzer/releases/latest"


def check_update():
    """检查更新"""
    try:
        response = requests.get(UPDATE_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            latest_version = data.get("tag_name", "v1.0.0").lstrip("v")
            
            if compare_versions(latest_version, VERSION) > 0:
                return {
                    "has_update": True,
                    "current": VERSION,
                    "latest": latest_version,
                    "download_url": data.get("assets")[0].get("browser_download_url") if data.get("assets") else None,
                    "release_notes": data.get("body", "")
                }
        return {"has_update": False, "current": VERSION, "latest": VERSION}
    except Exception as e:
        return {"has_update": False, "error": str(e)}


def compare_versions(v1, v2):
    """比较版本号"""
    def parse(v):
        return [int(x) for x in v.split(".")]
    return (parse(v1) > parse(v2)) - (parse(v1) < parse(v2))


def download_update(url, progress_callback=None):
    """下载更新"""
    try:
        response = requests.get(url, stream=True, timeout=30)
        total_size = int(response.headers.get('content-length', 0))
        
        update_dir = Path(__file__).parent / "updates"
        update_dir.mkdir(exist_ok=True)
        
        temp_file = update_dir / "PolicyAnalyzer_new.exe"
        
        downloaded = 0
        with open(temp_file, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if progress_callback and total_size:
                        progress_callback(downloaded / total_size * 100)
        
        return str(temp_file)
    except Exception as e:
        raise Exception(f"下载失败: {str(e)}")


def apply_update(new_exe_path):
    """应用更新"""
    try:
        current_exe = sys.executable
        update_dir = Path(__file__).parent / "updates"
        batch_file = update_dir / "update.bat"
        
        batch_content = f'''@echo off
timeout /t 2 /nobreak >nul
copy /y "{new_exe_path}" "{current_exe}"
del "{new_exe_path}"
start "" "{current_exe}"
del "%~f0"
'''
        with open(batch_file, 'w', encoding='utf-8') as f:
            f.write(batch_content)
        
        subprocess.Popen(str(batch_file), shell=True)
        return True
    except Exception as e:
        raise Exception(f"更新失败: {str(e)}")


def check_and_update(show_ui_func=None):
    """检查并更新"""
    result = check_update()
    
    if result.get("error"):
        if show_ui_func:
            show_ui_func(f"检查更新失败: {result['error']}")
        return False
    
    if result.get("has_update"):
        if show_ui_func:
            message = f"发现新版本 v{result['latest']}！\n当前版本: v{result['current']}\n\n是否立即更新？"
            if show_ui_func(message, is_confirm=True):
                try:
                    if show_ui_func:
                        show_ui_func("正在下载更新...")
                    
                    new_exe = download_update(result["download_url"], 
                                            lambda p: show_ui_func(f"下载进度: {p:.1f}%") if show_ui_func else None)
                    
                    if show_ui_func:
                        show_ui_func("正在安装更新...")
                    
                    apply_update(new_exe)
                    
                    if show_ui_func:
                        show_ui_func("更新完成！程序将重启...")
                    
                    return True
                except Exception as e:
                    if show_ui_func:
                        show_ui_func(f"更新失败: {str(e)}")
                    return False
        return False
    
    if show_ui_func:
        show_ui_func("当前已是最新版本")
    return False


if __name__ == "__main__":
    print(f"当前版本: v{VERSION}")
    result = check_update()
    print(json.dumps(result, indent=2, ensure_ascii=False))
