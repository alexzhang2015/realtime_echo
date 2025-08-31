import Foundation
import Speech
import AVFoundation
import Combine

class TranslationManager: ObservableObject {
    @Published var sourceLanguage = Language.chinese
    @Published var targetLanguage = Language.english
    @Published var originalText = ""
    @Published var translatedText = ""
    @Published var isTranslating = false
    @Published var isRecording = false
    @Published var errorMessage: String?
    @Published var canRecord = true
    @Published var isRealTimeMode = false
    
    // Accumulated content during recording session
    private var accumulatedText = ""
    private var accumulatedTranslation = ""
    private var currentRecordingSession: RecordingSession?
    
    private let audioEngine = AVAudioEngine()
    private var speechRecognizer: SFSpeechRecognizer
    private var recognitionRequest: SFSpeechAudioBufferRecognitionRequest?
    private var recognitionTask: SFSpeechRecognitionTask?
    private let audioSession = AVAudioSession.sharedInstance()
    
    private let networkManager = NetworkManager.shared
    private var cancellables = Set<AnyCancellable>()
    private let sessionId = UUID().uuidString
    
    // Retry mechanism for real-time translation
    private var retryCount = 0
    private let maxRetries = 2
    
    init() {
        self.speechRecognizer = SFSpeechRecognizer(locale: Language.chinese.locale) ?? SFSpeechRecognizer()!
        setupAudioSession()
    }
    
    deinit {
        cleanup()
    }
    
    private func cleanup() {
        // 停止音频引擎和清理资源
        if audioEngine.isRunning {
            audioEngine.stop()
            audioEngine.inputNode.removeTap(onBus: 0)
        }
        
        // 清理识别任务
        recognitionTask?.cancel()
        recognitionTask = nil
        recognitionRequest = nil
        
        // 取消网络请求
        cancellables.removeAll()
        
        // 重置音频会话
        try? audioSession.setActive(false, options: .notifyOthersOnDeactivation)
    }
    
    private func setupAudioSession() {
        do {
            try audioSession.setCategory(.record, mode: .measurement, options: .duckOthers)
            try audioSession.setActive(true, options: .notifyOthersOnDeactivation)
            canRecord = true
            errorMessage = nil
        } catch {
            handleAudioSessionError(error)
        }
    }
    
    private func handleAudioSessionError(_ error: Error) {
        DispatchQueue.main.async { [weak self] in
            self?.errorMessage = "音频会话设置失败: \(error.localizedDescription)"
            self?.canRecord = false
            print("Audio session setup failed: \(error)")
        }
    }
    
    func startRecording() {
        guard !isRecording && canRecord else { 
            if !canRecord {
                errorMessage = "录音功能当前不可用，请检查权限设置"
            }
            return 
        }
        
        // 清除之前的错误信息
        errorMessage = nil
        
        // Initialize new recording session
        let sessionId = UUID().uuidString
        currentRecordingSession = RecordingSession(
            sessionId: sessionId,
            sourceLanguage: sourceLanguage,
            targetLanguage: targetLanguage
        )
        
        // Reset accumulated content for new session
        accumulatedText = ""
        accumulatedTranslation = ""
        
        // Reset previous recognition task
        if let recognitionTask = recognitionTask {
            recognitionTask.cancel()
            self.recognitionTask = nil
        }
        
        // Create new recognition request
        recognitionRequest = SFSpeechAudioBufferRecognitionRequest()
        guard let recognitionRequest = recognitionRequest else { return }
        
        recognitionRequest.shouldReportPartialResults = true
        recognitionRequest.requiresOnDeviceRecognition = true // Enable on-device recognition for faster response
        
        // Create audio input node
        let inputNode = audioEngine.inputNode
        let recordingFormat = inputNode.outputFormat(forBus: 0)
        
        // Use smaller buffer size for real-time processing
        inputNode.installTap(onBus: 0, bufferSize: 512, format: recordingFormat) { buffer, _ in
            recognitionRequest.append(buffer)
        }
        
        audioEngine.prepare()
        
        do {
            try audioEngine.start()
            isRecording = true
            
            // Start speech recognition
            recognitionTask = speechRecognizer.recognitionTask(with: recognitionRequest) { [weak self] result, error in
                DispatchQueue.main.async {
                    if let result = result {
                        let transcribedText = result.bestTranscription.formattedString
                        
                        // Accumulate text during recording session instead of replacing
                        if self?.isRecording == true {
                            // Update accumulated text
                            self?.accumulatedText = transcribedText
                            
                            // Update UI with accumulated content
                            self?.originalText = transcribedText
                            
                            // Real-time translation: translate accumulated content
                            if self?.isRealTimeMode == true && !transcribedText.isEmpty {
                                // Translate immediately for real-time feedback
                                self?.translateRealTime(transcribedText)
                            }
                        }
                        
                        // Only handle final results if we need to stop recording due to silence
                        if result.isFinal && error == nil {
                            // Continue recording but update the final accumulated text
                            self?.accumulatedText = transcribedText
                        }
                    }
                    
                    // Only stop on error, not on final result (user controls recording)
                    if error != nil {
                        self?.stopRecording()
                    }
                }
            }
        } catch {
            DispatchQueue.main.async { [weak self] in
                self?.errorMessage = "录音启动失败: \(error.localizedDescription)"
                self?.stopRecording()
            }
            print("Audio engine start failed: \(error)")
        }
    }
    
