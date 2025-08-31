import SwiftUI

struct ContentView: View {
    @StateObject private var translationManager = TranslationManager()
    @State private var isRecording = false
    @State private var showLanguagePicker = false
    
    var body: some View {
        GeometryReader { geometry in
            VStack(spacing: 0) {
                // Header with language selection
                HeaderView(
                    sourceLanguage: translationManager.sourceLanguage,
                    targetLanguage: translationManager.targetLanguage,
                    onLanguageSwap: translationManager.swapLanguages,
                    onLanguageSelection: { showLanguagePicker = true }
                )
                
                Spacer()
                
                // Translation results display
                TranslationDisplayView(
                    originalText: translationManager.originalText,
                    translatedText: translationManager.translatedText,
                    isTranslating: translationManager.isTranslating
                )
                
                Spacer()
                
                // Recording controls
                RecordingControlsView(
                    isRecording: $isRecording,
                    canRecord: translationManager.canRecord,
                    onRecordingToggle: handleRecordingToggle
                )
                .padding(.bottom, geometry.safeAreaInsets.bottom + 40)
            }
            .background(Color(.systemGroupedBackground))
        }
        .sheet(isPresented: $showLanguagePicker) {
            LanguagePickerView(
                sourceLanguage: $translationManager.sourceLanguage,
                targetLanguage: $translationManager.targetLanguage
            )
        }
        .alert("错误", isPresented: .constant(translationManager.errorMessage != nil)) {
            Button("确定") {
                translationManager.errorMessage = nil
            }
        } message: {
            Text(translationManager.errorMessage ?? "")
        }
    }
    
    private func handleRecordingToggle() {
        if isRecording {
            translationManager.stopRecording()
        } else {
            translationManager.startRecording()
        }
        isRecording.toggle()
    }
}

struct HeaderView: View {
    let sourceLanguage: Language
    let targetLanguage: Language
    let onLanguageSwap: () -> Void
    let onLanguageSelection: () -> Void
    
    var body: some View {
        HStack {
            Button(action: onLanguageSelection) {
                Text(sourceLanguage.displayName)
                    .font(.system(size: 17, weight: .medium))
                    .foregroundColor(.primary)
            }
            .accessibilityIdentifier("source-language-button")
            .accessibilityLabel("源语言: \(sourceLanguage.displayName)")
            
            Spacer()
            
            Button(action: onLanguageSwap) {
                Image(systemName: "arrow.left.arrow.right")
                    .font(.system(size: 16, weight: .medium))
                    .foregroundColor(.blue)
            }
            .accessibilityIdentifier("language-swap-button")
            .accessibilityLabel("交换语言")
            
            Spacer()
            
            Button(action: onLanguageSelection) {
                Text(targetLanguage.displayName)
                    .font(.system(size: 17, weight: .medium))
                    .foregroundColor(.primary)
            }
            .accessibilityIdentifier("target-language-button")
            .accessibilityLabel("目标语言: \(targetLanguage.displayName)")
        }
        .padding(.horizontal, 24)
        .padding(.vertical, 16)
        .background(Color(.systemBackground))
    }
}

struct TranslationDisplayView: View {
    let originalText: String
    let translatedText: String
    let isTranslating: Bool
    
    var body: some View {
        VStack(spacing: 24) {
            // Original text section
            if !originalText.isEmpty {
                VStack(alignment: .leading, spacing: 12) {
                    HStack {
                        Text(originalText)
                            .font(.system(size: 18, weight: .regular))
                            .foregroundColor(.primary)
                            .multilineTextAlignment(.leading)
                            .accessibilityIdentifier("original-text-display")
                            .accessibilityLabel("原始文本: \(originalText)")
                        
                        Spacer()
                        
                        Button(action: {}) {
                            Image(systemName: "speaker.wave.2")
                                .font(.system(size: 16))
                                .foregroundColor(.blue)
                        }
                        .accessibilityIdentifier("original-text-speaker")
                        .accessibilityLabel("播放原始文本")
                    }
                }
                .padding(.horizontal, 24)
                
                Divider()
                    .padding(.horizontal, 24)
            }
            
            // Translated text section
            VStack(alignment: .leading, spacing: 12) {
                if isTranslating {
                    HStack {
                        ProgressView()
                            .scaleEffect(0.8)
                            .accessibilityIdentifier("translation-progress")
                        Text("翻译中...")
                            .font(.system(size: 16))
                            .foregroundColor(.secondary)
                            .accessibilityIdentifier("translation-status")
                    }
                } else if !translatedText.isEmpty {
                    HStack {
                        Text(translatedText)
                            .font(.system(size: 20, weight: .medium))
                            .foregroundColor(.blue)
                            .multilineTextAlignment(.leading)
                            .accessibilityIdentifier("translated-text-display")
                            .accessibilityLabel("翻译结果: \(translatedText)")
                        
                        Spacer()
                        
                        Button(action: {}) {
                            Image(systemName: "speaker.wave.2")
                                .font(.system(size: 16))
                                .foregroundColor(.blue)
                        }
                        .accessibilityIdentifier("translated-text-speaker")
                        .accessibilityLabel("播放翻译结果")
                    }
                }
            }
            .padding(.horizontal, 24)
        }
    }
}

struct RecordingControlsView: View {
    @Binding var isRecording: Bool
    let canRecord: Bool
    let onRecordingToggle: () -> Void
    
    var body: some View {
        VStack(spacing: 20) {
            // Recording button
            Button(action: onRecordingToggle) {
                ZStack {
                    Circle()
                        .fill(isRecording ? Color.red : (canRecord ? Color.blue : Color.gray))
                        .frame(width: 80, height: 80)
                        .scaleEffect(isRecording ? 1.1 : 1.0)
                        .animation(.easeInOut(duration: 0.1), value: isRecording)
                        .opacity(canRecord ? 1.0 : 0.5)
                    
                    Image(systemName: isRecording ? "stop.fill" : "mic.fill")
                        .font(.system(size: 32, weight: .medium))
                        .foregroundColor(.white)
                }
            }
            .buttonStyle(PlainButtonStyle())
            .disabled(!canRecord)
            .accessibilityIdentifier("record-button")
            .accessibilityLabel(isRecording ? "停止录音" : (canRecord ? "开始录音" : "录音功能不可用"))
            .accessibilityValue(isRecording ? "正在录音" : (canRecord ? "已停止" : "功能已禁用"))
            
            // Recording status
            if isRecording {
                HStack(spacing: 8) {
                    Circle()
                        .fill(Color.red)
                        .frame(width: 8, height: 8)
                        .opacity(0.8)
                        .scaleEffect(1.2)
                        .animation(.easeInOut(duration: 0.8).repeatForever(autoreverses: true), value: isRecording)
                    
                    Text("正在录音...")
                        .font(.system(size: 16, weight: .medium))
                        .foregroundColor(.red)
                        .accessibilityIdentifier("recording-status")
                }
            } else {
                Text("点击开始录音")
                    .font(.system(size: 16))
                    .foregroundColor(.secondary)
                    .accessibilityIdentifier("recording-status")
            }
        }
    }
}