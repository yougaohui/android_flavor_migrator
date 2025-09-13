# -*- coding: utf-8 -*-
"""
验证工具 - 提供各种验证功能
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Set
import xml.etree.ElementTree as ET

from config import SUPPORTED_RESOURCE_TYPES, RESOURCE_EXTENSIONS, ANDROID_DIRS


class ProjectValidator:
    """项目验证器"""
    
    def __init__(self):
        """初始化验证器"""
        self.validation_errors = []
        self.validation_warnings = []
    
    def validate_project_structure(self, project_path: Path) -> bool:
        """
        验证 Android 项目结构
        
        Args:
            project_path: 项目路径
            
        Returns:
            项目结构是否有效
        """
        self.validation_errors.clear()
        self.validation_warnings.clear()
        
        if not project_path.exists():
            self.validation_errors.append(f"项目路径不存在: {project_path}")
            return False
        
        # 检查必要的目录结构
        required_dirs = [
            "src/main",
            "src/main/res"
        ]
        
        for dir_name in required_dirs:
            dir_path = project_path / dir_name
            if not dir_path.exists():
                self.validation_errors.append(f"缺少必要目录: {dir_name}")
        
        # 检查 Java 或 Kotlin 源码目录（至少有一个）
        java_dir = project_path / "src/main/java"
        kotlin_dir = project_path / "src/main/kotlin"
        if not java_dir.exists() and not kotlin_dir.exists():
            self.validation_errors.append("缺少源码目录: src/main/java 或 src/main/kotlin")
        
        # 检查 build.gradle 文件
        build_gradle = project_path / "build.gradle"
        app_build_gradle = project_path / "app" / "build.gradle"
        
        if not build_gradle.exists() and not app_build_gradle.exists():
            self.validation_errors.append("未找到 build.gradle 文件")
        
        # 检查 AndroidManifest.xml
        manifest_path = project_path / "src" / "main" / "AndroidManifest.xml"
        if not manifest_path.exists():
            self.validation_errors.append("未找到 AndroidManifest.xml 文件")
        
        return len(self.validation_errors) == 0
    
    def validate_flavor_structure(self, project_path: Path, flavor_name: str) -> bool:
        """
        验证马甲包结构
        
        Args:
            project_path: 项目路径
            flavor_name: 马甲包名称
            
        Returns:
            马甲包结构是否有效
        """
        self.validation_errors.clear()
        self.validation_warnings.clear()
        
        flavor_path = project_path / "src" / flavor_name
        
        if not flavor_path.exists():
            self.validation_errors.append(f"马甲包目录不存在: {flavor_path}")
            return False
        
        # 检查马甲包资源目录
        flavor_res_path = flavor_path / "res"
        if not flavor_res_path.exists():
            self.validation_warnings.append(f"马甲包资源目录不存在: {flavor_res_path}")
        
        # 检查马甲包 AndroidManifest.xml
        flavor_manifest = flavor_path / "AndroidManifest.xml"
        if not flavor_manifest.exists():
            self.validation_warnings.append(f"马甲包 AndroidManifest.xml 不存在: {flavor_manifest}")
        
        return len(self.validation_errors) == 0
    
    def validate_resource_name(self, resource_name: str) -> bool:
        """
        验证资源名称是否有效
        
        Args:
            resource_name: 资源名称
            
        Returns:
            资源名称是否有效
        """
        if not resource_name:
            return False
        
        # Android 资源名称规则：
        # 1. 只能包含字母、数字、下划线和点
        # 2. 必须以字母开头
        # 3. 不能以点结尾
        # 4. 不能包含连续的点
        
        pattern = r'^[a-zA-Z][a-zA-Z0-9_.]*[a-zA-Z0-9_]$'
        if not re.match(pattern, resource_name):
            return False
        
        # 检查是否包含连续的点
        if '..' in resource_name:
            return False
        
        return True
    
    def validate_android_manifest(self, manifest_path: Path) -> bool:
        """
        验证 AndroidManifest.xml 文件
        
        Args:
            manifest_path: AndroidManifest.xml 文件路径
            
        Returns:
            AndroidManifest.xml 是否有效
        """
        try:
            tree = ET.parse(manifest_path)
            root = tree.getroot()
            
            # 检查根元素
            if root.tag != 'manifest':
                self.validation_errors.append("AndroidManifest.xml 根元素必须是 manifest")
                return False
            
            # 检查必要的属性
            if 'package' not in root.attrib:
                self.validation_errors.append("AndroidManifest.xml 缺少 package 属性")
                return False
            
            # 检查 application 元素
            application = root.find('application')
            if application is None:
                self.validation_errors.append("AndroidManifest.xml 缺少 application 元素")
                return False
            
            return len(self.validation_errors) == 0
            
        except ET.ParseError as e:
            self.validation_errors.append(f"AndroidManifest.xml 解析错误: {str(e)}")
            return False
        except Exception as e:
            self.validation_errors.append(f"AndroidManifest.xml 验证错误: {str(e)}")
            return False
    
    def validate_gradle_file(self, gradle_path: Path) -> bool:
        """
        验证 Gradle 文件
        
        Args:
            gradle_path: Gradle 文件路径
            
        Returns:
            Gradle 文件是否有效
        """
        try:
            with open(gradle_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 基本语法检查
            if not content.strip():
                self.validation_errors.append("Gradle 文件为空")
                return False
            
            # 检查必要的配置
            if 'android' not in content:
                self.validation_warnings.append("Gradle 文件中未找到 android 配置块")
            
            return len(self.validation_errors) == 0
            
        except Exception as e:
            self.validation_errors.append(f"Gradle 文件验证错误: {str(e)}")
            return False
    
    def validate_resource_file(self, resource_path: Path) -> bool:
        """
        验证资源文件
        
        Args:
            resource_path: 资源文件路径
            
        Returns:
            资源文件是否有效
        """
        try:
            if not resource_path.exists():
                return False
            
            # 检查文件扩展名
            file_extension = resource_path.suffix.lower()
            
            # 根据文件类型进行验证
            if file_extension == '.xml':
                return self._validate_xml_resource(resource_path)
            elif file_extension in ['.png', '.jpg', '.jpeg', '.gif', '.webp']:
                return self._validate_image_resource(resource_path)
            else:
                # 其他类型的资源文件，只检查文件是否存在
                return True
                
        except Exception as e:
            self.validation_errors.append(f"资源文件验证错误: {str(e)}")
            return False
    
    def _validate_xml_resource(self, xml_path: Path) -> bool:
        """验证 XML 资源文件"""
        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()
            
            # 检查 XML 结构
            if root is None:
                return False
            
            return True
            
        except ET.ParseError:
            return False
        except Exception:
            return False
    
    def _validate_image_resource(self, image_path: Path) -> bool:
        """验证图片资源文件"""
        try:
            # 检查文件大小
            file_size = image_path.stat().st_size
            if file_size == 0:
                return False
            
            # 这里可以添加更详细的图片格式验证
            # 例如检查文件头、尺寸等
            
            return True
            
        except Exception:
            return False
    
    def validate_flavor_name(self, flavor_name: str) -> bool:
        """
        验证马甲包名称
        
        Args:
            flavor_name: 马甲包名称
            
        Returns:
            马甲包名称是否有效
        """
        if not flavor_name:
            return False
        
        # 马甲包名称规则：
        # 1. 只能包含字母、数字和下划线
        # 2. 必须以字母开头
        # 3. 不能是 Java 关键字
        
        java_keywords = {
            'abstract', 'assert', 'boolean', 'break', 'byte', 'case', 'catch',
            'char', 'class', 'const', 'continue', 'default', 'do', 'double',
            'else', 'enum', 'extends', 'final', 'finally', 'float', 'for',
            'goto', 'if', 'implements', 'import', 'instanceof', 'int',
            'interface', 'long', 'native', 'new', 'package', 'private',
            'protected', 'public', 'return', 'short', 'static', 'strictfp',
            'super', 'switch', 'synchronized', 'this', 'throw', 'throws',
            'transient', 'try', 'void', 'volatile', 'while'
        }
        
        if flavor_name.lower() in java_keywords:
            self.validation_errors.append(f"马甲包名称不能是 Java 关键字: {flavor_name}")
            return False
        
        pattern = r'^[a-zA-Z][a-zA-Z0-9_]*$'
        if not re.match(pattern, flavor_name):
            self.validation_errors.append(f"马甲包名称格式无效: {flavor_name}")
            return False
        
        return True
    
    def validate_prefix_suffix(self, prefix: str, suffix: str) -> bool:
        """
        验证前缀和后缀
        
        Args:
            prefix: 前缀
            suffix: 后缀
            
        Returns:
            前缀和后缀是否有效
        """
        # 前缀和后缀可以为空
        if not prefix and not suffix:
            return True
        
        # 验证前缀
        if prefix and not self.validate_resource_name(prefix.rstrip('_')):
            self.validation_errors.append(f"前缀格式无效: {prefix}")
            return False
        
        # 验证后缀
        if suffix and not self.validate_resource_name(suffix.lstrip('_')):
            self.validation_errors.append(f"后缀格式无效: {suffix}")
            return False
        
        return True
    
    def get_validation_errors(self) -> List[str]:
        """获取验证错误列表"""
        return self.validation_errors.copy()
    
    def get_validation_warnings(self) -> List[str]:
        """获取验证警告列表"""
        return self.validation_warnings.copy()
    
    def clear_validation_messages(self):
        """清除验证消息"""
        self.validation_errors.clear()
        self.validation_warnings.clear()


class ResourceValidator:
    """资源验证器"""
    
    def __init__(self):
        """初始化资源验证器"""
        self.validation_errors = []
    
    def validate_resource_conflicts(self, main_resources: Dict[str, Set], 
                                  flavor_resources: Dict[str, Set]) -> List[Dict]:
        """
        验证资源冲突
        
        Args:
            main_resources: 主包资源
            flavor_resources: 马甲包资源
            
        Returns:
            冲突资源列表
        """
        conflicts = []
        
        for resource_type in SUPPORTED_RESOURCE_TYPES:
            main_set = main_resources.get(resource_type, set())
            flavor_set = flavor_resources.get(resource_type, set())
            
            # 找出冲突的资源
            conflicting_resources = main_set.intersection(flavor_set)
            
            for resource_name in conflicting_resources:
                conflict = {
                    'resource_type': resource_type,
                    'resource_name': resource_name,
                    'severity': self._get_conflict_severity(resource_type, resource_name)
                }
                conflicts.append(conflict)
        
        return conflicts
    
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
    
    def validate_resource_references(self, file_path: Path, 
                                   resource_type: str, resource_name: str) -> List[str]:
        """
        验证文件中的资源引用
        
        Args:
            file_path: 文件路径
            resource_type: 资源类型
            resource_name: 资源名称
            
        Returns:
            引用的资源列表
        """
        references = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 查找 R.type.name 格式的引用
            pattern = rf'\bR\.{resource_type}\.{re.escape(resource_name)}\b'
            matches = re.findall(pattern, content)
            references.extend(matches)
            
            # 查找 @type/name 格式的引用
            pattern = rf'@{resource_type}/{re.escape(resource_name)}\b'
            matches = re.findall(pattern, content)
            references.extend(matches)
            
            # 查找字符串中的资源引用
            pattern = rf'"{re.escape(resource_name)}"'
            matches = re.findall(pattern, content)
            references.extend(matches)
            
        except Exception as e:
            self.validation_errors.append(f"验证资源引用失败: {str(e)}")
        
        return references
