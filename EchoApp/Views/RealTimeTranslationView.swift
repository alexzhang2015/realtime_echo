import SwiftUI

struct RealTimeTranslationView: View {
    @StateObject private var translationManager = TranslationManager()
    @State private var showLanguagePicker = false
    @State private var showDetails = false
    @State private var showHistory = false
    @State private var isRecording = false
    
    var body: some View {
        ZStack {
            Color(.systemGroupedBackground)
                .ignoresSafeArea()
            
            VStack(spacing: 0) {
                // Navigation Header
                navigationHeader
                
                // Language Selection Bar
                languageSelectionBar
                
                Spacer()
                
                // Translation Display Area
                translationDisplay
                
                Spacer()
                
                // Details Button
                if !translationManager.originalText.isEmpty || !translationManager.translatedText.isEmpty {
                    detailsButton
                        .padding(.bottom, 20)
                }
                
                // Language Switcher
                languageSwitcher
                
                // Recording Control
                recordingControl
                    .padding(.bottom, 40)
            }
        }
        .sheet(isPresented: $showLanguagePicker) {
            LanguagePickerView(
                sourceLanguage: $translationManager.sourceLanguage,
                targetLanguage: $translationManager.targetLanguage
            )
        }
        .sheet(isPresented: $showDetails) {
            TranslationDetailsView(
                originalText: translationManager.originalText,
                translatedText: translationManager.translatedText,
                sourceLanguage: translationManager.sourceLanguage,
                targetLanguage: translationManager.targetLanguage
            )
        }
        .sheet(isPresented: $showHistory) {
            // TODO: Add TranslationHistoryView when it's added to the project
            Text("翻译历史功能即将推出")
                .font(.title2)
                .padding()
        }
        .alert("错误", isPresented: .constant(translationManager.errorMessage != nil)) {
            Button("确定") {
                translationManager.errorMessage = nil
            }
        } message: {
            Text(translationManager.errorMessage ?? "")
        }
        .onAppear {
            setupRealTimeTranslation()
        }
    }
    
    // MARK: - UI Components
    
    private var navigationHeader: some View {
        HStack {
            Button(action: {}) {
                HStack(spacing: 8) {
                    Image(systemName: "chevron.left")
                        .font(.system(size: 18, weight: .medium))
                    Text("Home")
                        .font(.system(size: 17))
                }
                .foregroundColor(.primary)
            }
            
            Spacer()
            
            HStack(spacing: 16) {
                Button(action: { showHistory = true }) {
                    Image(systemName: "clock.arrow.circlepath")
                        .font(.system(size: 18))
                        .foregroundColor(.primary)
                }
                
                Button(action: {}) {
                    Image(systemName: "doc.on.clipboard")
                        .font(.system(size: 18))
                        .foregroundColor(.primary)
                }
                
                Button(action: {}) {
                    Image(systemName: "gearshape")
                        .font(.system(size: 18))
                        .foregroundColor(.primary)
                }
            }
        }
        .padding(.horizontal, 20)
        .padding(.top, 10)
    }
    
    private var languageSelectionBar: some View {
        HStack(spacing: 8) {
            Text(translationManager.sourceLanguage.displayName)
                .font(.system(size: 16, weight: .medium))
                .foregroundColor(.primary)
            
            Image(systemName: "arrow.right")
                .font(.system(size: 14))
                .foregroundColor(.secondary)
            
            Text(translationManager.targetLanguage.displayName)
                .font(.system(size: 16, weight: .medium))
                .foregroundColor(.primary)
        }
        .padding(.top, 16)
    }
    
    private var translationDisplay: some View {
        VStack(spacing: 20) {
            // Original Text with real-time updates
            if !translationManager.originalText.isEmpty {
                VStack(alignment: .leading, spacing: 12) {
                    HStack {
                        Text(translationManager.originalText)
                            .font(.system(size: 24, weight: .regular))
                            .foregroundColor(.primary)
                            .multilineTextAlignment(.leading)
                            .lineLimit(nil)
                            .transition(.opacity.combined(with: .scale))
                            .animation(.easeInOut(duration: 0.2), value: translationManager.originalText)
                        
                        Spacer()
                        
                        Button(action: speakOriginalText) {
                            Image(systemName: "speaker.wave.2")
                                .font(.system(size: 20))
                                .foregroundColor(.primary)
                        }
                    }
                }
                .padding(.horizontal, 32)
                
                // Animated Divider
                Rectangle()
                    .fill(Color.blue.opacity(0.3))
                    .frame(height: 1)
                    .padding(.horizontal, 32)
                    .transition(.opacity)
                    .animation(.easeInOut(duration: 0.3), value: translationManager.originalText)
            }
            
            // Translated Text with smooth transitions
            if translationManager.isTranslating {
                HStack(spacing: 12) {
                    ProgressView()
                        .scaleEffect(1.0)
                        .tint(.blue)
                    Text("正在翻译...")
                        .font(.system(size: 18, weight: .medium))
                        .foregroundColor(.blue)
                }
                .transition(.opacity)
                .animation(.easeInOut(duration: 0.2), value: translationManager.isTranslating)
            } else if !translationManager.translatedText.isEmpty {
                VStack(alignment: .leading, spacing: 12) {
                    HStack {
                        Text(translationManager.translatedText)
                            .font(.system(size: 26, weight: .medium))
                            .foregroundColor(.blue)
                            .multilineTextAlignment(.leading)
                            .lineLimit(nil)
                            .transition(.opacity.combined(with: .scale))
                            .animation(.easeInOut(duration: 0.3), value: translationManager.translatedText)
                        
                        Spacer()
                        
                        Button(action: speakTranslatedText) {
                            Image(systemName: "speaker.wave.2")
                                .font(.system(size: 20))
                                .foregroundColor(.blue)
                        }
                    }
                }
                .padding(.horizontal, 32)
            }
        }
    }
    
