# -*- coding: utf-8 -*-
"""
SmarPair 马甲包资源迁移脚本 - 使用移动策略（保持资源名称不变）
将主包冲突资源移动到默认马甲包，但保持原始资源名称
"""

import sys
import time
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent))

from main import FlavorMigrator

def main():
    print("🚀 开始迁移 SmarPair 马甲包资源（移动策略 - 保持名称不变）...")
    print("=" * 70)
    
    project_path = r"C:\workspace\FitPro2_GooglePlay2\app"
    flavor_name = "SmarPair"
    default_flavor = "fitPro"
    
    try:
        # 创建迁移器实例
        print("📦 创建迁移器实例...")
        migrator = FlavorMigrator(project_path, 'INFO')
        print("✅ 迁移器创建成功")
        
        # 检查资源冲突
        print(f"\n🔍 检查马甲包 '{flavor_name}' 的资源冲突...")
        conflicts = migrator.check_conflicts(flavor_name)
        
        print(f"发现 {conflicts['total']} 个资源冲突:")
        for i, conflict in enumerate(conflicts['conflicts'], 1):
            print(f"  {i:2d}. {conflict['resource_type']}/{conflict['resource_name']} (严重程度: {conflict['severity']})")
        
        if conflicts['total'] == 0:
            print("ℹ️ 未发现资源冲突，无需迁移")
            return
        
        # 确认迁移
        print(f"\n⚠️ 即将将 {conflicts['total']} 个主包资源移动到默认马甲包 '{default_flavor}'")
        print("这将修改以下类型的资源:")
        resource_types = set(conflict['resource_type'] for conflict in conflicts['conflicts'])
        for resource_type in sorted(resource_types):
            count = sum(1 for c in conflicts['conflicts'] if c['resource_type'] == resource_type)
            print(f"  - {resource_type}: {count} 个")
        
        print(f"\n移动策略说明:")
        print(f"  - 主包资源将移动到: src/{default_flavor}/res/")
        print(f"  - 资源名称保持不变: 不添加任何前缀或后缀")
        print(f"  - 业务代码保持不变: 不修改任何代码引用")
        print(f"  - Android 构建系统会自动处理马甲包资源优先级")
        
        response = input("\n是否继续执行迁移? (y/N): ").strip().lower()
        if response != 'y':
            print("❌ 迁移已取消")
            return
        
        # 执行迁移
        print(f"\n🔄 开始执行迁移...")
        start_time = time.time()
        
        result = migrator.migrate_flavor_by_moving(flavor_name, default_flavor)
        
        end_time = time.time()
        duration = end_time - start_time
        
        if result['success']:
            print("\n✅ 迁移成功完成!")
            print(f"⏱️ 耗时: {duration:.2f} 秒")
            print(f"📁 备份路径: {result['backup_path']}")
            print(f"📊 报告路径: {result['report_path']}")
            print(f"🔄 移动资源: {result['moved_count']} 个")
            print(f"📦 默认马甲包: {result['default_flavor']}")
            print(f"📝 更新文件: {len(result['gradle_updated'])} 个")
            
            print("\n📋 更新的文件:")
            for file_path in result['gradle_updated']:
                print(f"  - {file_path}")
                
            print(f"\n✨ 重要说明:")
            print(f"  - 所有资源名称保持原始状态")
            print(f"  - 业务代码无需修改")
            print(f"  - Android 构建系统会自动处理资源优先级")
        else:
            print(f"\n❌ 迁移失败: {result['message']}")
            return
        
        # 验证迁移结果
        print(f"\n🔍 验证迁移结果...")
        verify_conflicts = migrator.check_conflicts(flavor_name)
        if verify_conflicts['total'] == 0:
            print("✅ 验证通过：所有资源冲突已解决")
        else:
            print(f"⚠️ 仍有 {verify_conflicts['total']} 个资源冲突未解决")
            for conflict in verify_conflicts['conflicts']:
                print(f"  - {conflict['resource_type']}/{conflict['resource_name']}")
        
        print("\n" + "=" * 70)
        print("🎉 SmarPair 马甲包资源迁移完成（移动策略 - 保持名称不变）!")
        print(f"📦 主包资源已移动到: src/{default_flavor}/res/")
        print(f"🏷️ 所有资源名称保持原始状态")
        print(f"💻 业务代码无需修改")
        
    except Exception as e:
        print(f"\n❌ 迁移过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
