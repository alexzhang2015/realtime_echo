# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Echo is a real-time translation iOS app designed for daily meeting use, enabling seamless communication across language barriers in professional environments.

## Development Commands

### iOS Development
```bash
# Open project in Xcode
open Echo.xcodeproj
# or if using CocoaPods/SPM workspace
open Echo.xcworkspace

# Build for simulator
xcodebuild -project Echo.xcodeproj -scheme Echo -destination 'platform=iOS Simulator,name=iPhone 15' build

# Run tests
xcodebuild test -project Echo.xcodeproj -scheme Echo -destination 'platform=iOS Simulator,name=iPhone 15'

# Clean build
xcodebuild clean -project Echo.xcodeproj -scheme Echo
```

### SwiftLint (Code Quality)
```bash
# Install SwiftLint
brew install swiftlint

# Lint entire project
swiftlint

# Auto-fix issues
swiftlint --fix
```

## Architecture

### Core Components

- **AudioManager**: Handles real-time audio capture and processing using AVAudioEngine
- **TranslationService**: Manages translation API calls (likely Azure Cognitive Services or Google Translate)
- **SpeechRecognizer**: Uses Speech framework for speech-to-text conversion
- **TextToSpeech**: Handles text-to-speech output using AVSpeechSynthesizer
- **MeetingViewController**: Main meeting interface with audio controls and translation display
- **LanguagePicker**: Language selection interface for source/target languages
- **SettingsManager**: App configuration and preferences

### Data Flow

1. Audio input → SpeechRecognizer → TranslationService → Display/TTS output
2. Real-time processing with buffering for continuous speech
3. Meeting session management with participant language preferences

### Key Frameworks
- Speech (speech recognition)
- AVFoundation (audio processing)
- Network (API communication)
- UIKit (iOS 14+ UI components)
- Combine (reactive programming for real-time updates)

### Privacy & Permissions
- Microphone access (NSMicrophoneUsageDescription)
- Speech recognition (NSSpeechRecognitionUsageDescription)
- Network requests to translation services

## Project Structure

```
Echo/
├── Models/           # Data models and translation objects
├── Services/         # Translation, audio, and network services
├── Views/           # SwiftUI views and UIKit components
├── Controllers/     # View controllers for main app flow
├── Utilities/       # Helper functions and extensions
├── Resources/       # Localizations, assets, sounds
└── Supporting Files/ # Info.plist, entitlements
```

## Development Guidelines

### Translation Service Integration
- Implement offline fallback for basic phrases
- Cache common translations to reduce API calls
- Handle network timeouts gracefully for meeting continuity
- Support multiple translation providers (Azure, Google, Apple)

### Audio Processing
- Use low-latency audio buffers (512-1024 samples)
- Implement noise cancellation for meeting environments
- Support background audio processing
- Handle interruptions (calls, notifications)

### Real-time Features
- WebSocket connections for multi-participant meetings
- Local processing first, cloud enhancement second
- Optimize for battery life during long meetings
- Implement speaker identification for multi-person conversations

### UI/UX Considerations
- Large, readable text for translated content
- Quick language switching (swipe gestures)
- Visual indicators for active translation
- Accessibility support (VoiceOver, Dynamic Type)

## Testing Strategy

### Unit Tests
- Translation accuracy and caching
- Audio buffer management
- API response handling
- Language detection reliability

### Integration Tests
- End-to-end translation flow
- Audio input/output pipeline
- Network connectivity scenarios
- Permission handling

### UI Tests
- Meeting flow navigation
- Language picker functionality
- Settings persistence
- Accessibility compliance

## Performance Considerations

- Memory management for continuous audio processing
- Translation result caching strategy
- Battery optimization for extended meeting use
- Network usage monitoring and optimization

## Configuration Files

Key configuration should be stored in:
- `Config.plist` for API endpoints and keys
- `UserDefaults` for user preferences
- Keychain for sensitive translation API keys