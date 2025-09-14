#!/bin/bash

# HIPP-RAR工具macOS打包脚本
# 此脚本用于将Python程序和调用的RAR执行程序打包成macOS下的独立应用程序

# 确保脚本在出错时退出
set -e

# 配置变量
APP_NAME="HIPP-RAR工具"
MAIN_SCRIPT="main.py"
OUTPUT_DIR="dist"
BUILD_DIR="build"
ICON_PATH=""
# 如果有图标文件，可以在这里设置路径
# ICON_PATH="icon.icns"

# 检查是否安装了pyinstaller
if ! command -v pyinstaller &> /dev/null
then
    echo "未找到pyinstaller，正在尝试安装..."
    pip3 install pyinstaller
    if [ $? -ne 0 ];
    then
        echo "安装pyinstaller失败，请手动安装后再运行此脚本。"
        echo "安装命令: pip3 install pyinstaller"
        exit 1
    fi
fi

# 清理之前的构建文件
echo "清理之前的构建文件..."
if [ -d "$OUTPUT_DIR" ];
then
    rm -rf "$OUTPUT_DIR"
fi
if [ -d "$BUILD_DIR" ];
then
    rm -rf "$BUILD_DIR"
fi
if [ -f "${APP_NAME}.spec" ];
then
    rm -f "${APP_NAME}.spec"
fi

# 确定当前架构
has_arm=$(sysctl -n machdep.cpu.brand_string | grep -i "apple")

# 打包Python程序
echo "正在使用pyinstaller打包Python程序..."
# 创建一个临时脚本来处理PyInstaller打包时的路径问题
temp_script="temp_packaging.py"
echo "" > "$temp_script"

if [ -z "$has_arm" ]; then
    # x86_64架构
    pyinstaller --name="$APP_NAME" \
                 --windowed \
                 --onefile \
                 --add-data="bin/rar-macos-x64-712:bin/rar-macos-x64-712" \
                 ${ICON_PATH:+--icon="$ICON_PATH"} \
                 "$MAIN_SCRIPT"
else
    # ARM架构
    pyinstaller --name="$APP_NAME" \
                 --windowed \
                 --onefile \
                 --add-data="bin/rar-macos-arm-712:bin/rar-macos-arm-712" \
                 ${ICON_PATH:+--icon="$ICON_PATH"} \
                 "$MAIN_SCRIPT"
fi

# 移除临时脚本
rm -f "$temp_script"

# 检查打包是否成功
if [ ! -d "$OUTPUT_DIR" ]; then
    echo "打包失败，未生成$OUTPUT_DIR目录。"
    exit 1
fi

# 在打包后的应用中设置RAR可执行文件权限
# 先找到RAR可执行文件的实际位置
echo "查找并设置RAR可执行文件权限..."
rar_files=$(find "$OUTPUT_DIR" -name "rar" -o -name "unrar")

if [ -z "$rar_files" ]; then
    echo "警告：未在打包后的应用中找到RAR可执行文件。尝试手动复制..."
    
    # 如果找不到RAR文件，手动复制
    if [ -z "$has_arm" ]; then
        # x86_64架构
        bin_dest="$OUTPUT_DIR/${APP_NAME}.app/Contents/Resources/bin/rar-macos-x64-712"
        mkdir -p "$bin_dest"
        cp -r "bin/rar-macos-x64-712"/* "$bin_dest/"
        chmod +x "$bin_dest/rar"
        chmod +x "$bin_dest/unrar"
    else
        # ARM架构
        bin_dest="$OUTPUT_DIR/${APP_NAME}.app/Contents/Resources/bin/rar-macos-arm-712"
        mkdir -p "$bin_dest"
        cp -r "bin/rar-macos-arm-712"/* "$bin_dest/"
        chmod +x "$bin_dest/rar"
        chmod +x "$bin_dest/unrar"
    fi
else
    # 为找到的所有RAR可执行文件设置权限
    for file in $rar_files; do
        chmod +x "$file"
        echo "已设置权限: $file"
    done
fi

# 清理临时文件
echo "清理临时文件..."
if [ -d "$BUILD_DIR" ];
then
    rm -rf "$BUILD_DIR"
fi
if [ -f "${APP_NAME}.spec" ];
then
    rm -f "${APP_NAME}.spec"
fi

# 提示用户打包完成
echo ""
echo "🎉 打包完成！"
echo "应用程序已生成在: $OUTPUT_DIR/${APP_NAME}.app"
echo "您可以将此应用程序复制到应用程序文件夹中使用。"
echo ""
echo "注意事项："
echo "1. 首次运行时，macOS可能会显示安全警告，请在'系统偏好设置 > 安全性与隐私'中允许运行。"
echo "2. 如果应用程序无法正常工作，请确保bin目录下的RAR可执行文件有正确的权限。"
echo "3. 如有问题，可以重新运行此脚本进行重新打包。"