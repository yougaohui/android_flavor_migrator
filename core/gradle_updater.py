# -*- coding: utf-8 -*-
"""
Gradle 更新器 - 更新 Gradle 配置文件中的资源引用
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Set, Optional
import xml.etree.ElementTree as ET

from config import ANDROID_DIRS


class GradleUpdater:
    """Gradle 配置文件更新器"""
    
    def __init__(self, project_path: Path, logger):
        """
        初始化 Gradle 更新器
        
        Args:
            project_path: Android 项目根路径
            logger: 日志记录器
        """
        self.project_path = project_path
        self.logger = logger
        self.updated_files = []  # 已更新的文件列表
    
    def update_gradle_files(self, flavor_name: str, renamed_resources: List[Dict]) -> Dict:
        """
        更新 Gradle 文件中的资源引用
        
        Args:
            flavor_name: 马甲包名称
            renamed_resources: 重命名的资源列表
            
        Returns:
            更新结果
        """
        self.logger.info(f"开始更新 Gradle 文件中的资源引用...")
        
        if not renamed_resources:
            self.logger.info("没有需要更新的资源引用")
            return {'updated_files': [], 'total_updated': 0}
        
        updated_files = []
        
        # 更新主要的 Gradle 文件
        gradle_files = self._find_gradle_files()
        
        for gradle_file in gradle_files:
            try:
                if self._update_gradle_file(gradle_file, renamed_resources):
                    updated_files.append(str(gradle_file))
                    self.logger.info(f"已更新 Gradle 文件: {gradle_file}")
            except Exception as e:
                self.logger.error(f"更新 Gradle 文件失败: {gradle_file} - {str(e)}")
        
        # 更新 AndroidManifest.xml 文件
        manifest_files = self._find_manifest_files(flavor_name)
        
        for manifest_file in manifest_files:
            try:
                if self._update_manifest_file(manifest_file, renamed_resources):
                    updated_files.append(str(manifest_file))
                    self.logger.info(f"已更新 AndroidManifest.xml: {manifest_file}")
            except Exception as e:
                self.logger.error(f"更新 AndroidManifest.xml 失败: {manifest_file} - {str(e)}")
        
        # 更新 ProGuard 规则文件
        proguard_files = self._find_proguard_files()
        
        for proguard_file in proguard_files:
            try:
                if self._update_proguard_file(proguard_file, renamed_resources):
                    updated_files.append(str(proguard_file))
                    self.logger.info(f"已更新 ProGuard 文件: {proguard_file}")
            except Exception as e:
                self.logger.error(f"更新 ProGuard 文件失败: {proguard_file} - {str(e)}")
        
        self.logger.info(f"Gradle 更新完成，共更新 {len(updated_files)} 个文件")
        
        return {
            'updated_files': updated_files,
            'total_updated': len(updated_files)
        }
    
    def _find_gradle_files(self) -> List[Path]:
        """查找所有 Gradle 文件"""
        gradle_files = []
        
        # 项目根目录的 build.gradle
        root_gradle = self.project_path / "build.gradle"
        if root_gradle.exists():
            gradle_files.append(root_gradle)
        
        # app 模块的 build.gradle
        app_gradle = self.project_path / "app" / "build.gradle"
        if app_gradle.exists():
            gradle_files.append(app_gradle)
        
        # 查找所有子模块的 build.gradle
        for gradle_file in self.project_path.rglob("build.gradle"):
            if gradle_file not in gradle_files:
                gradle_files.append(gradle_file)
        
        return gradle_files
    
    def _find_manifest_files(self, flavor_name: str) -> List[Path]:
        """查找 AndroidManifest.xml 文件"""
        manifest_files = []
        
        # 主包 AndroidManifest.xml
        main_manifest = self.project_path / "src" / "main" / "AndroidManifest.xml"
        if main_manifest.exists():
            manifest_files.append(main_manifest)
        
        # 马甲包 AndroidManifest.xml
        flavor_manifest = self.project_path / "src" / flavor_name / "AndroidManifest.xml"
        if flavor_manifest.exists():
            manifest_files.append(flavor_manifest)
        
        return manifest_files
    
    def _find_proguard_files(self) -> List[Path]:
        """查找 ProGuard 规则文件"""
        proguard_files = []
        
        # 查找 proguard-rules.pro 文件
        for proguard_file in self.project_path.rglob("proguard-rules.pro"):
            proguard_files.append(proguard_file)
        
        # 查找其他 ProGuard 相关文件
        for proguard_file in self.project_path.rglob("*.pro"):
            if proguard_file not in proguard_files:
                proguard_files.append(proguard_file)
        
        return proguard_files
    
    def _update_gradle_file(self, gradle_file: Path, renamed_resources: List[Dict]) -> bool:
        """更新 Gradle 文件"""
        try:
            with open(gradle_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original_content = content
            
            # 更新资源引用
            for resource in renamed_resources:
                old_name = resource['old_name']
                new_name = resource['new_name']
                resource_type = resource['resource_type']
                
                # 更新 R.type.old_name 格式的引用
                pattern = rf'\bR\.{resource_type}\.{re.escape(old_name)}\b'
                content = re.sub(pattern, f'R.{resource_type}.{new_name}', content)
                
                # 更新字符串中的资源引用
                pattern = rf'"{re.escape(old_name)}"'
                content = re.sub(pattern, f'"{new_name}"', content)
            
            # 如果内容有变化，写回文件
            if content != original_content:
                with open(gradle_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"更新 Gradle 文件失败: {gradle_file} - {str(e)}")
            return False
    
    def _update_manifest_file(self, manifest_file: Path, renamed_resources: List[Dict]) -> bool:
        """更新 AndroidManifest.xml 文件"""
        try:
            # 解析 XML 文件
            tree = ET.parse(manifest_file)
            root = tree.getroot()
            
            updated = False
            
            # 更新资源引用
            for resource in renamed_resources:
                old_name = resource['old_name']
                new_name = resource['new_name']
                resource_type = resource['resource_type']
                
                # 更新所有元素的属性
                for elem in root.iter():
                    for attr_name, attr_value in elem.attrib.items():
                        if self._is_resource_reference(attr_value, resource_type, old_name):
                            elem.attrib[attr_name] = attr_value.replace(old_name, new_name)
                            updated = True
            
            # 如果内容有变化，保存文件
            if updated:
                tree.write(manifest_file, encoding='utf-8', xml_declaration=True)
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"更新 AndroidManifest.xml 失败: {manifest_file} - {str(e)}")
            return False
    
    def _update_proguard_file(self, proguard_file: Path, renamed_resources: List[Dict]) -> bool:
        """更新 ProGuard 规则文件"""
        try:
            with open(proguard_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original_content = content
            
            # 更新资源引用
            for resource in renamed_resources:
                old_name = resource['old_name']
                new_name = resource['new_name']
                
                # 更新 ProGuard 规则中的资源引用
                pattern = rf'\b{re.escape(old_name)}\b'
                content = re.sub(pattern, new_name, content)
            
            # 如果内容有变化，写回文件
            if content != original_content:
                with open(proguard_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"更新 ProGuard 文件失败: {proguard_file} - {str(e)}")
            return False
    
    def _is_resource_reference(self, value: str, resource_type: str, resource_name: str) -> bool:
        """判断值是否为资源引用"""
        # 检查 @type/name 格式
        if re.match(rf'@\w+/{re.escape(resource_name)}\b', value):
            return True
        
        # 检查 android:type="@type/name" 格式
        if re.match(rf'@\w+/{re.escape(resource_name)}\b', value):
            return True
        
        return False
    
    def update_flavor_configuration(self, flavor_name: str, config: Dict) -> bool:
        """
        更新马甲包配置
        
        Args:
            flavor_name: 马甲包名称
            config: 配置信息
            
        Returns:
            是否更新成功
        """
        try:
            # 查找 app 模块的 build.gradle
            app_gradle = self.project_path / "app" / "build.gradle"
            if not app_gradle.exists():
                self.logger.warning("未找到 app 模块的 build.gradle 文件")
                return False
            
            with open(app_gradle, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否已有该马甲包的配置
            if f'productFlavors {{' in content and f'{flavor_name} {{' in content:
                self.logger.info(f"马甲包 '{flavor_name}' 配置已存在")
                return True
            
            # 添加马甲包配置
            flavor_config = self._generate_flavor_config(flavor_name, config)
            
            # 在 productFlavors 块中添加配置
            if 'productFlavors {' in content:
                # 在现有 productFlavors 块中添加
                pattern = r'(productFlavors\s*\{)'
                replacement = rf'\1\n        {flavor_name} {{\n{flavor_config}\n        }}'
                content = re.sub(pattern, replacement, content)
            else:
                # 创建新的 productFlavors 块
                android_block_pattern = r'(android\s*\{)'
                android_block_replacement = rf'\1\n    productFlavors {{\n        {flavor_name} {{\n{flavor_config}\n        }}\n    }}'
                content = re.sub(android_block_pattern, android_block_replacement, content)
            
            # 写回文件
            with open(app_gradle, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.logger.info(f"已添加马甲包 '{flavor_name}' 的配置")
            return True
            
        except Exception as e:
            self.logger.error(f"更新马甲包配置失败: {str(e)}")
            return False
    
    def _generate_flavor_config(self, flavor_name: str, config: Dict) -> str:
        """生成马甲包配置"""
        config_lines = []
        
        # 应用 ID
        if 'applicationId' in config:
            config_lines.append(f'            applicationId "{config["applicationId"]}"')
        
        # 版本名称
        if 'versionName' in config:
            config_lines.append(f'            versionName "{config["versionName"]}"')
        
        # 版本代码
        if 'versionCode' in config:
            config_lines.append(f'            versionCode {config["versionCode"]}')
        
        # 构建配置字段
        if 'buildConfigField' in config:
            for field in config['buildConfigField']:
                config_lines.append(f'            buildConfigField "{field["type"]}", "{field["name"]}", "{field["value"]}"')
        
        # 资源值
        if 'resValue' in config:
            for value in config['resValue']:
                config_lines.append(f'            resValue "{value["type"]}", "{value["name"]}", "{value["value"]}"')
        
        return '\n'.join(config_lines)
    
    def get_update_statistics(self) -> Dict:
        """获取更新统计信息"""
        return {
            'updated_files': self.updated_files,
            'total_updated': len(self.updated_files)
        }