    func stopRecording() {
        guard isRecording else { return }
        
        audioEngine.stop()
        audioEngine.inputNode.removeTap(onBus: 0)
        
        recognitionRequest?.endAudio()
        recognitionRequest = nil
        
        recognitionTask?.cancel()
        recognitionTask = nil
        
        isRecording = false
        
        // Finalize current recording session
        if var session = currentRecordingSession {
            session.endTime = Date()
            session.originalText = accumulatedText
            session.translatedText = accumulatedTranslation
            session.isCompleted = true
            
            // Save session to local storage
            saveRecordingSession(session)
            
            print("Recording session completed and saved:")
            print("Original: \(session.originalText)")
            print("Translation: \(session.translatedText)")
        }
        
        // Perform final translation if not in real-time mode
        if !accumulatedText.isEmpty && !isRealTimeMode {
            translateText(accumulatedText)
        } else if !accumulatedText.isEmpty && isRealTimeMode {
            // Update final translation with accumulated content
            originalText = accumulatedText
            translatedText = accumulatedTranslation
        }
        
        currentRecordingSession = nil
    }
    
    private func translateText(_ text: String) {
        guard !text.isEmpty else { return }
        
        isTranslating = true
        
        networkManager.translate(
            text: text,
            sourceLanguage: sourceLanguage.code,
            targetLanguage: targetLanguage.code,
            sessionId: sessionId
        )
        .receive(on: DispatchQueue.main)
        .sink(
            receiveCompletion: { [weak self] completion in
                self?.isTranslating = false
                if case .failure(let error) = completion {
                    print("Translation failed: \(error.localizedDescription)")
                    print("Translation error details: \(error)")
                    // Fallback to mock translation for development
                    self?.translatedText = "[翻译失败] \(text)"
                    
                    // Log additional error context for debugging
                    if let networkError = error as? NetworkError {
                        print("Network error type: \(networkError)")
                    }
                }
            },
            receiveValue: { [weak self] response in
                self?.translatedText = response.translatedText
                self?.isTranslating = false
                
                // Send analytics for successful translation
                self?.logTranslationSuccess(response: response)
            }
        )
        .store(in: &cancellables)
    }
    
    private func logTranslationSuccess(response: TranslateResponse) {
        // Log translation metrics for analytics
        print("Translation successful - ID: \(response.translationId), Confidence: \(response.confidence)")
    }
    
    func swapLanguages() {
        let temp = sourceLanguage
        sourceLanguage = targetLanguage
        targetLanguage = temp
        
        // Update speech recognizer for new source language
        if let newRecognizer = SFSpeechRecognizer(locale: sourceLanguage.locale) {
            speechRecognizer = newRecognizer
        }
        
        // Swap displayed text if both exist
        if !originalText.isEmpty && !translatedText.isEmpty {
            let tempText = originalText
            originalText = translatedText
            translatedText = tempText
        }
    }
    
    func clearTranslation() {
        // Don't clear content during active recording session
        guard !isRecording else {
            print("Cannot clear translation during active recording")
            return
        }
        
        originalText = ""
        translatedText = ""
        isTranslating = false
        accumulatedText = ""
        accumulatedTranslation = ""
    }
    
    // MARK: - Real-time Translation Features
    
    func enableRealTimeMode() {
        isRealTimeMode = true
        print("Real-time translation mode enabled")
    }
    
    func disableRealTimeMode() {
        isRealTimeMode = false
        print("Real-time translation mode disabled")
    }
    
    // MARK: - Local Storage Methods
    
    private func saveRecordingSession(_ session: RecordingSession) {
        var sessions = loadRecordingSessions()
        sessions.append(session)
        
        // Keep only latest 100 sessions to manage storage
        if sessions.count > 100 {
            sessions = Array(sessions.suffix(100))
        }
        
        do {
            let data = try JSONEncoder().encode(sessions)
            UserDefaults.standard.set(data, forKey: "recordingSessions")
            print("✅ Recording session saved successfully")
        } catch {
            print("❌ Failed to save recording session: \(error)")
        }
    }
    
