#!/usr/bin/env python3
"""
政策文件分析系统 - PyInstaller 入口 (带自动更新)
"""

import os
import sys
import webbrowser
import threading
import time

# 自动更新模块
def check_auto_update():
    """启动时检查更新"""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from backend.updater import check_update, VERSION
        
        print(f"当前版本: v{VERSION}")
        
        result = check_update()
        if result.get("has_update"):
            print(f"\n[提示] 发现新版本 v{result['latest']}")
            print("请到设置中点击'检查更新'进行升级")
        else:
            print("[提示] 当前已是最新版本")
    except:
        pass

def open_browser():
    """延迟打开浏览器"""
    time.sleep(2)
    webbrowser.open('http://localhost:5000')

def main():
    print("=" * 50)
    print("  政策文件分析系统 v1.0")
    print("=" * 50)
    
    # 获取资源目录
    if getattr(sys, 'frozen', False):
        application_path = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
        base_path = os.path.dirname(sys.executable)
    else:
        application_path = os.path.dirname(os.path.abspath(__file__))
        base_path = application_path
    
    os.chdir(base_path)
    
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('exports', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    
    # 启动时检查更新
    threading.Thread(target=check_auto_update, daemon=True).start()
    
    # 打开浏览器
    threading.Thread(target=open_browser, daemon=True).start()
    
    try:
        from backend.main import app
        
        print("\n服务启动中...")
        print("访问地址: http://localhost:5000")
        print("\n按 Ctrl+C 停止服务\n")
        
        app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
    
    except ImportError as e:
        print(f"\n错误: 缺少必要的依赖包")
        print(f"请重新安装依赖: pip install -r requirements.txt")
        input("\n按回车键退出...")
        sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\n服务已停止")
        sys.exit(0)

if __name__ == '__main__':
    main()
