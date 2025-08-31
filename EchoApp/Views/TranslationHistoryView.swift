import SwiftUI

struct TranslationHistoryView: View {
    @StateObject private var translationManager = TranslationManager()
    @State private var recordingHistory: [RecordingSession] = []
    
    var body: some View {
        NavigationView {
            VStack {
                if recordingHistory.isEmpty {
                    emptyStateView
                } else {
                    List {
                        ForEach(recordingHistory) { session in
                            RecordingSessionRowView(session: session)
                        }
                        .onDelete(perform: deleteSession)
                    }
                    .listStyle(InsetGroupedListStyle())
                }
            }
            .navigationTitle("翻译历史")
            .navigationBarTitleDisplayMode(.large)
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    if !recordingHistory.isEmpty {
                        Button("清空") {
                            clearAllSessions()
                        }
                        .foregroundColor(.red)
                    }
                }
            }
            .onAppear {
                loadHistory()
            }
        }
    }
    
    private var emptyStateView: some View {
        VStack(spacing: 20) {
            Image(systemName: "clock.arrow.circlepath")
                .font(.system(size: 60))
                .foregroundColor(.gray)
            
            Text("暂无翻译历史")
                .font(.title2)
                .fontWeight(.medium)
                .foregroundColor(.primary)
            
            Text("开始录音翻译，您的历史记录将显示在这里")
                .font(.body)
                .foregroundColor(.secondary)
                .multilineTextAlignment(.center)
                .padding(.horizontal, 40)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }
    
    private func loadHistory() {
        recordingHistory = translationManager.getRecordingHistory()
    }
    
    private func deleteSession(at offsets: IndexSet) {
        for index in offsets {
            let session = recordingHistory[index]
            translationManager.deleteRecordingSession(withId: session.id)
        }
        loadHistory()
    }
    
    private func clearAllSessions() {
        translationManager.clearAllRecordingSessions()
        loadHistory()
    }
}

struct RecordingSessionRowView: View {
    let session: RecordingSession
    @State private var isExpanded = false
    
    private var dateFormatter: DateFormatter {
        let formatter = DateFormatter()
        formatter.dateStyle = .short
        formatter.timeStyle = .short
        return formatter
    }
    
    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            // Header with timestamp and languages
            HStack {
                VStack(alignment: .leading, spacing: 4) {
                    Text("\(session.sourceLanguage.displayName) → \(session.targetLanguage.displayName)")
                        .font(.headline)
                        .foregroundColor(.primary)
                    
                    Text(dateFormatter.string(from: session.startTime))
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
                
                Spacer()
                
                Button(action: {
                    withAnimation(.easeInOut(duration: 0.2)) {
                        isExpanded.toggle()
                    }
                }) {
                    Image(systemName: isExpanded ? "chevron.up" : "chevron.down")
                        .font(.caption)
                        .foregroundColor(.blue)
                }
            }
            
            // Preview text
            if !isExpanded {
                Text(session.originalText.isEmpty ? "无内容" : session.originalText)
                    .font(.body)
                    .foregroundColor(.primary)
                    .lineLimit(2)
            }
            
            // Expanded content
            if isExpanded {
                VStack(alignment: .leading, spacing: 16) {
                    // Original text section
                    if !session.originalText.isEmpty {
                        VStack(alignment: .leading, spacing: 8) {
                            HStack {
                                Image(systemName: "mic")
                                    .foregroundColor(.blue)
                                Text("原文 (\(session.sourceLanguage.displayName))")
                                    .font(.subheadline)
                                    .fontWeight(.medium)
                                    .foregroundColor(.primary)
                            }
                            
                            Text(session.originalText)
                                .font(.body)
                                .foregroundColor(.primary)
                                .padding()
                                .background(
                                    RoundedRectangle(cornerRadius: 8)
                                        .fill(Color(.secondarySystemGroupedBackground))
                                )
                        }
                    }
                    
                    // Translated text section
                    if !session.translatedText.isEmpty {
                        VStack(alignment: .leading, spacing: 8) {
                            HStack {
                                Image(systemName: "globe")
                                    .foregroundColor(.green)
                                Text("译文 (\(session.targetLanguage.displayName))")
                                    .font(.subheadline)
                                    .fontWeight(.medium)
                                    .foregroundColor(.primary)
                            }
                            
                            Text(session.translatedText)
                                .font(.body)
                                .foregroundColor(.blue)
                                .padding()
                                .background(
                                    RoundedRectangle(cornerRadius: 8)
                                        .fill(Color.blue.opacity(0.1))
                                )
                        }
                    }
                    
                    // Duration info
                    if let endTime = session.endTime {
                        HStack {
                            Image(systemName: "clock")
                                .foregroundColor(.orange)
                            Text("录音时长: \(formatDuration(from: session.startTime, to: endTime))")
                                .font(.caption)
                                .foregroundColor(.secondary)
                        }
                    }
                }
                .transition(.opacity)
            }
        }
        .padding(.vertical, 8)
        .contentShape(Rectangle())
        .onTapGesture {
            withAnimation(.easeInOut(duration: 0.2)) {
                isExpanded.toggle()
            }
        }
    }
    
    private func formatDuration(from startTime: Date, to endTime: Date) -> String {
        let duration = endTime.timeIntervalSince(startTime)
        let minutes = Int(duration) / 60
        let seconds = Int(duration) % 60
        
        if minutes > 0 {
            return "\(minutes)分\(seconds)秒"
        } else {
            return "\(seconds)秒"
        }
    }
}

#Preview {
    TranslationHistoryView()
}