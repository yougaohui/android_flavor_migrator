# -*- coding: utf-8 -*-
"""
简单的框架测试
"""

from main import FlavorMigrator

def main():
    print("🚀 测试 Android 马甲包资源迁移框架...")
    
    try:
        # 创建迁移器实例
        migrator = FlavorMigrator('examples/sample_project')
        print("✅ 迁移器创建成功")
        
        # 检查资源冲突
        conflicts = migrator.check_conflicts('premium')
        print(f"🔍 发现 {conflicts['total']} 个资源冲突")
        
        for conflict in conflicts['conflicts']:
            print(f"  - {conflict['resource_type']}/{conflict['resource_name']}")
        
        if conflicts['total'] > 0:
            print("✅ 框架功能正常，可以检测到资源冲突")
        else:
            print("ℹ️ 未发现资源冲突")
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
