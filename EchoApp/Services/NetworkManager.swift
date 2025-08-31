import Foundation
import Combine
import Network

class NetworkManager: ObservableObject {
    
    // MARK: - Properties
    
    static let shared = NetworkManager()
    
    @Published var isConnected = false
    private let monitor = NWPathMonitor()
    private let queue = DispatchQueue(label: "NetworkMonitor")
    
    private let session: URLSession
    private var cancellables = Set<AnyCancellable>()
    
    // Configuration
    private let baseURL: URL
    private let timeout: TimeInterval = 10.0  // Reduced from 30s to 10s for real-time translation
    private let realtimeTimeout: TimeInterval = 5.0  // Special timeout for real-time requests
    
    // MARK: - Initialization
    
    init() {
        // Check for test environment
        let testMode = ProcessInfo.processInfo.arguments.contains("--uitesting")
        let apiBaseURL = ProcessInfo.processInfo.environment["API_BASE_URL"] ?? "http://192.168.31.85:8000/api/v1/"
        
        self.baseURL = URL(string: apiBaseURL)!
        
        let config = URLSessionConfiguration.default
        config.timeoutIntervalForRequest = testMode ? 15.0 : timeout
        config.timeoutIntervalForResource = testMode ? 30.0 : timeout * 2
        self.session = URLSession(configuration: config)
        
        startNetworkMonitoring()
    }
    
    // MARK: - Network Monitoring
    
    private func startNetworkMonitoring() {
        monitor.pathUpdateHandler = { [weak self] path in
            DispatchQueue.main.async {
                self?.isConnected = path.status == .satisfied
            }
        }
        monitor.start(queue: queue)
    }
    
    // MARK: - Translation API Methods
    
    func translate(
        text: String,
        sourceLanguage: String,
        targetLanguage: String,
        sessionId: String? = nil
    ) -> AnyPublisher<TranslateResponse, Error> {
        
        let request = TranslateRequest(
            text: text,
            sourceLanguage: sourceLanguage,
            targetLanguage: targetLanguage,
            sessionId: sessionId
        )
        
        return performRequest(
            endpoint: "translate/text",
            method: .POST,
            body: request,
            responseType: TranslateResponse.self
        )
    }
    
    func translateRealtime(
        text: String,
        sourceLanguage: String,
        targetLanguage: String,
        sessionId: String? = nil
    ) -> AnyPublisher<TranslateResponse, Error> {
        
        let request = TranslateRequest(
            text: text,
            sourceLanguage: sourceLanguage,
            targetLanguage: targetLanguage,
            sessionId: sessionId
        )
        
        // Create a separate session with shorter timeout for real-time translation
        let realtimeConfig = URLSessionConfiguration.default
        realtimeConfig.timeoutIntervalForRequest = realtimeTimeout
        realtimeConfig.timeoutIntervalForResource = realtimeTimeout * 2
        let realtimeSession = URLSession(configuration: realtimeConfig)
        
        return performRequestWithSession(
            session: realtimeSession,
            endpoint: "translate/text",
            method: .POST,
            body: request,
            responseType: TranslateResponse.self
        )
    }
    
    func batchTranslate(
        texts: [String],
        sourceLanguage: String,
        targetLanguage: String,
        sessionId: String? = nil
    ) -> AnyPublisher<BatchTranslateResponse, Error> {
        
        let request = BatchTranslateRequest(
            texts: texts,
            sourceLanguage: sourceLanguage,
            targetLanguage: targetLanguage,
            sessionId: sessionId
        )
        
        return performRequest(
            endpoint: "translate/batch",
            method: .POST,
            body: request,
            responseType: BatchTranslateResponse.self
        )
    }
    
    func detectLanguage(text: String) -> AnyPublisher<LanguageDetectionResponse, Error> {
        let encodedText = text.addingPercentEncoding(withAllowedCharacters: .urlPathAllowed) ?? text
        
        return performRequest(
            endpoint: "translate/detect/\(encodedText)",
            method: .GET,
            responseType: LanguageDetectionResponse.self
        )
    }
    
    func getTranslationHistory(
        sessionId: String,
        limit: Int = 50
    ) -> AnyPublisher<[TranslationHistory], Error> {
        
        return performRequest(
            endpoint: "translate/history/\(sessionId)?limit=\(limit)",
            method: .GET,
            responseType: [TranslationHistory].self
        )
    }
    
    func clearTranslationHistory(sessionId: String) -> AnyPublisher<[String: String], Error> {
        return performRequest(
            endpoint: "translate/history/\(sessionId)",
            method: .DELETE,
            responseType: [String: String].self
        )
    }
    
    func submitFeedback(
        translationId: String,
        rating: Int,
        feedback: String? = nil
    ) -> AnyPublisher<[String: String], Error> {
        
        let feedbackRequest = TranslationFeedback(
            translationId: translationId,
            rating: rating,
            feedback: feedback,
            userId: nil
        )
        
        return performRequest(
            endpoint: "translate/feedback",
            method: .POST,
            body: feedbackRequest,
            responseType: [String: String].self
        )
    }
    
    // MARK: - Health Check
    
    func healthCheck() -> AnyPublisher<HealthCheckResponse, Error> {
        var urlComponents = URLComponents(url: baseURL, resolvingAgainstBaseURL: true)!
        urlComponents.path = "/health"
        let healthURL = urlComponents.url!
        
        return session.dataTaskPublisher(for: healthURL)
            .map(\.data)
            .decode(type: HealthCheckResponse.self, decoder: JSONDecoder.shared)
            .receive(on: DispatchQueue.main)
            .eraseToAnyPublisher()
    }
    
