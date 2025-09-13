# -*- coding: utf-8 -*-
"""
资源重命名器 - 重命名马甲包中的冲突资源
"""

import os
import shutil
from pathlib import Path
from typing import List, Dict, Set, Optional
import re

from config import SUPPORTED_RESOURCE_TYPES, RESOURCE_EXTENSIONS


class ResourceRenamer:
    """资源重命名器"""
    
    def __init__(self, project_path: Path, logger):
        """
        初始化重命名器
        
        Args:
            project_path: Android 项目根路径
            logger: 日志记录器
        """
        self.project_path = project_path
        self.logger = logger
        self.renamed_resources = []  # 已重命名的资源记录
    
    def rename_resources(self, flavor_name: str, conflicts: List[Dict], 
                        prefix: str = '', suffix: str = '') -> Dict:
        """
        重命名冲突的资源
        
        Args:
            flavor_name: 马甲包名称
            conflicts: 冲突资源列表
            prefix: 资源名前缀
            suffix: 资源名后缀
            
        Returns:
            重命名结果
        """
        self.logger.info(f"开始重命名马甲包 '{flavor_name}' 的冲突资源...")
        
        if not prefix and not suffix:
            self.logger.warning("未指定前缀或后缀，将使用默认前缀")
            prefix = f"{flavor_name}_"
        
        renamed_count = 0
        renamed_resources = []
        
        for conflict in conflicts:
            try:
                result = self._rename_single_resource(
                    flavor_name, conflict, prefix, suffix
                )
                if result:
                    renamed_resources.append(result)
                    renamed_count += 1
                    self.logger.info(f"重命名成功: {conflict['resource_type']}/{conflict['resource_name']} -> {result['new_name']}")
            except Exception as e:
                self.logger.error(f"重命名失败: {conflict['resource_type']}/{conflict['resource_name']} - {str(e)}")
        
        self.logger.info(f"重命名完成，共处理 {renamed_count} 个资源")
        
        return {
            'count': renamed_count,
            'renamed_resources': renamed_resources,
            'prefix': prefix,
            'suffix': suffix
        }
    
    def _rename_single_resource(self, flavor_name: str, conflict: Dict, 
                              prefix: str, suffix: str) -> Optional[Dict]:
        """
        重命名单个资源
        
        Args:
            flavor_name: 马甲包名称
            conflict: 冲突资源信息
            prefix: 前缀
            suffix: 后缀
            
        Returns:
            重命名结果信息
        """
        resource_type = conflict['resource_type']
        resource_name = conflict['resource_name']
        flavor_path = conflict['flavor_path']
        
        if not flavor_path:
            self.logger.warning(f"未找到马甲包资源路径: {resource_type}/{resource_name}")
            return None
        
        # 构建新的资源名称
        new_name = f"{prefix}{resource_name}{suffix}"
        
        # 查找所有相关的资源文件
        resource_files = self._find_resource_files(flavor_name, resource_type, resource_name)
        
        if not resource_files:
            self.logger.warning(f"未找到资源文件: {resource_type}/{resource_name}")
            return None
        
        # 重命名文件
        renamed_files = []
        for file_path in resource_files:
            new_file_path = self._rename_file(file_path, new_name)
            if new_file_path:
                renamed_files.append({
                    'old_path': str(file_path),
                    'new_path': str(new_file_path)
                })
        
        # 更新资源引用
        self._update_resource_references(flavor_name, resource_type, resource_name, new_name)
        
        return {
            'resource_type': resource_type,
            'old_name': resource_name,
            'new_name': new_name,
            'renamed_files': renamed_files
        }
    
    def _find_resource_files(self, flavor_name: str, resource_type: str, 
                           resource_name: str) -> List[Path]:
        """查找资源相关的所有文件"""
        flavor_res_path = self.project_path / "src" / flavor_name / "res" / resource_type
        if not flavor_res_path.exists():
            return []
        
        files = []
        extensions = RESOURCE_EXTENSIONS.get(resource_type, [])
        
        for file_path in flavor_res_path.rglob('*'):
            if file_path.is_file():
                # 检查文件名是否匹配资源名称
                if self._is_resource_file(file_path, resource_name, extensions):
                    files.append(file_path)
        
        return files
    
    def _is_resource_file(self, file_path: Path, resource_name: str, 
                         extensions: List[str]) -> bool:
        """判断文件是否属于指定资源"""
        # 检查文件扩展名
        if not any(file_path.suffix.lower() == ext for ext in extensions):
            return False
        
        # 检查文件名是否匹配
        file_name = file_path.stem
        return file_name == resource_name
    
    def _rename_file(self, file_path: Path, new_name: str) -> Optional[Path]:
        """重命名文件"""
        try:
            # 构建新文件路径
            new_file_path = file_path.parent / f"{new_name}{file_path.suffix}"
            
            # 检查目标文件是否已存在
            if new_file_path.exists():
                self.logger.warning(f"目标文件已存在: {new_file_path}")
                return None
            
            # 重命名文件
            file_path.rename(new_file_path)
            return new_file_path
            
        except Exception as e:
            self.logger.error(f"重命名文件失败: {file_path} - {str(e)}")
            return None
    
    def _update_resource_references(self, flavor_name: str, resource_type: str, 
                                  old_name: str, new_name: str):
        """更新资源引用"""
        self.logger.debug(f"更新资源引用: {resource_type}/{old_name} -> {new_name}")
        
        # 在 Java/Kotlin 代码中更新引用
        self._update_code_references(flavor_name, resource_type, old_name, new_name)
        
        # 在 XML 文件中更新引用
        self._update_xml_references(flavor_name, resource_type, old_name, new_name)
        
        # 在 Gradle 文件中更新引用
        self._update_gradle_references(flavor_name, resource_type, old_name, new_name)
    
    def _update_code_references(self, flavor_name: str, resource_type: str, 
                              old_name: str, new_name: str):
        """更新代码中的资源引用"""
        # 查找 Java/Kotlin 文件
        src_dirs = [
            self.project_path / "src" / "main" / "java",
            self.project_path / "src" / "main" / "kotlin",
            self.project_path / "src" / flavor_name / "java",
            self.project_path / "src" / flavor_name / "kotlin"
        ]
        
        for src_dir in src_dirs:
            if src_dir.exists():
                self._update_files_in_directory(src_dir, old_name, new_name, ['.java', '.kt'])
    
    def _update_xml_references(self, flavor_name: str, resource_type: str, 
                             old_name: str, new_name: str):
        """更新 XML 文件中的资源引用"""
        # 查找 XML 文件
        xml_dirs = [
            self.project_path / "src" / "main" / "res",
            self.project_path / "src" / flavor_name / "res"
        ]
        
        for xml_dir in xml_dirs:
            if xml_dir.exists():
                self._update_files_in_directory(xml_dir, old_name, new_name, ['.xml'])
    
    def _update_gradle_references(self, flavor_name: str, resource_type: str, 
                                old_name: str, new_name: str):
        """更新 Gradle 文件中的资源引用"""
        # 查找 Gradle 文件
        gradle_files = [
            self.project_path / "build.gradle",
            self.project_path / "app" / "build.gradle",
            self.project_path / f"src/{flavor_name}/build.gradle"
        ]
        
        for gradle_file in gradle_files:
            if gradle_file.exists():
                self._update_file_content(gradle_file, old_name, new_name)
    
    def _update_files_in_directory(self, directory: Path, old_name: str, 
                                 new_name: str, extensions: List[str]):
        """更新目录中文件的资源引用"""
        for file_path in directory.rglob('*'):
            if file_path.is_file() and file_path.suffix in extensions:
                self._update_file_content(file_path, old_name, new_name)
    
    def _update_file_content(self, file_path: Path, old_name: str, new_name: str):
        """更新文件内容中的资源引用"""
        try:
            # 读取文件内容
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 更新资源引用
            updated_content = self._replace_resource_references(content, old_name, new_name)
            
            # 如果内容有变化，写回文件
            if updated_content != content:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(updated_content)
                self.logger.debug(f"已更新文件: {file_path}")
                
        except Exception as e:
            self.logger.error(f"更新文件内容失败: {file_path} - {str(e)}")
    
    def _replace_resource_references(self, content: str, old_name: str, new_name: str) -> str:
        """替换内容中的资源引用"""
        # 替换 R.type.old_name 格式的引用
        pattern = rf'\bR\.\w+\.{re.escape(old_name)}\b'
        content = re.sub(pattern, lambda m: m.group(0).replace(old_name, new_name), content)
        
        # 替换 @type/old_name 格式的引用
        pattern = rf'@\w+/{re.escape(old_name)}\b'
        content = re.sub(pattern, lambda m: m.group(0).replace(old_name, new_name), content)
        
        # 替换 "old_name" 格式的引用（在特定上下文中）
        pattern = rf'"(?:name|value|src|drawable|layout)":\s*"{re.escape(old_name)}"'
        content = re.sub(pattern, lambda m: m.group(0).replace(old_name, new_name), content)
        
        return content
    
    def get_rename_statistics(self) -> Dict:
        """获取重命名统计信息"""
        return {
            'total_renamed': len(self.renamed_resources),
            'renamed_resources': self.renamed_resources
        }
