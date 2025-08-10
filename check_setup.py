#!/usr/bin/env python3
"""
项目设置检查脚本
"""
import os
import sys
import subprocess
import json
from pathlib import Path

def check_python():
    """检查Python环境"""
    try:
        version = sys.version_info
        if version.major >= 3 and version.minor >= 8:
            print("✅ Python版本符合要求:", sys.version.split()[0])
            return True
        else:
            print("❌ Python版本过低，需要3.8+")
            return False
    except Exception as e:
        print("❌ Python检查失败:", str(e))
        return False

def check_node():
    """检查Node.js环境"""
    try:
        result = subprocess.run(['node', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            version = result.stdout.strip()
            print("✅ Node.js版本:", version)
            return True
        else:
            print("❌ Node.js未安装或不可用")
            return False
    except Exception as e:
        print("❌ Node.js检查失败:", str(e))
        return False

def check_directory_structure():
    """检查目录结构"""
    required_dirs = ['backend', 'frontend']
    required_files = [
        'backend/requirements.txt',
        'backend/main.py',
        'frontend/package.json',
        'frontend/src/App.js',
        '.env'  # 将在backend目录下检查
    ]
    
    all_good = True
    
    for dir_path in required_dirs:
        if os.path.isdir(dir_path):
            print(f"✅ 目录存在: {dir_path}")
        else:
            print(f"❌ 目录不存在: {dir_path}")
            all_good = False
    
    for file_path in required_files:
        if os.path.isfile(file_path):
            print(f"✅ 文件存在: {file_path}")
        else:
            print(f"❌ 文件不存在: {file_path}")
            all_good = False
    
    return all_good

def check_env_file():
    """检查环境变量文件"""
    env_file = 'backend/.env'
    if os.path.isfile(env_file):
        print("✅ 环境变量文件存在")
        with open(env_file, 'r') as f:
            content = f.read()
            if 'OPENAI_API_KEY=your_openai_api_key_here' in content:
                print("⚠️  请修改backend/.env文件中的OPENAI_API_KEY为你自己的API密钥")
            elif 'OPENAI_API_KEY=' in content and 'your_openai_api_key_here' not in content:
                print("✅ 环境变量已配置")
            else:
                print("⚠️  请检查环境变量配置")
        return True
    else:
        print("❌ 环境变量文件不存在")
        return False

def main():
    """主检查函数"""
    print("🔍 检查项目设置...\n")
    
    checks = [
        ("Python环境", check_python),
        ("Node.js环境", check_node),
        ("目录结构", check_directory_structure),
        ("环境变量", check_env_file),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n📋 检查{name}...")
        results.append((name, check_func()))
    
    print("\n" + "="*50)
    print("📊 检查结果总结:")
    
    for name, result in results:
        status = "通过" if result else "失败"
        print(f"  {name}: {status}")
    
    failed_checks = [name for name, result in results if not result]
    
    if not failed_checks:
        print("\n🎉 所有检查通过！项目已准备就绪。")
        print("\n下一步:")
        print("1. 编辑 backend/.env 文件，添加你的OpenAI API密钥")
        print("2. 运行 ./start.sh 启动项目")
        print("3. 打开 http://localhost:3000 开始使用")
    else:
        print(f"\n❌ 以下检查未通过: {', '.join(failed_checks)}")
        print("请根据上面的提示解决问题后再运行项目。")

if __name__ == "__main__":
    main()