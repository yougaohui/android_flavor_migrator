# Android 马甲包资源迁移框架

## 项目简介

这是一个专门用于解决 Android Studio Gradle 8.9 中马甲包资源命名冲突问题的 Python 框架。当主包和马甲包使用相同的资源名称时，Gradle 8.9 会报错，此框架可以自动检测并重命名冲突的资源。

## 功能特性

- 🔍 **资源冲突检测**: 自动扫描主包和马甲包中的重复资源
- 🔄 **智能重命名**: 为马甲包资源添加前缀或后缀避免冲突
- 📱 **多资源类型支持**: 支持 drawable、layout、values、mipmap 等所有资源类型
- ⚙️ **Gradle 配置更新**: 自动更新 build.gradle 文件中的资源引用
- 📊 **详细报告**: 生成完整的迁移报告和日志
- 🎯 **批量处理**: 支持整个项目的批量迁移

## 支持的资源类型

- `drawable/` - 图片资源
- `layout/` - 布局文件
- `values/` - 字符串、颜色、样式等
- `mipmap/` - 应用图标
- `raw/` - 原始文件
- `anim/` - 动画文件
- `xml/` - XML 配置文件

## 安装要求

- Python 3.7+
- Android 项目结构

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 检查资源冲突
python main.py --project_path ./examples/sample_project --flavor_name premium --check-only

# 运行迁移
python main.py --project_path ./examples/sample_project --flavor_name premium --prefix "premium_"

# 运行示例
python example_usage.py
```

## 使用示例

```bash
# 检测资源冲突
python main.py --project_path ./MyApp --check-only

# 迁移马甲包资源
python main.py --project_path ./MyApp --flavor_name premium --prefix "premium_"

# 批量迁移多个马甲包
python main.py --project_path ./MyApp --flavor_name premium,free --prefix "premium_,free_"
```

## 项目结构

```
android_flavor_migrator/
├── main.py                 # 主程序入口
├── requirements.txt        # 依赖包
├── config.py              # 配置文件
├── core/                  # 核心模块
│   ├── __init__.py
│   ├── resource_scanner.py    # 资源扫描器
│   ├── resource_renamer.py    # 资源重命名器
│   ├── gradle_updater.py      # Gradle 更新器
│   └── report_generator.py    # 报告生成器
├── utils/                 # 工具模块
│   ├── __init__.py
│   ├── file_utils.py         # 文件操作工具
│   ├── logger.py             # 日志工具
│   └── validator.py          # 验证工具
└── examples/              # 示例项目
    └── sample_project/
```

## 许可证

MIT License
