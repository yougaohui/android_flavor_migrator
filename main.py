# -*- coding: utf-8 -*-
"""
Android 马甲包资源迁移框架主程序入口
"""

import os
import sys
import argparse
from pathlib import Path
from typing import List, Optional

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import PROJECT_NAME, VERSION, ERROR_MESSAGES, SUCCESS_MESSAGES
from core.resource_scanner import ResourceScanner
from core.resource_renamer import ResourceRenamer
from core.resource_mover import ResourceMover
from core.gradle_updater import GradleUpdater
from core.report_generator import ReportGenerator
from utils.logger import setup_logger
from utils.validator import ProjectValidator


class FlavorMigrator:
    """马甲包资源迁移器主类"""
    
    def __init__(self, project_path: str, log_level: str = 'INFO'):
        """
        初始化迁移器
        
        Args:
            project_path: Android 项目路径
            log_level: 日志级别
        """
        self.project_path = Path(project_path)
        self.logger = setup_logger('FlavorMigrator', log_level)
        self.validator = ProjectValidator()
        
        # 初始化核心组件
        self.scanner = ResourceScanner(self.project_path, self.logger)
        self.renamer = ResourceRenamer(self.project_path, self.logger)
        self.mover = ResourceMover(self.project_path, self.logger)
        self.gradle_updater = GradleUpdater(self.project_path, self.logger)
        self.report_generator = ReportGenerator(self.project_path, self.logger)
    
    def check_conflicts(self, flavor_name: str) -> dict:
        """
        检查资源冲突
        
        Args:
            flavor_name: 马甲包名称
            
        Returns:
            冲突信息字典
        """
        self.logger.info(f"开始检查马甲包 '{flavor_name}' 的资源冲突...")
        
        # 验证项目结构
        if not self.validator.validate_project_structure(self.project_path):
            raise ValueError(ERROR_MESSAGES['project_not_found'].format(path=self.project_path))
        
        # 扫描资源冲突
        conflicts = self.scanner.scan_conflicts(flavor_name)
        
        if not conflicts:
            self.logger.info(ERROR_MESSAGES['no_conflicts'])
            return {'conflicts': [], 'total': 0}
        
        self.logger.info(SUCCESS_MESSAGES['conflicts_found'].format(count=len(conflicts)))
        return {'conflicts': conflicts, 'total': len(conflicts)}
    
    def migrate_flavor_by_moving(self, flavor_name: str, default_flavor: str = 'fitPro') -> dict:
        """
        通过移动主包资源到默认马甲包来解决冲突
        
        Args:
            flavor_name: 马甲包名称
            default_flavor: 默认马甲包名称
            
        Returns:
            迁移结果字典
        """
        self.logger.info(f"开始通过移动主包资源解决马甲包 '{flavor_name}' 的资源冲突（保持资源名称不变）...")
        
        # 检查冲突
        conflicts_info = self.check_conflicts(flavor_name)
        if conflicts_info['total'] == 0:
            return {'success': True, 'message': '无需迁移，未发现资源冲突'}
        
        # 跳过备份（用户有版本控制）
        self.logger.info("跳过备份步骤（用户有版本控制）")
        
        try:
            # 移动主包冲突资源到默认马甲包
            move_results = self.mover.move_conflicting_resources(conflicts_info['conflicts'])
            
            # 更新 Gradle 配置
            gradle_results = self.gradle_updater.update_gradle_files(
                flavor_name, move_results['moved_resources']
            )
            
            # 生成迁移报告
            report_path = self.report_generator.generate_migration_report(
                flavor_name, conflicts_info, move_results, gradle_results
            )
            
            self.logger.info(SUCCESS_MESSAGES['migration_complete'])
            return {
                'success': True,
                'backup_path': None,  # 无备份
                'report_path': report_path,
                'moved_count': move_results['count'],
                'gradle_updated': gradle_results['updated_files'],
                'default_flavor': default_flavor
            }
            
        except Exception as e:
            self.logger.error(f"迁移过程中发生错误: {str(e)}")
            self.logger.error("请使用版本控制回滚更改")
            raise

    def migrate_flavor(self, flavor_name: str, prefix: str = '', suffix: str = '') -> dict:
        """
        迁移马甲包资源
        
        Args:
            flavor_name: 马甲包名称
            prefix: 资源名前缀
            suffix: 资源名后缀
            
        Returns:
            迁移结果字典
        """
        self.logger.info(f"开始迁移马甲包 '{flavor_name}' 的资源...")
        
        # 检查冲突
        conflicts_info = self.check_conflicts(flavor_name)
        if conflicts_info['total'] == 0:
            return {'success': True, 'message': '无需迁移，未发现资源冲突'}
        
        # 跳过备份（用户有版本控制）
        self.logger.info("跳过备份步骤（用户有版本控制）")
        
        try:
            # 重命名资源文件
            rename_results = self.renamer.rename_resources(
                flavor_name, conflicts_info['conflicts'], prefix, suffix
            )
            
            # 更新 Gradle 配置
            gradle_results = self.gradle_updater.update_gradle_files(
                flavor_name, rename_results['renamed_resources']
            )
            
            # 生成迁移报告
            report_path = self.report_generator.generate_migration_report(
                flavor_name, conflicts_info, rename_results, gradle_results
            )
            
            self.logger.info(SUCCESS_MESSAGES['migration_complete'])
            return {
                'success': True,
                'backup_path': None,  # 无备份
                'report_path': report_path,
                'renamed_count': rename_results['count'],
                'gradle_updated': gradle_results['updated_files']
            }
            
        except Exception as e:
            self.logger.error(f"迁移过程中发生错误: {str(e)}")
            self.logger.error("请使用版本控制回滚更改")
            raise
    
    def migrate_multiple_flavors(self, flavor_names: List[str], prefixes: List[str] = None, 
                                suffixes: List[str] = None) -> dict:
        """
        批量迁移多个马甲包
        
        Args:
            flavor_names: 马甲包名称列表
            prefixes: 前缀列表
            suffixes: 后缀列表
            
        Returns:
            批量迁移结果
        """
        if prefixes is None:
            prefixes = [''] * len(flavor_names)
        if suffixes is None:
            suffixes = [''] * len(flavor_names)
        
        if len(flavor_names) != len(prefixes) or len(flavor_names) != len(suffixes):
            raise ValueError("马甲包名称、前缀和后缀列表长度必须一致")
        
        results = []
        for i, flavor_name in enumerate(flavor_names):
            try:
                result = self.migrate_flavor(flavor_name, prefixes[i], suffixes[i])
                results.append({
                    'flavor': flavor_name,
                    'success': True,
                    'result': result
                })
            except Exception as e:
                results.append({
                    'flavor': flavor_name,
                    'success': False,
                    'error': str(e)
                })
        
        return {'results': results, 'total': len(flavor_names)}
    
    def _create_backup(self) -> str:
        """创建项目备份"""
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_path = self.project_path.parent / f"{self.project_path.name}_backup_{timestamp}"
        try:
            import shutil
            shutil.copytree(self.project_path, backup_path)
            self.logger.info(SUCCESS_MESSAGES['backup_created'].format(path=backup_path))
            return str(backup_path)
        except Exception as e:
            raise RuntimeError(ERROR_MESSAGES['backup_failed'].format(error=str(e)))
    
    def _restore_backup(self, backup_path: str):
        """恢复项目备份"""
        try:
            import shutil
            if os.path.exists(backup_path):
                shutil.rmtree(self.project_path)
                shutil.move(backup_path, self.project_path)
                self.logger.info("已恢复项目备份")
        except Exception as e:
            self.logger.error(f"恢复备份失败: {str(e)}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description=f"{PROJECT_NAME} v{VERSION} - Android 马甲包资源迁移工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  %(prog)s --project_path ./MyApp --check-only
  %(prog)s --project_path ./MyApp --flavor_name premium --prefix "premium_"
  %(prog)s --project_path ./MyApp --flavor_name premium,free --prefix "premium_,free_"
        """
    )
    
    parser.add_argument(
        '--project_path', '-p',
        required=True,
        help='Android 项目路径'
    )
    
    parser.add_argument(
        '--flavor_name', '-f',
        help='马甲包名称（多个用逗号分隔）'
    )
    
    parser.add_argument(
        '--prefix', '-pr',
        default='',
        help='资源名前缀（多个用逗号分隔）'
    )
    
    parser.add_argument(
        '--suffix', '-s',
        default='',
        help='资源名后缀（多个用逗号分隔）'
    )
    
    parser.add_argument(
        '--check-only', '-c',
        action='store_true',
        help='仅检查冲突，不执行迁移'
    )
    
    parser.add_argument(
        '--move-strategy', '-m',
        action='store_true',
        help='使用移动策略：将主包冲突资源移动到默认马甲包'
    )
    
    parser.add_argument(
        '--default-flavor', '-d',
        default='fitPro',
        help='默认马甲包名称（用于移动策略）'
    )
    
    parser.add_argument(
        '--log-level', '-l',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='日志级别'
    )
    
    parser.add_argument(
        '--version', '-v',
        action='version',
        version=f'{PROJECT_NAME} v{VERSION}'
    )
    
    args = parser.parse_args()
    
    try:
        # 创建迁移器实例
        migrator = FlavorMigrator(args.project_path, args.log_level)
        
        if args.check_only:
            # 仅检查冲突
            if not args.flavor_name:
                print("错误: 检查模式需要指定马甲包名称")
                sys.exit(1)
            
            flavor_names = [name.strip() for name in args.flavor_name.split(',')]
            for flavor_name in flavor_names:
                print(f"\n检查马甲包 '{flavor_name}' 的资源冲突...")
                conflicts = migrator.check_conflicts(flavor_name)
                print(f"发现 {conflicts['total']} 个资源冲突")
                
                if conflicts['total'] > 0:
                    for conflict in conflicts['conflicts']:
                        print(f"  - {conflict['resource_type']}: {conflict['resource_name']}")
        
        else:
            # 执行迁移
            if not args.flavor_name:
                print("错误: 需要指定马甲包名称")
                sys.exit(1)
            
            flavor_names = [name.strip() for name in args.flavor_name.split(',')]
            prefixes = [p.strip() for p in args.prefix.split(',')] if args.prefix else [''] * len(flavor_names)
            suffixes = [s.strip() for s in args.suffix.split(',')] if args.suffix else [''] * len(flavor_names)
            
            if len(flavor_names) == 1:
                # 单个马甲包迁移
                if args.move_strategy:
                    # 使用移动策略
                    result = migrator.migrate_flavor_by_moving(flavor_names[0], args.default_flavor)
                    if result['success']:
                        print(f"✅ 迁移完成！")
                        print(f"📁 备份路径: {result['backup_path']}")
                        print(f"📊 报告路径: {result['report_path']}")
                        print(f"🔄 移动资源: {result['moved_count']} 个")
                        print(f"📦 默认马甲包: {result['default_flavor']}")
                    else:
                        print(f"❌ 迁移失败: {result['message']}")
                else:
                    # 使用重命名策略
                    result = migrator.migrate_flavor(flavor_names[0], prefixes[0], suffixes[0])
                    if result['success']:
                        print(f"✅ 迁移完成！")
                        print(f"📁 备份路径: {result['backup_path']}")
                        print(f"📊 报告路径: {result['report_path']}")
                        print(f"🔄 重命名资源: {result['renamed_count']} 个")
                    else:
                        print(f"❌ 迁移失败: {result['message']}")
            else:
                # 多个马甲包迁移
                results = migrator.migrate_multiple_flavors(flavor_names, prefixes, suffixes)
                success_count = sum(1 for r in results['results'] if r['success'])
                print(f"✅ 批量迁移完成！成功: {success_count}/{results['total']}")
                
                for result in results['results']:
                    if result['success']:
                        print(f"  ✅ {result['flavor']}: 迁移成功")
                    else:
                        print(f"  ❌ {result['flavor']}: {result['error']}")
    
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()
