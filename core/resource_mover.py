# -*- coding: utf-8 -*-
"""
资源移动器 - 将主包冲突资源移动到默认马甲包
"""

import os
import shutil
from pathlib import Path
from typing import List, Dict, Set, Optional
import re

from config import SUPPORTED_RESOURCE_TYPES, RESOURCE_EXTENSIONS


class ResourceMover:
    """资源移动器 - 将主包冲突资源移动到默认马甲包"""
    
    def __init__(self, project_path: Path, logger, default_flavor: str = 'fitPro'):
        """
        初始化资源移动器
        
        Args:
            project_path: Android 项目根路径
            logger: 日志记录器
            default_flavor: 默认马甲包名称
        """
        self.project_path = project_path
        self.logger = logger
        self.default_flavor = default_flavor
        self.moved_resources = []  # 已移动的资源记录
    
    def move_conflicting_resources(self, conflicts: List[Dict]) -> Dict:
        """
        移动冲突的资源到默认马甲包
        
        Args:
            conflicts: 冲突资源列表
            
        Returns:
            移动结果
        """
        self.logger.info(f"开始将主包冲突资源移动到默认马甲包 '{self.default_flavor}'...")
        
        if not conflicts:
            self.logger.info("没有需要移动的资源")
            return {'count': 0, 'moved_resources': []}
        
        moved_count = 0
        moved_resources = []
        
        # 确保默认马甲包目录存在
        self._ensure_default_flavor_directories()
        
        for conflict in conflicts:
            try:
                result = self._move_single_resource(conflict)
                if result:
                    moved_resources.append(result)
                    moved_count += 1
                    self.logger.info(f"移动成功: {conflict['resource_type']}/{conflict['resource_name']} -> {self.default_flavor}")
            except Exception as e:
                self.logger.error(f"移动失败: {conflict['resource_type']}/{conflict['resource_name']} - {str(e)}")
        
        self.logger.info(f"移动完成，共处理 {moved_count} 个资源")
        
        return {
            'count': moved_count,
            'moved_resources': moved_resources,
            'default_flavor': self.default_flavor
        }
    
    def _ensure_default_flavor_directories(self):
        """确保默认马甲包目录存在"""
        default_flavor_path = self.project_path / "src" / self.default_flavor
        default_res_path = default_flavor_path / "res"
        
        # 创建默认马甲包目录
        default_flavor_path.mkdir(exist_ok=True)
        default_res_path.mkdir(exist_ok=True)
        
        # 创建资源类型目录
        for resource_type in SUPPORTED_RESOURCE_TYPES:
            resource_dir = default_res_path / resource_type
            resource_dir.mkdir(exist_ok=True)
        
        self.logger.info(f"已确保默认马甲包目录存在: {default_res_path}")
    
    def _move_single_resource(self, conflict: Dict) -> Optional[Dict]:
        """
        移动单个资源
        
        Args:
            conflict: 冲突资源信息
            
        Returns:
            移动结果信息
        """
        resource_type = conflict['resource_type']
        resource_name = conflict['resource_name']
        main_path = conflict['main_path']
        
        if not main_path:
            self.logger.warning(f"未找到主包资源路径: {resource_type}/{resource_name}")
            return None
        
        # 构建目标路径 - 保持原始文件名
        main_file_path = self.project_path / main_path
        default_flavor_res_path = self.project_path / "src" / self.default_flavor / "res" / resource_type
        target_file_path = default_flavor_res_path / main_file_path.name
        
        # 检查目标文件是否已存在
        if target_file_path.exists():
            self.logger.warning(f"目标文件已存在: {target_file_path}")
            return None
        
        try:
            # 确保目标目录存在
            target_file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 移动文件
            shutil.move(str(main_file_path), str(target_file_path))
            
            # 查找相关的资源文件（如 drawable 可能有多个文件）
            related_files = self._find_related_files(main_file_path, resource_type, resource_name)
            
            moved_files = [{
                'old_path': str(main_file_path),
                'new_path': str(target_file_path)
            }]
            
            # 移动相关文件
            for related_file in related_files:
                if related_file != main_file_path:
                    related_target = default_flavor_res_path / related_file.name
                    if not related_target.exists():
                        shutil.move(str(related_file), str(related_target))
                        moved_files.append({
                            'old_path': str(related_file),
                            'new_path': str(related_target)
                        })
            
            # 更新资源引用
            self._update_resource_references(resource_type, resource_name)
            
            return {
                'resource_type': resource_type,
                'resource_name': resource_name,  # 保持原始名称
                'moved_files': moved_files,
                'from_main': True,
                'to_flavor': self.default_flavor,
                'name_unchanged': True  # 标记名称未改变
            }
            
        except Exception as e:
            self.logger.error(f"移动文件失败: {main_file_path} - {str(e)}")
            return None
    
    def _find_related_files(self, main_file_path: Path, resource_type: str, resource_name: str) -> List[Path]:
        """查找相关的资源文件"""
        related_files = []
        main_res_dir = main_file_path.parent
        
        # 查找同名的不同扩展名文件
        extensions = RESOURCE_EXTENSIONS.get(resource_type, [])
        for ext in extensions:
            related_file = main_res_dir / f"{resource_name}{ext}"
            if related_file.exists() and related_file != main_file_path:
                related_files.append(related_file)
        
        return related_files
    
    def _update_resource_references(self, resource_type: str, resource_name: str):
        """更新资源引用"""
        self.logger.debug(f"更新资源引用: {resource_type}/{resource_name}")
        
        # 在 Java/Kotlin 代码中更新引用
        self._update_code_references(resource_type, resource_name)
        
        # 在 XML 文件中更新引用
        self._update_xml_references(resource_type, resource_name)
        
        # 在 Gradle 文件中更新引用
        self._update_gradle_references(resource_type, resource_name)
    
    def _update_code_references(self, resource_type: str, resource_name: str):
        """更新代码中的资源引用"""
        # 查找 Java/Kotlin 文件
        src_dirs = [
            self.project_path / "src" / "main" / "java",
            self.project_path / "src" / "main" / "kotlin"
        ]
        
        for src_dir in src_dirs:
            if src_dir.exists():
                self._update_files_in_directory(src_dir, resource_name, ['.java', '.kt'])
    
    def _update_xml_references(self, resource_type: str, resource_name: str):
        """更新 XML 文件中的资源引用"""
        # 查找 XML 文件
        xml_dirs = [
            self.project_path / "src" / "main" / "res"
        ]
        
        for xml_dir in xml_dirs:
            if xml_dir.exists():
                self._update_files_in_directory(xml_dir, resource_name, ['.xml'])
    
    def _update_gradle_references(self, resource_type: str, resource_name: str):
        """更新 Gradle 文件中的资源引用"""
        # 查找 Gradle 文件
        gradle_files = [
            self.project_path / "build.gradle",
            self.project_path / "app" / "build.gradle"
        ]
        
        for gradle_file in gradle_files:
            if gradle_file.exists():
                self._update_file_content(gradle_file, resource_name)
    
    def _update_files_in_directory(self, directory: Path, resource_name: str, extensions: List[str]):
        """更新目录中文件的资源引用"""
        for file_path in directory.rglob('*'):
            if file_path.is_file() and file_path.suffix in extensions:
                self._update_file_content(file_path, resource_name)
    
    def _update_file_content(self, file_path: Path, resource_name: str):
        """更新文件内容中的资源引用"""
        try:
            # 读取文件内容
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 更新资源引用 - 将主包引用改为默认马甲包引用
            updated_content = self._replace_resource_references(content, resource_name)
            
            # 如果内容有变化，写回文件
            if updated_content != content:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(updated_content)
                self.logger.debug(f"已更新文件: {file_path}")
                
        except Exception as e:
            self.logger.error(f"更新文件内容失败: {file_path} - {str(e)}")
    
    def _replace_resource_references(self, content: str, resource_name: str) -> str:
        """替换内容中的资源引用 - 保持资源名称不变"""
        # 不修改资源引用，保持原始名称
        # 因为资源已经移动到默认马甲包，但名称保持不变
        # Android 构建系统会自动处理马甲包资源的优先级
        return content
    
    def get_move_statistics(self) -> Dict:
        """获取移动统计信息"""
        return {
            'total_moved': len(self.moved_resources),
            'moved_resources': self.moved_resources,
            'default_flavor': self.default_flavor
        }