    // MARK: - Generic Request Method
    
    private func performRequestWithSession<T: Codable, B: Codable>(
        session: URLSession,
        endpoint: String,
        method: HTTPMethod,
        body: B? = nil,
        responseType: T.Type
    ) -> AnyPublisher<T, Error> {
        
        guard let url = URL(string: endpoint, relativeTo: baseURL) else {
            return Fail(error: NetworkError.invalidURL)
                .eraseToAnyPublisher()
        }
        
        var request = URLRequest(url: url)
        request.httpMethod = method.rawValue
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.setValue("application/json", forHTTPHeaderField: "Accept")
        
        // Add request body if provided
        if let body = body {
            do {
                let requestData = try JSONEncoder.shared.encode(body)
                request.httpBody = requestData
                print("📤 Making request to: \(url)")
                print("📤 Request body: \(String(data: requestData, encoding: .utf8) ?? "Unable to encode")")
            } catch {
                return Fail(error: NetworkError.encodingError(error))
                    .eraseToAnyPublisher()
            }
        } else {
            print("📤 Making request to: \(url) (no body)")
        }
        
        return session.dataTaskPublisher(for: request)
            .tryMap { data, response -> Data in
                guard let httpResponse = response as? HTTPURLResponse else {
                    throw NetworkError.invalidResponse
                }
                
                // Log raw response for debugging
                if let responseString = String(data: data, encoding: .utf8) {
                    print("🔍 API Response (Status: \(httpResponse.statusCode)):")
                    print("📄 Raw JSON: \(responseString)")
                }
                
                guard 200...299 ~= httpResponse.statusCode else {
                    // Try to decode error response
                    if let errorResponse = try? JSONDecoder.shared.decode(APIErrorResponse.self, from: data) {
                        throw NetworkError.apiError(errorResponse)
                    }
                    throw NetworkError.httpError(httpResponse.statusCode)
                }
                
                return data
            }
            .tryMap { data -> T in
                do {
                    let decoded = try JSONDecoder.shared.decode(T.self, from: data)
                    print("✅ Successfully decoded response")
                    return decoded
                } catch let decodingError as DecodingError {
                    print("❌ JSON Decoding Error Details:")
                    print("Raw data: \(String(data: data, encoding: .utf8) ?? "Unable to convert to string")")
                    
                    switch decodingError {
                    case .keyNotFound(let key, let context):
                        print("Missing key: \(key.stringValue)")
                        print("Context: \(context.debugDescription)")
                    case .typeMismatch(let type, let context):
                        print("Type mismatch for: \(type)")
                        print("Context: \(context.debugDescription)")
                    case .valueNotFound(let type, let context):
                        print("Value not found for type: \(type)")
                        print("Context: \(context.debugDescription)")
                    case .dataCorrupted(let context):
                        print("Data corrupted: \(context.debugDescription)")
                    @unknown default:
                        print("Unknown decoding error: \(decodingError)")
                    }
                    throw decodingError
                } catch {
                    print("❌ Other decoding error: \(error)")
                    throw error
                }
            }
            .receive(on: DispatchQueue.main)
            .eraseToAnyPublisher()
    }
    
    private func performRequest<T: Codable, B: Codable>(
        endpoint: String,
        method: HTTPMethod,
        body: B? = nil,
        responseType: T.Type
    ) -> AnyPublisher<T, Error> {
        
        return performRequestWithSession(
            session: session,
            endpoint: endpoint,
            method: method,
            body: body,
            responseType: responseType
        )
    }
    
    // MARK: - Helper Methods
    
    private func performRequest<T: Codable>(
        endpoint: String,
        method: HTTPMethod,
        responseType: T.Type
    ) -> AnyPublisher<T, Error> {
        
        return performRequest(
            endpoint: endpoint,
            method: method,
            body: EmptyBody?.none,
            responseType: responseType
        )
    }
}

// MARK: - Supporting Types

enum HTTPMethod: String {
    case GET = "GET"
    case POST = "POST"
    case PUT = "PUT"
    case DELETE = "DELETE"
}

private struct EmptyBody: Codable {}

enum NetworkError: LocalizedError {
    case invalidURL
    case invalidResponse
    case encodingError(Error)
    case httpError(Int)
    case apiError(APIErrorResponse)
    case noConnection
    
    var errorDescription: String? {
        switch self {
        case .invalidURL:
            return "Invalid URL"
        case .invalidResponse:
            return "Invalid response"
        case .encodingError(let error):
            return "Encoding error: \(error.localizedDescription)"
        case .httpError(let code):
            return "HTTP error: \(code)"
        case .apiError(let apiError):
            return apiError.message
        case .noConnection:
            return "No internet connection"
        }
    }
}

// MARK: - JSON Encoder/Decoder Extensions

extension JSONEncoder {
    static let shared: JSONEncoder = {
        let encoder = JSONEncoder()
        encoder.dateEncodingStrategy = .iso8601
        // Removed keyEncodingStrategy since we use explicit CodingKeys mapping
        return encoder
    }()
}

extension JSONDecoder {
    static let shared: JSONDecoder = {
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        // Removed keyDecodingStrategy since we use explicit CodingKeys mapping
        return decoder
    }()
}