    private var detailsButton: some View {
        Button(action: { showDetails = true }) {
            HStack(spacing: 8) {
                Image(systemName: "arrow.right")
                    .font(.system(size: 14))
                Text("See details")
                    .font(.system(size: 16, weight: .medium))
            }
            .foregroundColor(.primary)
            .padding(.horizontal, 24)
            .padding(.vertical, 12)
            .background(
                RoundedRectangle(cornerRadius: 20)
                    .fill(Color.blue.opacity(0.1))
            )
        }
    }
    
    private var languageSwitcher: some View {
        HStack(spacing: 20) {
            // Source Language
            Button(action: { showLanguagePicker = true }) {
                VStack(spacing: 4) {
                    Text(translationManager.sourceLanguage.displayName)
                        .font(.system(size: 16, weight: .medium))
                        .foregroundColor(.primary)
                    
                    Text("(\(translationManager.sourceLanguage.code.uppercased()))")
                        .font(.system(size: 12))
                        .foregroundColor(.secondary)
                }
                .padding(.horizontal, 20)
                .padding(.vertical, 12)
                .background(
                    RoundedRectangle(cornerRadius: 12)
                        .fill(Color(.secondarySystemGroupedBackground))
                )
            }
            
            // Swap Button
            Button(action: swapLanguages) {
                Image(systemName: "arrow.left.arrow.right")
                    .font(.system(size: 18, weight: .medium))
                    .foregroundColor(.blue)
                    .frame(width: 32, height: 32)
                    .background(
                        RoundedRectangle(cornerRadius: 8)
                            .fill(Color.blue.opacity(0.1))
                    )
            }
            
            // Target Language
            Button(action: { showLanguagePicker = true }) {
                VStack(spacing: 4) {
                    Text(translationManager.targetLanguage.displayName)
                        .font(.system(size: 16, weight: .medium))
                        .foregroundColor(.primary)
                    
                    Text("(\(translationManager.targetLanguage.code.uppercased()))")
                        .font(.system(size: 12))
                        .foregroundColor(.secondary)
                }
                .padding(.horizontal, 20)
                .padding(.vertical, 12)
                .background(
                    RoundedRectangle(cornerRadius: 12)
                        .fill(Color(.secondarySystemGroupedBackground))
                )
            }
        }
        .padding(.bottom, 30)
    }
    
    private var recordingControl: some View {
        VStack(spacing: 16) {
            // Recording Button with enhanced animation
            Button(action: toggleRecording) {
                ZStack {
                    // Pulsing outer ring
                    Circle()
                        .stroke(isRecording ? Color.red.opacity(0.3) : Color.blue.opacity(0.3), lineWidth: 4)
                        .frame(width: 110, height: 110)
                        .scaleEffect(isRecording ? 1.3 : 1.0)
                        .opacity(isRecording ? 0.8 : 1.0)
                        .animation(.easeInOut(duration: 1.2).repeatForever(autoreverses: true), value: isRecording)
                    
                    // Secondary pulse effect
                    if isRecording {
                        Circle()
                            .stroke(Color.red.opacity(0.2), lineWidth: 2)
                            .frame(width: 120, height: 120)
                            .scaleEffect(1.1)
                            .opacity(0.7)
                            .animation(.easeInOut(duration: 1.5).repeatForever(autoreverses: true), value: isRecording)
                    }
                    
                    // Inner button with smooth transitions
                    Circle()
                        .fill(isRecording ? Color.red : Color.blue)
                        .frame(width: 80, height: 80)
                        .overlay(
                            ZStack {
                                // Animated microphone dots when recording
                                if isRecording {
                                    HStack(spacing: 6) {
                                        ForEach(0..<3, id: \.self) { index in
                                            Circle()
                                                .fill(Color.white)
                                                .frame(width: 6, height: 6)
                                                .scaleEffect(isRecording ? 1.2 : 0.8)
                                                .animation(
                                                    .easeInOut(duration: 0.6)
                                                    .repeatForever(autoreverses: true)
                                                    .delay(Double(index) * 0.2),
                                                    value: isRecording
                                                )
                                        }
                                    }
                                } else {
                                    // Microphone icon with hover effect
                                    Image(systemName: "mic.fill")
                                        .font(.system(size: 32, weight: .medium))
                                        .foregroundColor(.white)
                                        .scaleEffect(isRecording ? 0.9 : 1.0)
                                }
                            }
                        )
                        .scaleEffect(isRecording ? 0.95 : 1.0)
                        .animation(.spring(response: 0.3, dampingFraction: 0.6), value: isRecording)
                }
            }
            .disabled(!translationManager.canRecord)
            .opacity(translationManager.canRecord ? 1.0 : 0.6)
            
            // Status Text with smooth transitions
            if isRecording {
                HStack(spacing: 8) {
                    Circle()
                        .fill(Color.red)
                        .frame(width: 10, height: 10)
                        .scaleEffect(1.8)
                        .animation(
                            .easeInOut(duration: 0.8)
                            .repeatForever(autoreverses: true),
                            value: isRecording
                        )
                    
                    Text("正在录音...")
                        .font(.system(size: 16, weight: .medium))
                        .foregroundColor(.red)
                }
                .transition(.opacity.combined(with: .scale))
                .animation(.easeInOut(duration: 0.3), value: isRecording)
            } else {
                Text(translationManager.canRecord ? "轻触开始录音" : "麦克风权限未授权")
                    .font(.system(size: 16))
                    .foregroundColor(translationManager.canRecord ? .secondary : .orange)
                    .transition(.opacity)
                    .animation(.easeInOut(duration: 0.3), value: translationManager.canRecord)
            }
        }
    }
    
