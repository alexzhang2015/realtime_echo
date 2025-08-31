# OpenAI Realtime API Integration

Echo Translation Service 现在完全集成了 OpenAI Realtime API，提供低延迟的实时语音翻译功能。

## 🚀 核心特性

### OpenAI Realtime API 集成
- **WebSocket 连接**: 使用 `wss://api.openai.com/v1/realtime` 进行持久连接
- **GPT-4o Realtime**: 使用最新的 `gpt-4o-realtime-preview-2024-12-17` 模型
- **实时音频处理**: 支持 PCM16 格式的音频输入输出
- **专业翻译指令**: 针对会议场景优化的翻译提示词

### 实时翻译能力
- **音频流翻译**: 实时音频数据流式处理
- **文本翻译**: 支持文本到文本的即时翻译  
- **语言检测**: 自动识别输入语言
- **会话管理**: 支持多个并发翻译会话

## 📋 API 架构

### 新增组件

#### 1. OpenAIRealtimeClient
```python
class OpenAIRealtimeClient:
    """OpenAI Realtime API WebSocket 客户端"""
    
    async def connect()                    # 建立 WebSocket 连接
    async def configure_session()          # 配置翻译会话
    async def send_audio(audio_data)       # 发送音频数据
    async def send_text(text)              # 发送文本数据
    async def receive_events()             # 接收实时事件
```

#### 2. OpenAIRealtimeProvider  
```python
class OpenAIRealtimeProvider(TranslationProvider):
    """OpenAI Realtime API 翻译提供者"""
    
    async def translate(text, source_lang, target_lang) -> str
    async def detect_language(text) -> LanguageDetection
```

#### 3. WebSocket API 端点
```
POST /api/v1/realtime/translate  # WebSocket 端点
GET  /api/v1/realtime/connections # 活跃连接状态
POST /api/v1/realtime/broadcast   # 广播消息
```

## 🔧 配置说明

### 环境变量
```bash
# OpenAI API 配置
OPENAI_API_KEY=your-openai-api-key
TRANSLATION_PROVIDER=openai  # 使用 OpenAI 提供者

# 可选配置
OPENAI_MODEL=gpt-4o-realtime-preview-2024-12-17
```

### 配置文件更新
```python
# app/core/config.py
translation_provider: str = Field(default="mock", env="TRANSLATION_PROVIDER")
openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
```

## 💡 使用示例

### 1. 基础文本翻译
```python
from app.services.translation_service import TranslationService
from app.schemas.translation import SupportedLanguage

service = TranslationService()

result = await service.translate(
    text="你好世界",
    source_lang=SupportedLanguage.CHINESE,
    target_lang=SupportedLanguage.ENGLISH
)

print(result.translated_text)  # "Hello world"
```

### 2. 创建实时翻译会话
```python
# 创建会话
session_id = "meeting-session-123"
success = await service.create_realtime_session(
    session_id, "zh", "en"
)

if success:
    # 发送音频数据
    audio_data = get_audio_bytes()  # PCM16 格式
    await service.send_audio_to_session(session_id, audio_data)
    
    # 关闭会话
    await service.close_realtime_session(session_id)
```

### 3. WebSocket 客户端示例
```javascript
const ws = new WebSocket('ws://localhost:8000/api/v1/realtime/translate');

// 创建翻译会话
ws.send(JSON.stringify({
    type: "session.create",
    source_lang: "zh",
    target_lang: "en",
    session_id: "client-session-123"
}));

// 发送文本翻译
ws.send(JSON.stringify({
    type: "text.translate",
    text: "你好世界",
    source_lang: "zh",
    target_lang: "en"
}));

// 监听翻译结果
ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    if (data.type === "translation.result") {
        console.log("翻译结果:", data.translated_text);
    }
};
```

## 🎯 WebSocket 消息协议

### 客户端 -> 服务器

#### 创建会话
```json
{
    "type": "session.create",
    "source_lang": "zh",
    "target_lang": "en", 
    "session_id": "optional-session-id"
}
```

#### 文本翻译
```json
{
    "type": "text.translate",
    "text": "要翻译的文本",
    "source_lang": "zh",
    "target_lang": "en",
    "session_id": "session-id"
}
```

#### 音频数据
```json
{
    "type": "audio.send",
    "session_id": "session-id",
    "audio_data": "base64-encoded-pcm16-audio"
}
```

### 服务器 -> 客户端

#### 会话创建成功
```json
{
    "type": "session.created",
    "session_id": "session-id",
    "source_lang": "zh",
    "target_lang": "en",
    "status": "connected"
}
```

#### 翻译结果
```json
{
    "type": "translation.result",
    "session_id": "session-id",
    "translation_id": "trans-123",
    "original_text": "原始文本",
    "translated_text": "翻译结果",
    "confidence": 0.95,
    "created_at": "2024-01-15T10:30:00Z"
}
```

