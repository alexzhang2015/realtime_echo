#!/bin/bash

# Create directory structure
mkdir -p Echo/Echo.xcodeproj/project.xcworkspace
mkdir -p Echo/Echo/Views
mkdir -p Echo/Echo/Services  
mkdir -p Echo/Echo/Models
mkdir -p Echo/Echo/Assets.xcassets/AppIcon.appiconset
mkdir -p Echo/Echo/Assets.xcassets/AccentColor.colorset
mkdir -p Echo/Echo/Preview\ Content/Preview\ Assets.xcassets

# Copy source files from broken project
cp Echo_broken/EchoApp.swift Echo/Echo/
cp Echo_broken/Views/ContentView.swift Echo/Echo/Views/
cp Echo_broken/Views/LanguagePickerView.swift Echo/Echo/Views/
cp Echo_broken/Services/TranslationManager.swift Echo/Echo/Services/
cp Echo_broken/Services/NetworkManager.swift Echo/Echo/Services/
cp Echo_broken/Models/APIModels.swift Echo/Echo/Models/
cp Echo_broken/Info.plist Echo/Echo/

# Copy asset catalogs
cp -r Echo_broken/Assets.xcassets/* Echo/Echo/Assets.xcassets/
cp -r Echo_broken/Preview\ Content/Preview\ Assets.xcassets/* Echo/Echo/Preview\ Content/Preview\ Assets.xcassets/

echo "Project structure created successfully"