    // MARK: - Actions
    
    private func setupRealTimeTranslation() {
        // Enable real-time translation mode
        translationManager.enableRealTimeMode()
    }
    
    private func toggleRecording() {
        if isRecording {
            translationManager.stopRecording()
        } else {
            translationManager.startRecording()
        }
        // Sync state with translation manager
        isRecording = translationManager.isRecording
    }
    
    private func swapLanguages() {
        translationManager.swapLanguages()
    }
    
    private func speakOriginalText() {
        // Implement text-to-speech for original text
        translationManager.speakText(translationManager.originalText, language: translationManager.sourceLanguage)
    }
    
    private func speakTranslatedText() {
        // Implement text-to-speech for translated text
        translationManager.speakText(translationManager.translatedText, language: translationManager.targetLanguage)
    }
}

// MARK: - Translation Details View

struct TranslationDetailsView: View {
    let originalText: String
    let translatedText: String
    let sourceLanguage: Language
    let targetLanguage: Language
    
    @Environment(\.dismiss) private var dismiss
    
    var body: some View {
        NavigationView {
            VStack(alignment: .leading, spacing: 24) {
                // Original Text Section
                VStack(alignment: .leading, spacing: 12) {
                    HStack {
                        Text("原文 (\(sourceLanguage.displayName))")
                            .font(.system(size: 16, weight: .medium))
                            .foregroundColor(.secondary)
                        
                        Spacer()
                        
                        Button(action: {}) {
                            Image(systemName: "speaker.wave.2")
                                .font(.system(size: 16))
                                .foregroundColor(.blue)
                        }
                    }
                    
                    Text(originalText)
                        .font(.system(size: 18))
                        .foregroundColor(.primary)
                        .padding()
                        .background(
                            RoundedRectangle(cornerRadius: 12)
                                .fill(Color(.secondarySystemGroupedBackground))
                        )
                }
                
                // Translated Text Section
                VStack(alignment: .leading, spacing: 12) {
                    HStack {
                        Text("译文 (\(targetLanguage.displayName))")
                            .font(.system(size: 16, weight: .medium))
                            .foregroundColor(.secondary)
                        
                        Spacer()
                        
                        Button(action: {}) {
                            Image(systemName: "speaker.wave.2")
                                .font(.system(size: 16))
                                .foregroundColor(.blue)
                        }
                    }
                    
                    Text(translatedText)
                        .font(.system(size: 18))
                        .foregroundColor(.blue)
                        .padding()
                        .background(
                            RoundedRectangle(cornerRadius: 12)
                                .fill(Color.blue.opacity(0.1))
                        )
                }
                
                Spacer()
                
                // Action Buttons
                VStack(spacing: 12) {
                    Button(action: {}) {
                        HStack {
                            Image(systemName: "square.and.arrow.up")
                                .font(.system(size: 16))
                            Text("分享翻译")
                                .font(.system(size: 16, weight: .medium))
                        }
                        .foregroundColor(.white)
                        .frame(maxWidth: .infinity)
                        .padding()
                        .background(
                            RoundedRectangle(cornerRadius: 12)
                                .fill(Color.blue)
                        )
                    }
                    
                    Button(action: {}) {
                        HStack {
                            Image(systemName: "doc.on.clipboard")
                                .font(.system(size: 16))
                            Text("复制到剪贴板")
                                .font(.system(size: 16, weight: .medium))
                        }
                        .foregroundColor(.blue)
                        .frame(maxWidth: .infinity)
                        .padding()
                        .background(
                            RoundedRectangle(cornerRadius: 12)
                                .stroke(Color.blue, lineWidth: 1)
                        )
                    }
                }
            }
            .padding()
            .navigationTitle("翻译详情")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("完成") {
                        dismiss()
                    }
                }
            }
        }
    }
}

#Preview {
    RealTimeTranslationView()
}