#### 音频确认
```json
{
    "type": "audio.received",
    "session_id": "session-id", 
    "audio_length": 1024,
    "status": "processing"
}
```

## 🚦 启动方式

### 环境配置
复制环境配置模板：
```bash
cp .env.example .env
```

编辑 `.env` 文件，添加您的 OpenAI API Key：
```bash
# .env 文件内容
OPENAI_API_KEY=sk-proj-your-actual-openai-api-key-here
TRANSLATION_PROVIDER=openai
```

### 开发模式 (Mock 提供者)
```bash
# 使用 Mock 提供者，不需要 OpenAI API Key
# 在 .env 中设置 TRANSLATION_PROVIDER=mock 或保持默认
uv run python main.py dev
```

### OpenAI 模式
```bash
# 确保 .env 文件已配置 OPENAI_API_KEY 和 TRANSLATION_PROVIDER=openai
uv run python main.py dev
```

### 测试运行
```bash
# 运行示例测试
uv run python example_usage.py

# 运行完整测试套件
uv run pytest tests/ -v
```

## 🧪 测试覆盖

### 核心测试
- ✅ OpenAI 客户端初始化和配置
- ✅ WebSocket 连接和事件处理
- ✅ 翻译服务集成
- ✅ 实时会话管理
- ✅ WebSocket API 端点
- ✅ 错误处理和回退机制

### Mock vs Real API
- **Mock 模式**: 本地开发和测试，无需真实 API 调用
- **OpenAI 模式**: 生产环境，需要有效的 OpenAI API Key
- **自动回退**: API 失败时自动降级为 Mock 模式

## 🎨 会议场景优化

### 专业翻译指令
```python
instructions = f"""You are a professional real-time translator for meeting scenarios. 
Your task is to translate spoken {source_language} into {target_language} in real-time.

IMPORTANT GUIDELINES:
1. Translate the speech naturally while preserving the speaker's tone and emotion
2. Handle meeting-specific terminology and business contexts appropriately  
3. For incomplete sentences, provide partial translations and update as more context arrives
4. Maintain consistent speaker identification and context across conversations
5. Preserve numbers, names, and technical terms accurately
6. Respond only with the translated text, no explanations or metadata

Current translation direction: {source_language} → {target_language}"""
```

### 音频参数优化
```python
session_config = {
    "modalities": ["audio", "text"],
    "voice": "alloy",
    "input_audio_format": "pcm16",
    "output_audio_format": "pcm16", 
    "turn_detection": {
        "type": "server_vad",
        "threshold": 0.5,
        "prefix_padding_ms": 300,
        "silence_duration_ms": 500
    },
    "temperature": 0.3,  # 更准确的翻译
    "max_response_output_tokens": 4096
}
```

## 🔒 安全和隐私

### API Key 安全
- 使用环境变量存储 API Key
- 支持多环境配置 (开发/测试/生产)
- 不在日志中记录敏感信息

### 数据隐私
- 音频数据实时处理，不持久化存储
- 翻译历史可选择性缓存
- 支持会话清理和数据删除

## 📊 性能指标

### OpenAI Realtime API 优势
- **超低延迟**: WebSocket 持久连接，< 500ms 响应
- **原生音频**: 直接处理音频流，保持语调和情感
- **高精度**: GPT-4o 级别的翻译质量
- **实时流式**: 渐进式翻译输出

### 成本估算
- **音频输入**: ~$0.06/分钟
- **音频输出**: ~$0.24/分钟  
- **文本翻译**: $5/1M 输入 + $20/1M 输出 tokens

## 🚧 开发路线图

### 已完成 ✅
- OpenAI Realtime API 集成
- WebSocket 实时翻译端点
- 音频流处理架构
- 会议场景优化
- 完整测试覆盖

### 计划中 🎯
- iOS 客户端 WebSocket 集成
- 多人会议支持
- 语音克隆和个性化
- 实时字幕显示
- 云端部署优化

---

## 快速开始 🚀

1. **安装依赖**
   ```bash
   uv sync --dev
   ```

2. **配置环境**
   ```bash
   cp .env.example .env
   # 编辑 .env 文件，设置您的 OpenAI API Key
   ```

3. **启动服务**
   ```bash
   uv run python main.py dev
   ```

4. **测试翻译**
   ```bash
   uv run python example_usage.py
   ```

5. **WebSocket 测试**
   ```
   打开 http://localhost:8000/docs
   测试 WebSocket 端点: ws://localhost:8000/api/v1/realtime/translate
   ```

现在您的 Echo Translation Service 已经完全集成了 OpenAI Realtime API，可以提供专业级的实时语音翻译服务！🎉