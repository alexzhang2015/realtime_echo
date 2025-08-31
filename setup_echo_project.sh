#!/bin/bash

# 创建新的Echo iOS项目

echo "正在设置Echo iOS项目..."

# 1. 创建项目目录结构
mkdir -p EchoApp/EchoApp.xcodeproj/project.xcworkspace
mkdir -p EchoApp/EchoApp/{Views,Services,Models}
mkdir -p EchoApp/EchoApp/Assets.xcassets/{AppIcon.appiconset,AccentColor.colorset}
mkdir -p EchoApp/EchoApp/Preview\ Content/Preview\ Assets.xcassets

# 2. 从备份项目复制源文件
if [ -d "Echo_broken" ]; then
    echo "从备份项目复制源文件..."
    cp Echo_broken/EchoApp.swift EchoApp/EchoApp/
    cp Echo_broken/Views/* EchoApp/EchoApp/Views/
    cp Echo_broken/Services/* EchoApp/EchoApp/Services/
    cp Echo_broken/Models/* EchoApp/EchoApp/Models/
    cp Echo_broken/Info.plist EchoApp/EchoApp/
elif [ -d "Echo/Echo" ]; then
    echo "从现有项目复制源文件..."
    cp Echo/Echo/EchoApp.swift EchoApp/EchoApp/
    cp Echo/Echo/Views/* EchoApp/EchoApp/Views/
    cp Echo/Echo/Services/* EchoApp/EchoApp/Services/
    cp Echo/Echo/Models/* EchoApp/EchoApp/Models/
    cp Echo/Echo/Info.plist EchoApp/EchoApp/
fi

echo "项目结构创建完成！"
echo "请打开Xcode并创建新的iOS App项目，名称为'EchoApp'，然后将源文件添加到项目中。"