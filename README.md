# Echo - Real-time Translation iOS App

Echo is a real-time translation iOS app designed for daily meeting use, enabling seamless communication across language barriers in professional environments.

## Features

- **Real-time Speech Translation**: Live translation during meetings and conversations
- **Multi-language Support**: Support for multiple source and target languages
- **Meeting Mode**: Optimized for professional meeting environments
- **Offline Fallback**: Basic phrase translation when internet is unavailable
- **Speaker Recognition**: Identify different speakers in multi-person conversations
- **Low Latency Audio**: Optimized for real-time communication

## Requirements

- iOS 14.0+
- Xcode 13.0+
- Swift 5.5+
- Microphone and Speech Recognition permissions

## Installation

### Prerequisites

1. Install SwiftLint for code quality:
```bash
brew install swiftlint
```

### Setup

1. Clone the repository:
```bash
git clone [repository-url]
cd echo
```

2. Open the project:
```bash
# If using regular Xcode project
open Echo.xcodeproj

# If using workspace (CocoaPods/SPM)
open Echo.xcworkspace
```

3. Configure API keys:
   - Copy `Config.plist.template` to `Config.plist`
   - Add your translation service API keys

## Development

### Build Commands

```bash
# Build for simulator
xcodebuild -project Echo.xcodeproj -scheme Echo -destination 'platform=iOS Simulator,name=iPhone 15' build

# Run tests
xcodebuild test -project Echo.xcodeproj -scheme Echo -destination 'platform=iOS Simulator,name=iPhone 15'

# Clean build
xcodebuild clean -project Echo.xcodeproj -scheme Echo

# Lint code
swiftlint

# Auto-fix linting issues
swiftlint --fix
```

### Project Structure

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

## Architecture

### Core Components

- **AudioManager**: Real-time audio capture and processing using AVAudioEngine
- **TranslationService**: Translation API integration (Azure Cognitive Services/Google Translate)
- **SpeechRecognizer**: Speech-to-text conversion using Speech framework
- **TextToSpeech**: Text-to-speech output using AVSpeechSynthesizer
- **MeetingViewController**: Main meeting interface with audio controls
- **LanguagePicker**: Language selection interface
- **SettingsManager**: App configuration and preferences

### Data Flow

1. **Audio Input** → **Speech Recognition** → **Translation Service** → **Display/TTS Output**
2. Real-time processing with buffering for continuous speech
3. Meeting session management with participant language preferences

### Key Frameworks

- **Speech**: Speech recognition capabilities
- **AVFoundation**: Audio processing and synthesis
- **Network**: API communication
- **UIKit**: iOS UI components (iOS 14+)
- **Combine**: Reactive programming for real-time updates

## Privacy & Permissions

The app requires the following permissions:

- **Microphone Access**: For real-time audio capture
- **Speech Recognition**: For converting speech to text
- **Network Access**: For translation API calls

These are configured in `Info.plist`:
- `NSMicrophoneUsageDescription`
- `NSSpeechRecognitionUsageDescription`

## Configuration

### Translation Services

Echo supports multiple translation providers:
- Azure Cognitive Services
- Google Translate API
- Apple Translation (iOS 14+)

Configure your preferred service in `Config.plist`.

### Audio Settings

- **Buffer Size**: 512-1024 samples for low latency
- **Sample Rate**: 44.1kHz or 48kHz
- **Noise Cancellation**: Enabled for meeting environments
- **Background Processing**: Supported for continuous operation

## Testing

### Unit Tests
```bash
# Run all tests
xcodebuild test -project Echo.xcodeproj -scheme Echo -destination 'platform=iOS Simulator,name=iPhone 15'
```

Test coverage includes:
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

## Performance Optimization

- **Memory Management**: Optimized for continuous audio processing
- **Caching Strategy**: Translation results cached to reduce API calls
- **Battery Optimization**: Efficient processing for extended meeting use
- **Network Usage**: Monitored and optimized for mobile data

## Contributing

1. Follow the existing code style and SwiftLint rules
2. Write unit tests for new features
3. Update documentation for API changes
4. Test on multiple device types and iOS versions

## License

[Add your license information here]

## Support

For issues and feature requests, please use the project's issue tracker.