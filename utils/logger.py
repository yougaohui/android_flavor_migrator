# -*- coding: utf-8 -*-
"""
日志工具 - 统一的日志记录管理
"""

import logging
import logging.config
from pathlib import Path
from typing import Optional

from config import LOG_CONFIG


def setup_logger(name: str, level: str = 'INFO', log_file: Optional[str] = None) -> logging.Logger:
    """
    设置日志记录器
    
    Args:
        name: 日志记录器名称
        level: 日志级别
        log_file: 日志文件路径（可选）
        
    Returns:
        配置好的日志记录器
    """
    # 创建日志记录器
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # 清除现有的处理器
    logger.handlers.clear()
    
    # 创建控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, level.upper()))
    console_formatter = logging.Formatter(
        '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # 创建文件处理器（如果指定了日志文件）
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s [%(levelname)s] %(name)s:%(lineno)d: %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    
    # 防止日志重复
    logger.propagate = False
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """
    获取日志记录器
    
    Args:
        name: 日志记录器名称
        
    Returns:
        日志记录器
    """
    return logging.getLogger(name)


class ColoredFormatter(logging.Formatter):
    """彩色日志格式化器"""
    
    # 颜色代码
    COLORS = {
        'DEBUG': '\033[36m',    # 青色
        'INFO': '\033[32m',     # 绿色
        'WARNING': '\033[33m',  # 黄色
        'ERROR': '\033[31m',    # 红色
        'CRITICAL': '\033[35m', # 紫色
        'RESET': '\033[0m'      # 重置
    }
    
    def format(self, record):
        # 获取原始格式
        formatted = super().format(record)
        
        # 添加颜色
        if record.levelname in self.COLORS:
            color = self.COLORS[record.levelname]
            reset = self.COLORS['RESET']
            formatted = f"{color}{formatted}{reset}"
        
        return formatted


def setup_colored_logger(name: str, level: str = 'INFO') -> logging.Logger:
    """
    设置彩色日志记录器
    
    Args:
        name: 日志记录器名称
        level: 日志级别
        
    Returns:
        配置好的彩色日志记录器
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    logger.handlers.clear()
    
    # 创建彩色控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, level.upper()))
    console_formatter = ColoredFormatter(
        '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    logger.propagate = False
    return logger


class ProgressLogger:
    """进度日志记录器"""
    
    def __init__(self, logger: logging.Logger, total: int, description: str = "处理中"):
        """
        初始化进度日志记录器
        
        Args:
            logger: 基础日志记录器
            total: 总数量
            description: 描述信息
        """
        self.logger = logger
        self.total = total
        self.current = 0
        self.description = description
        self.last_percent = -1
    
    def update(self, increment: int = 1, message: str = ""):
        """
        更新进度
        
        Args:
            increment: 增量
            message: 附加消息
        """
        self.current += increment
        percent = int((self.current / self.total) * 100)
        
        # 只在百分比变化时记录
        if percent != self.last_percent:
            self.last_percent = percent
            progress_bar = self._create_progress_bar(percent)
            log_message = f"{self.description}: {progress_bar} {percent}% ({self.current}/{self.total})"
            
            if message:
                log_message += f" - {message}"
            
            self.logger.info(log_message)
    
    def _create_progress_bar(self, percent: int, width: int = 20) -> str:
        """创建进度条"""
        filled = int(width * percent / 100)
        bar = '█' * filled + '░' * (width - filled)
        return f"[{bar}]"
    
    def complete(self, message: str = "完成"):
        """标记完成"""
        self.logger.info(f"{self.description}: {message} ({self.current}/{self.total})")


class FileLogger:
    """文件操作日志记录器"""
    
    def __init__(self, logger: logging.Logger):
        """
        初始化文件日志记录器
        
        Args:
            logger: 基础日志记录器
        """
        self.logger = logger
        self.operations = []
    
    def log_file_operation(self, operation: str, file_path: str, success: bool = True, 
                          message: str = ""):
        """
        记录文件操作
        
        Args:
            operation: 操作类型
            file_path: 文件路径
            success: 是否成功
            message: 附加消息
        """
        status = "成功" if success else "失败"
        log_message = f"文件{operation}: {file_path} - {status}"
        
        if message:
            log_message += f" - {message}"
        
        if success:
            self.logger.info(log_message)
        else:
            self.logger.error(log_message)
        
        # 记录操作历史
        self.operations.append({
            'operation': operation,
            'file_path': file_path,
            'success': success,
            'message': message,
            'timestamp': logging.Formatter().formatTime(logging.LogRecord(
                name='', level=0, pathname='', lineno=0, msg='', args=(), exc_info=None
            ))
        })
    
    def get_operations_summary(self) -> dict:
        """获取操作汇总"""
        total_operations = len(self.operations)
        successful_operations = sum(1 for op in self.operations if op['success'])
        failed_operations = total_operations - successful_operations
        
        return {
            'total': total_operations,
            'successful': successful_operations,
            'failed': failed_operations,
            'success_rate': (successful_operations / total_operations * 100) if total_operations > 0 else 0
        }
