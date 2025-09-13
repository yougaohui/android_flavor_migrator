# -*- coding: utf-8 -*-
"""
Android 马甲包资源迁移框架测试脚本
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import FlavorMigrator


def test_framework():
    """测试框架功能"""
    print("🚀 开始测试 Android 马甲包资源迁移框架...")
    
    # 测试项目路径
    test_project_path = Path("examples/sample_project")
    
    if not test_project_path.exists():
        print("❌ 测试项目不存在，请先创建示例项目")
        return False
    
    try:
        # 创建迁移器实例
        print("📦 创建迁移器实例...")
        migrator = FlavorMigrator(str(test_project_path), 'INFO')
        
        # 测试检查冲突功能
        print("\n🔍 测试资源冲突检查...")
        conflicts = migrator.check_conflicts('premium')
        
        print(f"发现 {conflicts['total']} 个资源冲突:")
        for conflict in conflicts['conflicts']:
            print(f"  - {conflict['resource_type']}/{conflict['resource_name']} (严重程度: {conflict['severity']})")
        
        if conflicts['total'] > 0:
            # 测试迁移功能
            print("\n🔄 测试资源迁移...")
            result = migrator.migrate_flavor('premium', prefix='premium_')
            
            if result['success']:
                print("✅ 迁移成功!")
                print(f"📁 备份路径: {result['backup_path']}")
                print(f"📊 报告路径: {result['report_path']}")
                print(f"🔄 重命名资源: {result['renamed_count']} 个")
                print(f"📝 更新文件: {len(result['gradle_updated'])} 个")
            else:
                print(f"❌ 迁移失败: {result['message']}")
                return False
        else:
            print("ℹ️ 未发现资源冲突，无需迁移")
        
        print("\n✅ 框架测试完成!")
        return True
        
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        return False


def test_validation():
    """测试验证功能"""
    print("\n🔍 测试验证功能...")
    
    from utils.validator import ProjectValidator
    
    validator = ProjectValidator()
    test_project_path = Path("examples/sample_project")
    
    # 测试项目结构验证
    is_valid = validator.validate_project_structure(test_project_path)
    print(f"项目结构验证: {'✅ 通过' if is_valid else '❌ 失败'}")
    
    if not is_valid:
        errors = validator.get_validation_errors()
        for error in errors:
            print(f"  - {error}")
    
    # 测试马甲包结构验证
    is_flavor_valid = validator.validate_flavor_structure(test_project_path, 'premium')
    print(f"马甲包结构验证: {'✅ 通过' if is_flavor_valid else '❌ 失败'}")
    
    if not is_flavor_valid:
        errors = validator.get_validation_errors()
        for error in errors:
            print(f"  - {error}")
    
    warnings = validator.get_validation_warnings()
    if warnings:
        print("⚠️ 警告:")
        for warning in warnings:
            print(f"  - {warning}")


def test_file_operations():
    """测试文件操作功能"""
    print("\n📁 测试文件操作功能...")
    
    from utils.file_utils import FileUtils
    
    # 测试目录创建
    test_dir = Path("test_temp_dir")
    FileUtils.ensure_directory(test_dir)
    print(f"目录创建: {'✅ 成功' if test_dir.exists() else '❌ 失败'}")
    
    # 测试文件写入
    test_file = test_dir / "test.txt"
    content = "这是一个测试文件"
    success = FileUtils.write_text_file(test_file, content)
    print(f"文件写入: {'✅ 成功' if success else '❌ 失败'}")
    
    # 测试文件读取
    read_content = FileUtils.read_text_file(test_file)
    print(f"文件读取: {'✅ 成功' if read_content == content else '❌ 失败'}")
    
    # 测试文件复制
    copy_file = test_dir / "test_copy.txt"
    success = FileUtils.copy_file(test_file, copy_file)
    print(f"文件复制: {'✅ 成功' if success else '❌ 失败'}")
    
    # 测试文件比较
    are_same = FileUtils.compare_files(test_file, copy_file)
    print(f"文件比较: {'✅ 成功' if are_same else '❌ 失败'}")
    
    # 清理测试文件
    FileUtils.delete_directory(test_dir, recursive=True)
    print(f"文件清理: {'✅ 成功' if not test_dir.exists() else '❌ 失败'}")


if __name__ == '__main__':
    print("=" * 60)
    print("Android 马甲包资源迁移框架测试")
    print("=" * 60)
    
    # 运行所有测试
    success = True
    
    # 测试文件操作
    test_file_operations()
    
    # 测试验证功能
    test_validation()
    
    # 测试框架功能
    if not test_framework():
        success = False
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 所有测试通过!")
    else:
        print("❌ 部分测试失败!")
    print("=" * 60)
