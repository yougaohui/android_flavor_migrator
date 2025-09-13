# -*- coding: utf-8 -*-
"""
Android 马甲包资源迁移框架使用示例
"""

from main import FlavorMigrator

def main():
    print("🚀 Android 马甲包资源迁移框架使用示例")
    print("=" * 50)
    
    # 1. 创建迁移器实例
    print("1. 创建迁移器实例...")
    migrator = FlavorMigrator('examples/sample_project')
    print("✅ 迁移器创建成功")
    
    # 2. 检查资源冲突
    print("\n2. 检查马甲包 'premium' 的资源冲突...")
    conflicts = migrator.check_conflicts('premium')
    print(f"发现 {conflicts['total']} 个资源冲突:")
    
    for i, conflict in enumerate(conflicts['conflicts'], 1):
        print(f"  {i}. {conflict['resource_type']}/{conflict['resource_name']} (严重程度: {conflict['severity']})")
    
    # 3. 执行资源迁移
    if conflicts['total'] > 0:
        print(f"\n3. 执行资源迁移（添加 'premium_' 前缀）...")
        result = migrator.migrate_flavor('premium', prefix='premium_')
        
        if result['success']:
            print("✅ 迁移成功!")
            print(f"📁 备份路径: {result['backup_path']}")
            print(f"📊 报告路径: {result['report_path']}")
            print(f"🔄 重命名资源: {result['renamed_count']} 个")
            print(f"📝 更新文件: {len(result['gradle_updated'])} 个")
        else:
            print(f"❌ 迁移失败: {result['message']}")
    else:
        print("ℹ️ 未发现资源冲突，无需迁移")
    
    print("\n" + "=" * 50)
    print("🎉 示例运行完成!")

if __name__ == '__main__':
    main()
