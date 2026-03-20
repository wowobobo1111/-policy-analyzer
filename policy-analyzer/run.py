#!/usr/bin/env python3
"""
政策文件分析系统 - 启动脚本
"""

import os
import sys

def main():
    print("=" * 50)
    print("  政策文件分析系统 v1.0")
    print("=" * 50)
    
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('exports', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    
    try:
        from backend.main import app
        print("\n启动服务...")
        print("访问地址: http://localhost:5000")
        print("\n按 Ctrl+C 停止服务\n")
        
        app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
    
    except ImportError as e:
        print(f"\n错误: 缺少必要的依赖包")
        print(f"请运行: pip install -r requirements.txt")
        print(f"\n详细信息: {e}")
        sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\n服务已停止")
        sys.exit(0)

if __name__ == '__main__':
    main()