    private func loadRecordingSessions() -> [RecordingSession] {
        guard let data = UserDefaults.standard.data(forKey: "recordingSessions") else {
            return []
        }
        
        do {
            let sessions = try JSONDecoder().decode([RecordingSession].self, from: data)
            return sessions
        } catch {
            print("❌ Failed to load recording sessions: \(error)")
            return []
        }
    }
    
    func getRecordingHistory() -> [RecordingSession] {
        return loadRecordingSessions().reversed() // Most recent first
    }
    
    func deleteRecordingSession(withId id: UUID) {
        var sessions = loadRecordingSessions()
        sessions.removeAll { $0.id == id }
        
        do {
            let data = try JSONEncoder().encode(sessions)
            UserDefaults.standard.set(data, forKey: "recordingSessions")
            print("✅ Recording session deleted successfully")
        } catch {
            print("❌ Failed to delete recording session: \(error)")
        }
    }
    
    func clearAllRecordingSessions() {
        UserDefaults.standard.removeObject(forKey: "recordingSessions")
        print("✅ All recording sessions cleared")
    }
    
    // MARK: - Performance Optimization
    
    func preloadSpeechRecognizer(for language: Language) {
        // Preload speech recognizer for faster startup
        if let recognizer = SFSpeechRecognizer(locale: language.locale) {
            speechRecognizer = recognizer
        }
    }
    
    func clearCache() {
        // Clear any cached translations or temporary data
        originalText = ""
        translatedText = ""
        cancellables.removeAll()
        print("Translation cache cleared")
    }
    
    func speakText(_ text: String, language: Language) {
        // Implementation for text-to-speech
        let utterance = AVSpeechUtterance(string: text)
        utterance.voice = AVSpeechSynthesisVoice(language: language.locale.identifier)
        utterance.rate = AVSpeechUtteranceDefaultSpeechRate
        
        let synthesizer = AVSpeechSynthesizer()
        synthesizer.speak(utterance)
    }
    
    private func translateRealTime(_ text: String) {
        // Only translate if text is not empty and meaningful
        // Reduced threshold from >2 to >1 for better real-time responsiveness
        guard !text.isEmpty && text.count > 1 else { return }
        
        // Update original text immediately for real-time feedback
        DispatchQueue.main.async {
            self.originalText = text
            self.isTranslating = true
        }
        
        // Immediate translation for real-time feedback with optimized delay
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) { [weak self] in
            self?.performRealTimeTranslation(text, retryAttempt: 0)
        }
    }
    
    private func performRealTimeTranslation(_ text: String, retryAttempt: Int = 0) {
        // Check if text is still valid and not empty
        guard !text.isEmpty else { return }
        
        // Perform translation
        let request = TranslateRequest(
            text: text,
            sourceLanguage: sourceLanguage.code,
            targetLanguage: targetLanguage.code,
            sessionId: sessionId
        )
        
        networkManager.translateRealtime(
            text: request.text,
            sourceLanguage: request.sourceLanguage,
            targetLanguage: request.targetLanguage,
            sessionId: request.sessionId
        )
        .receive(on: DispatchQueue.main)
        .sink(
            receiveCompletion: { [weak self] completion in
                self?.isTranslating = false
                if case .failure(let error) = completion {
                    print("Real-time translation failed: \(error.localizedDescription)")
                    print("Real-time translation error details: \(error)")
                    
                    // Log additional error context for debugging
                    if let networkError = error as? NetworkError {
                        print("Network error type: \(networkError)")
                    }
                    
                    // Retry logic for transient failures
                    if retryAttempt < self?.maxRetries ?? 0 {
                        print("Retrying translation (attempt \(retryAttempt + 1)/\(self?.maxRetries ?? 0))...")
                        DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { [weak self] in
                            self?.performRealTimeTranslation(text, retryAttempt: retryAttempt + 1)
                        }
                    } else {
                        // Show fallback text after all retries failed
                        self?.translatedText = "[实时翻译失败]"
                        print("All retry attempts failed for real-time translation")
                    }
                }
            },
            receiveValue: { [weak self] response in
                self?.translatedText = response.translatedText
                // Update accumulated translation during recording
                if self?.isRecording == true {
                    self?.accumulatedTranslation = response.translatedText
                }
                self?.isTranslating = false
            }
        )
        .store(in: &cancellables)
    }
}

