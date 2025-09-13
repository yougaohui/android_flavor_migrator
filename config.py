# -*- coding: utf-8 -*-
"""
Android 马甲包资源迁移框架配置文件
"""

import os
from pathlib import Path

# 项目配置
PROJECT_NAME = "Android Flavor Migrator"
VERSION = "1.0.0"

# 支持的资源类型
SUPPORTED_RESOURCE_TYPES = [
    'drawable',
    'layout', 
    'values',
    'mipmap',
    'raw',
    'anim',
    'xml',
    'color',
    'menu',
    'font'
]

# 资源文件扩展名映射
RESOURCE_EXTENSIONS = {
    'drawable': ['.png', '.jpg', '.jpeg', '.gif', '.webp', '.xml'],
    'layout': ['.xml'],
    'values': ['.xml'],
    'mipmap': ['.png', '.jpg', '.jpeg', '.gif', '.webp', '.xml'],
    'raw': ['.mp3', '.wav', '.ogg', '.mp4', '.avi', '.txt', '.json'],
    'anim': ['.xml'],
    'xml': ['.xml'],
    'color': ['.xml'],
    'menu': ['.xml'],
    'font': ['.ttf', '.otf']
}

# Android 项目标准目录结构
ANDROID_DIRS = {
    'main': 'src/main',
    'test': 'src/test',
    'androidTest': 'src/androidTest'
}

# 默认配置
DEFAULT_CONFIG = {
    'backup_enabled': True,
    'backup_suffix': '_backup',
    'log_level': 'INFO',
    'max_file_size': 10 * 1024 * 1024,  # 10MB
    'exclude_patterns': [
        '*.class',
        '*.jar',
        '*.dex',
        'build/**',
        '.gradle/**',
        '.idea/**'
    ]
}

# 日志配置
LOG_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
        },
        'detailed': {
            'format': '%(asctime)s [%(levelname)s] %(name)s:%(lineno)d: %(message)s'
        }
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'level': 'INFO',
            'formatter': 'standard',
            'stream': 'ext://sys.stdout'
        },
        'file': {
            'class': 'logging.FileHandler',
            'level': 'DEBUG',
            'formatter': 'detailed',
            'filename': 'flavor_migration.log',
            'mode': 'w'
        }
    },
    'loggers': {
        '': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False
        }
    }
}

# 错误消息
ERROR_MESSAGES = {
    'project_not_found': '项目路径不存在: {path}',
    'invalid_flavor': '无效的马甲包名称: {flavor}',
    'no_conflicts': '未发现资源冲突',
    'backup_failed': '备份失败: {error}',
    'rename_failed': '重命名失败: {error}',
    'gradle_update_failed': 'Gradle 更新失败: {error}'
}

# 成功消息
SUCCESS_MESSAGES = {
    'migration_complete': '马甲包迁移完成',
    'conflicts_found': '发现 {count} 个资源冲突',
    'backup_created': '备份已创建: {path}',
    'resources_renamed': '已重命名 {count} 个资源文件'
}
