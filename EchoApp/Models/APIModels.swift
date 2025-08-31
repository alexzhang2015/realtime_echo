import Foundation

// MARK: - Language Models

struct Language: Codable, Identifiable, Equatable {
    let id = UUID()
    let code: String
    let displayName: String
    let locale: Locale
    
    private enum CodingKeys: String, CodingKey {
        case code, displayName
    }
    
    init(code: String, displayName: String, locale: Locale) {
        self.code = code
        self.displayName = displayName
        self.locale = locale
    }
    
    init(from decoder: Decoder) throws {
        let container = try decoder.container(keyedBy: CodingKeys.self)
        self.code = try container.decode(String.self, forKey: .code)
        self.displayName = try container.decode(String.self, forKey: .displayName)
        self.locale = Locale(identifier: code)
    }
    
    func encode(to encoder: Encoder) throws {
        var container = encoder.container(keyedBy: CodingKeys.self)
        try container.encode(code, forKey: .code)
        try container.encode(displayName, forKey: .displayName)
    }
}

extension Language {
    static let chinese = Language(code: "zh", displayName: "中文", locale: Locale(identifier: "zh-CN"))
    static let english = Language(code: "en", displayName: "English", locale: Locale(identifier: "en-US"))
    static let japanese = Language(code: "ja", displayName: "日本語", locale: Locale(identifier: "ja-JP"))
    static let korean = Language(code: "ko", displayName: "한국어", locale: Locale(identifier: "ko-KR"))
    static let spanish = Language(code: "es", displayName: "Español", locale: Locale(identifier: "es-ES"))
    static let french = Language(code: "fr", displayName: "Français", locale: Locale(identifier: "fr-FR"))
    
    static let allLanguages = [chinese, english, japanese, korean, spanish, french]
}

// MARK: - API Request Models

struct TranslateRequest: Codable {
    let text: String
    let sourceLanguage: String
    let targetLanguage: String
    let sessionId: String?
    
    private enum CodingKeys: String, CodingKey {
        case text
        case sourceLanguage = "source_lang"
        case targetLanguage = "target_lang"
        case sessionId = "session_id"
    }
}

struct BatchTranslateRequest: Codable {
    let texts: [String]
    let sourceLanguage: String
    let targetLanguage: String
    let sessionId: String?
    
    private enum CodingKeys: String, CodingKey {
        case texts
        case sourceLanguage = "source_lang"
        case targetLanguage = "target_lang"
        case sessionId = "session_id"
    }
}

struct TranslationFeedback: Codable {
    let translationId: String
    let rating: Int
    let feedback: String?
    let userId: String?
    
    private enum CodingKeys: String, CodingKey {
        case translationId = "translation_id"
        case rating, feedback
        case userId = "user_id"
    }
}

// MARK: - API Response Models

struct TranslateResponse: Codable, Identifiable {
    let id = UUID()
    let translatedText: String
    let sourceLanguage: String
    let targetLanguage: String
    let confidence: Double
    let translationId: String
    let createdAt: Date
    
    private enum CodingKeys: String, CodingKey {
        case translatedText = "translated_text"
        case sourceLanguage = "source_language"
        case targetLanguage = "target_language"
        case confidence
        case translationId = "translation_id"
        case createdAt = "created_at"
    }
    
    init(from decoder: Decoder) throws {
        let container = try decoder.container(keyedBy: CodingKeys.self)
        self.translatedText = try container.decode(String.self, forKey: .translatedText)
        self.sourceLanguage = try container.decode(String.self, forKey: .sourceLanguage)
        self.targetLanguage = try container.decode(String.self, forKey: .targetLanguage)
        self.confidence = try container.decode(Double.self, forKey: .confidence)
        self.translationId = try container.decode(String.self, forKey: .translationId)
        
        let dateString = try container.decode(String.self, forKey: .createdAt)
        let formatter = ISO8601DateFormatter()
        self.createdAt = formatter.date(from: dateString) ?? Date()
    }
}

struct BatchTranslateResponse: Codable {
    let translations: [TranslateResponse]
    let batchId: String
    let createdAt: Date
    
    private enum CodingKeys: String, CodingKey {
        case translations
        case batchId = "batch_id"
        case createdAt = "created_at"
    }
}

struct LanguageDetectionResponse: Codable {
    let language: String
    let confidence: Double
    let textLength: Int?
    
    private enum CodingKeys: String, CodingKey {
        case language
        case confidence
        case textLength = "text_length"
    }
}

struct TranslationHistory: Codable, Identifiable {
    let id = UUID()
    let translationId: String
    let originalText: String
    let translatedText: String
    let sourceLanguage: String
    let targetLanguage: String
    let confidence: Double
    let createdAt: Date
    
    private enum CodingKeys: String, CodingKey {
        case translationId = "translation_id"
        case originalText = "original_text"
        case translatedText = "translated_text"
        case sourceLanguage = "source_lang"
        case targetLanguage = "target_lang"
        case confidence
        case createdAt = "created_at"
    }
    
    init(from decoder: Decoder) throws {
        let container = try decoder.container(keyedBy: CodingKeys.self)
        self.translationId = try container.decode(String.self, forKey: .translationId)
        self.originalText = try container.decode(String.self, forKey: .originalText)
        self.translatedText = try container.decode(String.self, forKey: .translatedText)
        self.sourceLanguage = try container.decode(String.self, forKey: .sourceLanguage)
        self.targetLanguage = try container.decode(String.self, forKey: .targetLanguage)
        self.confidence = try container.decode(Double.self, forKey: .confidence)
        
        let dateString = try container.decode(String.self, forKey: .createdAt)
        let formatter = ISO8601DateFormatter()
        self.createdAt = formatter.date(from: dateString) ?? Date()
    }
}

// MARK: - Error Response Models

struct APIErrorResponse: Codable, Error {
    let error: String
    let message: String
    let details: [String: String]?
    
    var localizedDescription: String {
        return message
    }
}

// MARK: - Health Check Models

struct HealthCheckResponse: Codable {
    let status: String
    let services: [String: String]?
}

struct ServiceInfoResponse: Codable {
    let service: String
    let version: String
    let status: String
}

// MARK: - Recording Session Models

struct RecordingSession: Codable, Identifiable {
    let id: UUID
    let sessionId: String
    let startTime: Date
    var endTime: Date?
    let sourceLanguage: Language
    let targetLanguage: Language
    var originalText: String
    var translatedText: String
    var isCompleted: Bool
    
    init(sessionId: String, sourceLanguage: Language, targetLanguage: Language) {
        self.id = UUID()
        self.sessionId = sessionId
        self.startTime = Date()
        self.sourceLanguage = sourceLanguage
        self.targetLanguage = targetLanguage
        self.originalText = ""
        self.translatedText = ""
        self.isCompleted = false
    }
}