# -*- coding: utf-8 -*-
"""
文件操作工具 - 提供文件系统操作的便捷方法
"""

import os
import shutil
import hashlib
from pathlib import Path
from typing import List, Dict, Optional, Union, Tuple
import fnmatch


class FileUtils:
    """文件操作工具类"""
    
    @staticmethod
    def ensure_directory(path: Union[str, Path]) -> Path:
        """
        确保目录存在，如果不存在则创建
        
        Args:
            path: 目录路径
            
        Returns:
            目录路径对象
        """
        dir_path = Path(path)
        dir_path.mkdir(parents=True, exist_ok=True)
        return dir_path
    
    @staticmethod
    def copy_file(src: Union[str, Path], dst: Union[str, Path], 
                  overwrite: bool = False) -> bool:
        """
        复制文件
        
        Args:
            src: 源文件路径
            dst: 目标文件路径
            overwrite: 是否覆盖已存在的文件
            
        Returns:
            是否复制成功
        """
        try:
            src_path = Path(src)
            dst_path = Path(dst)
            
            if not src_path.exists():
                return False
            
            if dst_path.exists() and not overwrite:
                return False
            
            # 确保目标目录存在
            FileUtils.ensure_directory(dst_path.parent)
            
            shutil.copy2(src_path, dst_path)
            return True
            
        except Exception:
            return False
    
    @staticmethod
    def move_file(src: Union[str, Path], dst: Union[str, Path], 
                  overwrite: bool = False) -> bool:
        """
        移动文件
        
        Args:
            src: 源文件路径
            dst: 目标文件路径
            overwrite: 是否覆盖已存在的文件
            
        Returns:
            是否移动成功
        """
        try:
            src_path = Path(src)
            dst_path = Path(dst)
            
            if not src_path.exists():
                return False
            
            if dst_path.exists() and not overwrite:
                return False
            
            # 确保目标目录存在
            FileUtils.ensure_directory(dst_path.parent)
            
            shutil.move(str(src_path), str(dst_path))
            return True
            
        except Exception:
            return False
    
    @staticmethod
    def delete_file(file_path: Union[str, Path]) -> bool:
        """
        删除文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否删除成功
        """
        try:
            path = Path(file_path)
            if path.exists():
                path.unlink()
                return True
            return False
        except Exception:
            return False
    
    @staticmethod
    def delete_directory(dir_path: Union[str, Path], recursive: bool = True) -> bool:
        """
        删除目录
        
        Args:
            dir_path: 目录路径
            recursive: 是否递归删除
            
        Returns:
            是否删除成功
        """
        try:
            path = Path(dir_path)
            if path.exists():
                if recursive:
                    shutil.rmtree(path)
                else:
                    path.rmdir()
                return True
            return False
        except Exception:
            return False
    
    @staticmethod
    def find_files(directory: Union[str, Path], pattern: str, 
                   recursive: bool = True) -> List[Path]:
        """
        查找匹配模式的文件
        
        Args:
            directory: 搜索目录
            pattern: 文件名模式（支持通配符）
            recursive: 是否递归搜索
            
        Returns:
            匹配的文件路径列表
        """
        files = []
        dir_path = Path(directory)
        
        if not dir_path.exists():
            return files
        
        if recursive:
            for file_path in dir_path.rglob('*'):
                if file_path.is_file() and fnmatch.fnmatch(file_path.name, pattern):
                    files.append(file_path)
        else:
            for file_path in dir_path.iterdir():
                if file_path.is_file() and fnmatch.fnmatch(file_path.name, pattern):
                    files.append(file_path)
        
        return files
    
    @staticmethod
    def find_directories(directory: Union[str, Path], pattern: str, 
                        recursive: bool = True) -> List[Path]:
        """
        查找匹配模式的目录
        
        Args:
            directory: 搜索目录
            pattern: 目录名模式（支持通配符）
            recursive: 是否递归搜索
            
        Returns:
            匹配的目录路径列表
        """
        directories = []
        dir_path = Path(directory)
        
        if not dir_path.exists():
            return directories
        
        if recursive:
            for subdir in dir_path.rglob('*'):
                if subdir.is_dir() and fnmatch.fnmatch(subdir.name, pattern):
                    directories.append(subdir)
        else:
            for subdir in dir_path.iterdir():
                if subdir.is_dir() and fnmatch.fnmatch(subdir.name, pattern):
                    directories.append(subdir)
        
        return directories
    
    @staticmethod
    def get_file_size(file_path: Union[str, Path]) -> int:
        """
        获取文件大小
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件大小（字节）
        """
        try:
            return Path(file_path).stat().st_size
        except Exception:
            return 0
    
    @staticmethod
    def get_file_hash(file_path: Union[str, Path], algorithm: str = 'md5') -> str:
        """
        计算文件哈希值
        
        Args:
            file_path: 文件路径
            algorithm: 哈希算法（md5, sha1, sha256）
            
        Returns:
            文件哈希值
        """
        try:
            hash_obj = hashlib.new(algorithm)
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_obj.update(chunk)
            return hash_obj.hexdigest()
        except Exception:
            return ""
    
    @staticmethod
    def compare_files(file1: Union[str, Path], file2: Union[str, Path]) -> bool:
        """
        比较两个文件是否相同
        
        Args:
            file1: 第一个文件路径
            file2: 第二个文件路径
            
        Returns:
            文件是否相同
        """
        try:
            path1 = Path(file1)
            path2 = Path(file2)
            
            if not path1.exists() or not path2.exists():
                return False
            
            # 先比较文件大小
            if path1.stat().st_size != path2.stat().st_size:
                return False
            
            # 再比较文件内容
            return FileUtils.get_file_hash(path1) == FileUtils.get_file_hash(path2)
            
        except Exception:
            return False
    
    @staticmethod
    def backup_file(file_path: Union[str, Path], backup_suffix: str = '_backup') -> Optional[Path]:
        """
        备份文件
        
        Args:
            file_path: 文件路径
            backup_suffix: 备份文件后缀
            
        Returns:
            备份文件路径，如果失败返回 None
        """
        try:
            path = Path(file_path)
            if not path.exists():
                return None
            
            backup_path = path.with_suffix(path.suffix + backup_suffix)
            counter = 1
            while backup_path.exists():
                backup_path = path.with_suffix(f"{path.suffix}{backup_suffix}_{counter}")
                counter += 1
            
            shutil.copy2(path, backup_path)
            return backup_path
            
        except Exception:
            return None
    
    @staticmethod
    def restore_file(backup_path: Union[str, Path], original_path: Union[str, Path]) -> bool:
        """
        从备份恢复文件
        
        Args:
            backup_path: 备份文件路径
            original_path: 原始文件路径
            
        Returns:
            是否恢复成功
        """
        try:
            backup = Path(backup_path)
            original = Path(original_path)
            
            if not backup.exists():
                return False
            
            # 确保原始文件目录存在
            FileUtils.ensure_directory(original.parent)
            
            shutil.copy2(backup, original)
            return True
            
        except Exception:
            return False
    
    @staticmethod
    def read_text_file(file_path: Union[str, Path], encoding: str = 'utf-8') -> str:
        """
        读取文本文件
        
        Args:
            file_path: 文件路径
            encoding: 文件编码
            
        Returns:
            文件内容
        """
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except Exception:
            return ""
    
    @staticmethod
    def write_text_file(file_path: Union[str, Path], content: str, 
                       encoding: str = 'utf-8') -> bool:
        """
        写入文本文件
        
        Args:
            file_path: 文件路径
            content: 文件内容
            encoding: 文件编码
            
        Returns:
            是否写入成功
        """
        try:
            path = Path(file_path)
            FileUtils.ensure_directory(path.parent)
            
            with open(path, 'w', encoding=encoding) as f:
                f.write(content)
            return True
            
        except Exception:
            return False
    
    @staticmethod
    def append_text_file(file_path: Union[str, Path], content: str, 
                        encoding: str = 'utf-8') -> bool:
        """
        追加文本到文件
        
        Args:
            file_path: 文件路径
            content: 追加内容
            encoding: 文件编码
            
        Returns:
            是否追加成功
        """
        try:
            path = Path(file_path)
            FileUtils.ensure_directory(path.parent)
            
            with open(path, 'a', encoding=encoding) as f:
                f.write(content)
            return True
            
        except Exception:
            return False
    
    @staticmethod
    def get_directory_size(dir_path: Union[str, Path]) -> int:
        """
        获取目录大小
        
        Args:
            dir_path: 目录路径
            
        Returns:
            目录大小（字节）
        """
        try:
            total_size = 0
            for file_path in Path(dir_path).rglob('*'):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
            return total_size
        except Exception:
            return 0
    
    @staticmethod
    def get_file_info(file_path: Union[str, Path]) -> Dict:
        """
        获取文件信息
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件信息字典
        """
        try:
            path = Path(file_path)
            if not path.exists():
                return {}
            
            stat = path.stat()
            return {
                'name': path.name,
                'path': str(path),
                'size': stat.st_size,
                'created': stat.st_ctime,
                'modified': stat.st_mtime,
                'is_file': path.is_file(),
                'is_dir': path.is_dir(),
                'extension': path.suffix,
                'parent': str(path.parent)
            }
        except Exception:
            return {}
    
    @staticmethod
    def clean_directory(dir_path: Union[str, Path], 
                       exclude_patterns: List[str] = None) -> int:
        """
        清理目录（删除临时文件等）
        
        Args:
            dir_path: 目录路径
            exclude_patterns: 排除模式列表
            
        Returns:
            删除的文件数量
        """
        if exclude_patterns is None:
            exclude_patterns = []
        
        deleted_count = 0
        dir_path = Path(dir_path)
        
        if not dir_path.exists():
            return 0
        
        for file_path in dir_path.rglob('*'):
            if file_path.is_file():
                # 检查是否应该排除
                should_exclude = False
                for pattern in exclude_patterns:
                    if fnmatch.fnmatch(file_path.name, pattern):
                        should_exclude = True
                        break
                
                if not should_exclude:
                    try:
                        file_path.unlink()
                        deleted_count += 1
                    except Exception:
                        pass
        
        return deleted_count
