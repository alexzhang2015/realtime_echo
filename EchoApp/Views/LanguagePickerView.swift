import SwiftUI

struct LanguagePickerView: View {
    @Binding var sourceLanguage: Language
    @Binding var targetLanguage: Language
    @Environment(\.dismiss) private var dismiss
    
    @State private var selectedTab: LanguagePickerTab = .source
    @State private var isDismissing = false
    
    enum LanguagePickerTab: String, CaseIterable {
        case source = "源语言"
        case target = "目标语言"
    }
    
    var body: some View {
        NavigationView {
            VStack(spacing: 0) {
                // Custom tab picker
                languageTabPicker
                
                // Language list
                ScrollView {
                    LazyVStack(spacing: 0) {
                        ForEach(Language.allLanguages, id: \.code) { language in
                            languageRow(for: language)
                        }
                    }
                }
            }
            .navigationTitle("选择语言")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("完成") {
                        dismiss()
                    }
                    .accessibilityIdentifier("language-picker-done")
                }
            }
        }
        .accessibilityIdentifier("language-picker")
    }
    
    private var languageTabPicker: some View {
        HStack(spacing: 0) {
            ForEach(LanguagePickerTab.allCases, id: \.self) { tab in
                Button(action: { selectedTab = tab }) {
                    VStack(spacing: 8) {
                        Text(tab.rawValue)
                            .font(.system(size: 16, weight: .medium))
                            .foregroundColor(selectedTab == tab ? .blue : .secondary)
                        
                        Rectangle()
                            .fill(selectedTab == tab ? Color.blue : Color.clear)
                            .frame(height: 2)
                    }
                }
                .frame(maxWidth: .infinity)
            }
        }
        .padding(.horizontal, 20)
        .background(Color(.systemGroupedBackground))
    }
    
    private func languageRow(for language: Language) -> some View {
        Button(action: { selectLanguage(language) }) {
            HStack {
                Text(language.displayName)
                    .font(.system(size: 17))
                    .foregroundColor(.primary)
                
                Spacer()
                
                if isLanguageSelected(language) {
                    Image(systemName: "checkmark")
                        .font(.system(size: 16, weight: .semibold))
                        .foregroundColor(.blue)
                }
            }
            .padding(.horizontal, 20)
            .padding(.vertical, 16)
            .background(Color(.systemBackground))
            .overlay(
                Rectangle()
                    .frame(height: 0.5)
                    .foregroundColor(Color(.separator))
                    .padding(.leading, 20),
                alignment: .bottom
            )
        }
        .buttonStyle(PlainButtonStyle())
        .accessibilityIdentifier("language-option-\(language.code)")
        .accessibilityLabel("选择\(language.displayName)")
        .accessibilityValue(isLanguageSelected(language) ? "已选中" : "未选中")
    }
    
    private func selectLanguage(_ language: Language) {
        guard !isDismissing else { return }
        isDismissing = true
        
        switch selectedTab {
        case .source:
            sourceLanguage = language
        case .target:
            targetLanguage = language
        }
        
        // Auto-dismiss after selection with proper cleanup
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.2) { [dismiss] in
            dismiss()
        }
    }
    
    private func isLanguageSelected(_ language: Language) -> Bool {
        switch selectedTab {
        case .source:
            return sourceLanguage.code == language.code
        case .target:
            return targetLanguage.code == language.code
        }
    }
}

#Preview {
    LanguagePickerView(
        sourceLanguage: .constant(.chinese),
        targetLanguage: .constant(.english)
    )
}