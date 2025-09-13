# -*- coding: utf-8 -*-
"""
资源扫描器 - 检测主包和马甲包之间的资源冲突
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Set, Tuple
from collections import defaultdict

from config import SUPPORTED_RESOURCE_TYPES, RESOURCE_EXTENSIONS, ANDROID_DIRS


class ResourceScanner:
    """资源冲突扫描器"""
    
    def __init__(self, project_path: Path, logger):
        """
        初始化扫描器
        
        Args:
            project_path: Android 项目根路径
            logger: 日志记录器
        """
        self.project_path = project_path
        self.logger = logger
        self.main_resources = defaultdict(set)  # 主包资源
        self.flavor_resources = defaultdict(set)  # 马甲包资源
    
    def scan_conflicts(self, flavor_name: str) -> List[Dict]:
        """
        扫描资源冲突
        
        Args:
            flavor_name: 马甲包名称
            
        Returns:
            冲突资源列表
        """
        self.logger.info(f"开始扫描马甲包 '{flavor_name}' 的资源冲突...")
        
        # 扫描主包资源
        self._scan_main_resources()
        
        # 扫描马甲包资源
        self._scan_flavor_resources(flavor_name)
        
        # 检测冲突
        conflicts = self._detect_conflicts()
        
        self.logger.info(f"扫描完成，发现 {len(conflicts)} 个资源冲突")
        return conflicts
    
    def _scan_main_resources(self):
        """扫描主包资源"""
        self.logger.debug("扫描主包资源...")
        
        main_res_path = self.project_path / "src" / "main" / "res"
        if not main_res_path.exists():
            self.logger.warning("主包资源目录不存在")
            return
        
        for resource_type in SUPPORTED_RESOURCE_TYPES:
            resource_dir = main_res_path / resource_type
            if resource_dir.exists():
                self._scan_resource_directory(resource_dir, resource_type, self.main_resources)
    
    def _scan_flavor_resources(self, flavor_name: str):
        """扫描马甲包资源"""
        self.logger.debug(f"扫描马甲包 '{flavor_name}' 资源...")
        
        flavor_res_path = self.project_path / "src" / flavor_name / "res"
        if not flavor_res_path.exists():
            self.logger.warning(f"马甲包 '{flavor_name}' 资源目录不存在")
            return
        
        for resource_type in SUPPORTED_RESOURCE_TYPES:
            resource_dir = flavor_res_path / resource_type
            if resource_dir.exists():
                self._scan_resource_directory(resource_dir, resource_type, self.flavor_resources)
    
    def _scan_resource_directory(self, resource_dir: Path, resource_type: str, 
                               resource_dict: Dict[str, Set]):
        """扫描资源目录"""
        extensions = RESOURCE_EXTENSIONS.get(resource_type, [])
        
        for file_path in resource_dir.rglob('*'):
            if file_path.is_file():
                # 检查文件扩展名
                if any(file_path.suffix.lower() == ext for ext in extensions):
                    resource_name = self._extract_resource_name(file_path, resource_type)
                    if resource_name:
                        resource_dict[resource_type].add(resource_name)
                        self.logger.debug(f"发现资源: {resource_type}/{resource_name}")
    
    def _extract_resource_name(self, file_path: Path, resource_type: str) -> str:
        """
        从文件路径提取资源名称
        
        Args:
            file_path: 文件路径
            resource_type: 资源类型
            
        Returns:
            资源名称
        """
        # 获取相对于资源类型目录的路径
        resource_dir = file_path.parent
        while resource_dir.name != resource_type:
            resource_dir = resource_dir.parent
        
        relative_path = file_path.relative_to(resource_dir)
        
        # 移除文件扩展名
        resource_name = relative_path.stem
        
        # 处理特殊资源类型
        if resource_type == 'values':
            # values 资源需要特殊处理，因为可能有多个文件
            # 这里简化处理，只检查文件名
            return resource_name
        elif resource_type in ['drawable', 'mipmap']:
            # 对于 drawable 和 mipmap，需要检查是否有对应的 XML 文件
            # 这里简化处理，只返回文件名
            return resource_name
        
        return resource_name
    
    def _detect_conflicts(self) -> List[Dict]:
        """检测资源冲突"""
        conflicts = []
        
        for resource_type in SUPPORTED_RESOURCE_TYPES:
            main_resources = self.main_resources.get(resource_type, set())
            flavor_resources = self.flavor_resources.get(resource_type, set())
            
            # 找出冲突的资源
            conflicting_resources = main_resources.intersection(flavor_resources)
            
            for resource_name in conflicting_resources:
                conflict = {
                    'resource_type': resource_type,
                    'resource_name': resource_name,
                    'main_path': self._find_resource_path(resource_type, resource_name, 'main'),
                    'flavor_path': self._find_resource_path(resource_type, resource_name, 'flavor'),
                    'severity': self._get_conflict_severity(resource_type, resource_name)
                }
                conflicts.append(conflict)
                self.logger.warning(f"发现资源冲突: {resource_type}/{resource_name}")
        
        return conflicts
    
    def _find_resource_path(self, resource_type: str, resource_name: str, 
                           source: str) -> str:
        """查找资源文件路径"""
        if source == 'main':
            base_path = self.project_path / "src" / "main" / "res"
        else:
            base_path = self.project_path / "src" / "flavor" / "res"
        
        resource_dir = base_path / resource_type
        if not resource_dir.exists():
            return ""
        
        # 查找匹配的文件
        for file_path in resource_dir.rglob('*'):
            if file_path.is_file():
                if self._extract_resource_name(file_path, resource_type) == resource_name:
                    return str(file_path.relative_to(self.project_path))
        
        return ""
    
    def _get_conflict_severity(self, resource_type: str, resource_name: str) -> str:
        """获取冲突严重程度"""
        # 根据资源类型和名称判断严重程度
        if resource_type in ['drawable', 'mipmap']:
            return 'high'  # 图片资源冲突影响较大
        elif resource_type == 'layout':
            return 'high'  # 布局文件冲突影响较大
        elif resource_type == 'values':
            return 'medium'  # 值资源冲突影响中等
        else:
            return 'low'  # 其他资源冲突影响较小
    
    def get_resource_statistics(self) -> Dict:
        """获取资源统计信息"""
        stats = {
            'main_resources': {k: len(v) for k, v in self.main_resources.items()},
            'flavor_resources': {k: len(v) for k, v in self.flavor_resources.items()},
            'total_main': sum(len(v) for v in self.main_resources.values()),
            'total_flavor': sum(len(v) for v in self.flavor_resources.values())
        }
        return stats
