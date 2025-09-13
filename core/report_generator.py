# -*- coding: utf-8 -*-
"""
报告生成器 - 生成迁移报告和日志
"""

import os
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
import xml.etree.ElementTree as ET

from config import PROJECT_NAME, VERSION


class ReportGenerator:
    """迁移报告生成器"""
    
    def __init__(self, project_path: Path, logger):
        """
        初始化报告生成器
        
        Args:
            project_path: Android 项目根路径
            logger: 日志记录器
        """
        self.project_path = project_path
        self.logger = logger
        self.reports_dir = self.project_path / "migration_reports"
        self.reports_dir.mkdir(exist_ok=True)
    
    def generate_migration_report(self, flavor_name: str, conflicts_info: Dict, 
                                rename_results: Dict, gradle_results: Dict) -> str:
        """
        生成迁移报告
        
        Args:
            flavor_name: 马甲包名称
            conflicts_info: 冲突信息
            rename_results: 重命名结果
            gradle_results: Gradle 更新结果
            
        Returns:
            报告文件路径
        """
        self.logger.info(f"生成马甲包 '{flavor_name}' 的迁移报告...")
        
        # 生成报告数据
        report_data = self._build_report_data(flavor_name, conflicts_info, rename_results, gradle_results)
        
        # 生成 HTML 报告
        html_report_path = self._generate_html_report(flavor_name, report_data)
        
        # 生成 JSON 报告
        json_report_path = self._generate_json_report(flavor_name, report_data)
        
        # 生成 Markdown 报告
        md_report_path = self._generate_markdown_report(flavor_name, report_data)
        
        self.logger.info(f"迁移报告已生成:")
        self.logger.info(f"  HTML: {html_report_path}")
        self.logger.info(f"  JSON: {json_report_path}")
        self.logger.info(f"  Markdown: {md_report_path}")
        
        return str(html_report_path)
    
    def _build_report_data(self, flavor_name: str, conflicts_info: Dict, 
                          rename_results: Dict, gradle_results: Dict) -> Dict:
        """构建报告数据"""
        return {
            'project_info': {
                'name': PROJECT_NAME,
                'version': VERSION,
                'project_path': str(self.project_path),
                'flavor_name': flavor_name,
                'generated_at': datetime.now().isoformat()
            },
            'conflicts': {
                'total': conflicts_info.get('total', 0),
                'details': conflicts_info.get('conflicts', [])
            },
            'rename_results': {
                'total_renamed': rename_results.get('count', 0),
                'prefix': rename_results.get('prefix', ''),
                'suffix': rename_results.get('suffix', ''),
                'renamed_resources': rename_results.get('renamed_resources', [])
            },
            'gradle_updates': {
                'total_updated': gradle_results.get('total_updated', 0),
                'updated_files': gradle_results.get('updated_files', [])
            },
            'summary': {
                'success': True,
                'total_conflicts': conflicts_info.get('total', 0),
                'total_renamed': rename_results.get('count', 0),
                'total_gradle_updated': gradle_results.get('total_updated', 0)
            }
        }
    
    def _generate_html_report(self, flavor_name: str, report_data: Dict) -> Path:
        """生成 HTML 报告"""
        html_content = self._build_html_content(report_data)
        
        report_file = self.reports_dir / f"migration_report_{flavor_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return report_file
    
    def _generate_json_report(self, flavor_name: str, report_data: Dict) -> Path:
        """生成 JSON 报告"""
        report_file = self.reports_dir / f"migration_report_{flavor_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        return report_file
    
    def _generate_markdown_report(self, flavor_name: str, report_data: Dict) -> Path:
        """生成 Markdown 报告"""
        md_content = self._build_markdown_content(report_data)
        
        report_file = self.reports_dir / f"migration_report_{flavor_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        return report_file
    
    def _build_html_content(self, report_data: Dict) -> str:
        """构建 HTML 内容"""
        project_info = report_data['project_info']
        conflicts = report_data['conflicts']
        rename_results = report_data['rename_results']
        gradle_updates = report_data['gradle_updates']
        summary = report_data['summary']
        
        html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Android 马甲包资源迁移报告</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
        }}
        .header {{
            text-align: center;
            border-bottom: 3px solid #007acc;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }}
        .header h1 {{
            color: #007acc;
            margin: 0;
            font-size: 2.5em;
        }}
        .header p {{
            color: #666;
            margin: 10px 0 0 0;
        }}
        .section {{
            margin-bottom: 30px;
            padding: 20px;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            background-color: #fafafa;
        }}
        .section h2 {{
            color: #333;
            border-bottom: 2px solid #007acc;
            padding-bottom: 10px;
            margin-top: 0;
        }}
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .stat-number {{
            font-size: 2em;
            font-weight: bold;
            color: #007acc;
        }}
        .stat-label {{
            color: #666;
            margin-top: 5px;
        }}
        .conflict-item {{
            background: white;
            padding: 15px;
            margin: 10px 0;
            border-left: 4px solid #ff6b6b;
            border-radius: 4px;
        }}
        .renamed-item {{
            background: white;
            padding: 15px;
            margin: 10px 0;
            border-left: 4px solid #51cf66;
            border-radius: 4px;
        }}
        .file-list {{
            background: white;
            padding: 15px;
            margin: 10px 0;
            border-radius: 4px;
            font-family: monospace;
        }}
        .success {{
            color: #51cf66;
            font-weight: bold;
        }}
        .warning {{
            color: #ffa502;
            font-weight: bold;
        }}
        .error {{
            color: #ff6b6b;
            font-weight: bold;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #e0e0e0;
            color: #666;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Android 马甲包资源迁移报告</h1>
            <p>{project_info['name']} v{project_info['version']}</p>
            <p>生成时间: {project_info['generated_at']}</p>
        </div>
        
        <div class="section">
            <h2>项目信息</h2>
            <p><strong>项目路径:</strong> {project_info['project_path']}</p>
            <p><strong>马甲包名称:</strong> {project_info['flavor_name']}</p>
        </div>
        
        <div class="section">
            <h2>迁移统计</h2>
            <div class="stats">
                <div class="stat-card">
                    <div class="stat-number">{summary['total_conflicts']}</div>
                    <div class="stat-label">资源冲突</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{summary['total_renamed']}</div>
                    <div class="stat-label">重命名资源</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{summary['total_gradle_updated']}</div>
                    <div class="stat-label">更新文件</div>
                </div>
            </div>
        </div>
        
        <div class="section">
            <h2>资源冲突详情</h2>
        """
        
        if conflicts['total'] > 0:
            html += f"<p>发现 {conflicts['total']} 个资源冲突:</p>"
            for conflict in conflicts['details']:
                html += f"""
                <div class="conflict-item">
                    <strong>{conflict['resource_type']}/{conflict['resource_name']}</strong><br>
                    <small>严重程度: {conflict['severity']}</small><br>
                    <small>主包路径: {conflict['main_path']}</small><br>
                    <small>马甲包路径: {conflict['flavor_path']}</small>
                </div>
                """
        else:
            html += "<p class='success'>未发现资源冲突</p>"
        
        html += """
        </div>
        
        <div class="section">
            <h2>重命名结果</h2>
        """
        
        if rename_results['total_renamed'] > 0:
            html += f"<p>成功重命名 {rename_results['total_renamed']} 个资源:</p>"
            if rename_results['prefix']:
                html += f"<p><strong>前缀:</strong> {rename_results['prefix']}</p>"
            if rename_results['suffix']:
                html += f"<p><strong>后缀:</strong> {rename_results['suffix']}</p>"
            
            for resource in rename_results['renamed_resources']:
                html += f"""
                <div class="renamed-item">
                    <strong>{resource['resource_type']}/{resource['old_name']}</strong> → 
                    <strong>{resource['new_name']}</strong><br>
                    <small>重命名文件数: {len(resource['renamed_files'])}</small>
                </div>
                """
        else:
            html += "<p>无需重命名资源</p>"
        
        html += """
        </div>
        
        <div class="section">
            <h2>Gradle 文件更新</h2>
        """
        
        if gradle_updates['total_updated'] > 0:
            html += f"<p>更新了 {gradle_updates['total_updated']} 个文件:</p>"
            html += "<div class='file-list'>"
            for file_path in gradle_updates['updated_files']:
                html += f"<div>{file_path}</div>"
            html += "</div>"
        else:
            html += "<p>无需更新 Gradle 文件</p>"
        
        html += f"""
        </div>
        
        <div class="footer">
            <p>报告由 {project_info['name']} v{project_info['version']} 自动生成</p>
        </div>
    </div>
</body>
</html>
        """
        
        return html
    
    def _build_markdown_content(self, report_data: Dict) -> str:
        """构建 Markdown 内容"""
        project_info = report_data['project_info']
        conflicts = report_data['conflicts']
        rename_results = report_data['rename_results']
        gradle_updates = report_data['gradle_updates']
        summary = report_data['summary']
        
        md = f"""# Android 马甲包资源迁移报告

## 项目信息

- **项目名称**: {project_info['name']} v{project_info['version']}
- **项目路径**: {project_info['project_path']}
- **马甲包名称**: {project_info['flavor_name']}
- **生成时间**: {project_info['generated_at']}

## 迁移统计

| 项目 | 数量 |
|------|------|
| 资源冲突 | {summary['total_conflicts']} |
| 重命名资源 | {summary['total_renamed']} |
| 更新文件 | {summary['total_gradle_updated']} |

## 资源冲突详情

"""
        
        if conflicts['total'] > 0:
            md += f"发现 {conflicts['total']} 个资源冲突:\n\n"
            for conflict in conflicts['details']:
                md += f"### {conflict['resource_type']}/{conflict['resource_name']}\n"
                md += f"- **严重程度**: {conflict['severity']}\n"
                md += f"- **主包路径**: {conflict['main_path']}\n"
                md += f"- **马甲包路径**: {conflict['flavor_path']}\n\n"
        else:
            md += "✅ 未发现资源冲突\n\n"
        
        md += "## 重命名结果\n\n"
        
        if rename_results['total_renamed'] > 0:
            md += f"成功重命名 {rename_results['total_renamed']} 个资源:\n\n"
            if rename_results['prefix']:
                md += f"- **前缀**: {rename_results['prefix']}\n"
            if rename_results['suffix']:
                md += f"- **后缀**: {rename_results['suffix']}\n"
            md += "\n"
            
            for resource in rename_results['renamed_resources']:
                md += f"### {resource['resource_type']}/{resource['old_name']} → {resource['new_name']}\n"
                md += f"- 重命名文件数: {len(resource['renamed_files'])}\n\n"
        else:
            md += "无需重命名资源\n\n"
        
        md += "## Gradle 文件更新\n\n"
        
        if gradle_updates['total_updated'] > 0:
            md += f"更新了 {gradle_updates['total_updated']} 个文件:\n\n"
            for file_path in gradle_updates['updated_files']:
                md += f"- {file_path}\n"
        else:
            md += "无需更新 Gradle 文件\n\n"
        
        md += f"---\n\n*报告由 {project_info['name']} v{project_info['version']} 自动生成*"
        
        return md
    
    def generate_summary_report(self, all_reports: List[Dict]) -> str:
        """生成汇总报告"""
        self.logger.info("生成汇总报告...")
        
        total_conflicts = sum(r['summary']['total_conflicts'] for r in all_reports)
        total_renamed = sum(r['summary']['total_renamed'] for r in all_reports)
        total_updated = sum(r['summary']['total_gradle_updated'] for r in all_reports)
        
        summary_data = {
            'project_info': {
                'name': PROJECT_NAME,
                'version': VERSION,
                'project_path': str(self.project_path),
                'generated_at': datetime.now().isoformat()
            },
            'summary': {
                'total_flavors': len(all_reports),
                'total_conflicts': total_conflicts,
                'total_renamed': total_renamed,
                'total_updated': total_updated
            },
            'flavors': all_reports
        }
        
        # 生成 HTML 汇总报告
        html_content = self._build_summary_html_content(summary_data)
        summary_file = self.reports_dir / f"migration_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        self.logger.info(f"汇总报告已生成: {summary_file}")
        return str(summary_file)
    
    def _build_summary_html_content(self, summary_data: Dict) -> str:
        """构建汇总报告 HTML 内容"""
        # 这里可以实现汇总报告的 HTML 生成逻辑
        # 为了简洁，这里返回一个简单的 HTML 结构
        return f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>Android 马甲包资源迁移汇总报告</title>
</head>
<body>
    <h1>Android 马甲包资源迁移汇总报告</h1>
    <p>总马甲包数: {summary_data['summary']['total_flavors']}</p>
    <p>总冲突数: {summary_data['summary']['total_conflicts']}</p>
    <p>总重命名数: {summary_data['summary']['total_renamed']}</p>
    <p>总更新文件数: {summary_data['summary']['total_updated']}</p>
</body>
</html>
        """
