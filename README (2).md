# Tone-Adaptive Messaging API

A production-ready FastAPI service that rewrites dating messages for entrepreneurs in professional tones using Claude AI.

## 🎯 Features

- **Dual Tone Support**: Business-casual and formal tone variants
- **Quality-First**: Carefully crafted prompts with few-shot examples
- **Fast API**: Sub-2-second response times with Claude Sonnet
- **Mobile-Ready**: RESTful API designed for iOS/Android consumption
- **Comprehensive Testing**: Full test suite with quality validation

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Anthropic API key ([Get one here](https://console.anthropic.com/))

### Installation

1. **Clone and setup environment**
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

2. **Configure API key**
```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your Anthropic API key
# ANTHROPIC_API_KEY=sk-ant-...
```

3. **Run the server**
```bash
# Development mode (with auto-reload)
uvicorn main:app --reload

# Production mode
python main.py
```

The API will be available at `http://localhost:8000`

### API Documentation

Once running, visit:
- Interactive docs: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

## 📡 API Endpoints

### 1. Rewrite Single Tone
```http
POST /api/v1/rewrite
Content-Type: application/json

{
  "original_message": "Hey! Saw your profile, want to grab coffee?",
  "tone": "business-casual"
}
```

**Response:**
```json
{
  "original_message": "Hey! Saw your profile, want to grab coffee?",
  "rewrites": [
    {
      "tone": "business-casual",
      "rewritten_message": "Hi! I came across your profile and would love to grab coffee sometime. Would you be interested?",
      "processing_time_ms": 1234
    }
  ],
  "total_processing_time_ms": 1250
}
```

### 2. Rewrite Both Tones (Recommended)
```http
POST /api/v1/rewrite-both
Content-Type: application/json

{
  "original_message": "Your startup sounds cool! I'm in tech too.",
  "tone": "business-casual"
}
```

**Response:**
```json
{
  "original_message": "Your startup sounds cool! I'm in tech too.",
  "rewrites": [
    {
      "tone": "business-casual",
      "rewritten_message": "Your startup sounds fascinating! I'm also in the tech space and would love to connect.",
      "processing_time_ms": 1150
    },
    {
      "tone": "formal",
      "rewritten_message": "Your startup venture sounds quite compelling. I am also in the technology sector and would welcome the opportunity to connect.",
      "processing_time_ms": 1180
    }
  ],
  "total_processing_time_ms": 2350
}
```

## 🧪 Testing

### Run All Tests
```bash
# Make sure API key is set
export ANTHROPIC_API_KEY=sk-ant-...

# Run test suite
pytest test_api.py -v

# Run with output (to see rewrite examples)
pytest test_api.py -v -s
```

### Test Coverage

The test suite validates:
- ✅ API endpoint functionality
- ✅ Input validation
- ✅ Quality checks (no slang, key info preserved)
- ✅ Tone distinction (business-casual vs formal)
- ✅ Response latency
- ✅ Error handling

### Manual Testing with cURL

```bash
# Test business-casual tone
curl -X POST "http://localhost:8000/api/v1/rewrite" \
  -H "Content-Type: application/json" \
  -d '{
    "original_message": "Hey! Love your profile. Wanna chat?",
    "tone": "business-casual"
  }'

# Test both tones
curl -X POST "http://localhost:8000/api/v1/rewrite-both" \
  -H "Content-Type: application/json" \
  -d '{
    "original_message": "Your startup sounds awesome! I do SaaS too.",
    "tone": "formal"
  }'
```

## 📱 Mobile Integration Examples

### iOS (Swift)

```swift
import Foundation

struct MessageRewriteRequest: Codable {
    let originalMessage: String
    let tone: String
    
    enum CodingKeys: String, CodingKey {
        case originalMessage = "original_message"
        case tone
    }
}

struct RewriteVariant: Codable {
    let tone: String
    let rewrittenMessage: String
    let processingTimeMs: Int
    
    enum CodingKeys: String, CodingKey {
        case tone
        case rewrittenMessage = "rewritten_message"
        case processingTimeMs = "processing_time_ms"
    }
}

struct MessageRewriteResponse: Codable {
    let originalMessage: String
    let rewrites: [RewriteVariant]
    let totalProcessingTimeMs: Int
    
    enum CodingKeys: String, CodingKey {
        case originalMessage = "original_message"
        case rewrites
        case totalProcessingTimeMs = "total_processing_time_ms"
    }
}

class MessageRewriter {
    private let baseURL = "https://your-api.com/api/v1"
    
    func rewriteBothTones(
        message: String,
        completion: @escaping (Result<MessageRewriteResponse, Error>) -> Void
    ) {
        guard let url = URL(string: "\(baseURL)/rewrite-both") else {
            completion(.failure(NSError(domain: "Invalid URL", code: -1)))
            return
        }
        
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        let body = MessageRewriteRequest(
            originalMessage: message,
            tone: "business-casual"
        )
        
        do {
            request.httpBody = try JSONEncoder().encode(body)
        } catch {
            completion(.failure(error))
            return
        }
        
        URLSession.shared.dataTask(with: request) { data, response, error in
            if let error = error {
                completion(.failure(error))
                return
            }
            
            guard let data = data else {
                completion(.failure(NSError(domain: "No data", code: -1)))
                return
            }
            
            do {
                let response = try JSONDecoder().decode(
                    MessageRewriteResponse.self,
                    from: data
                )
                completion(.success(response))
            } catch {
                completion(.failure(error))
            }
        }.resume()
    }
}

// Usage Example
let rewriter = MessageRewriter()
rewriter.rewriteBothTones(message: "Hey! Want to grab coffee?") { result in
    switch result {
    case .success(let response):
        for variant in response.rewrites {
            print("\(variant.tone): \(variant.rewrittenMessage)")
        }
    case .failure(let error):
        print("Error: \(error)")
    }
}
```

### Android (Kotlin)

```kotlin
import kotlinx.serialization.Serializable
import kotlinx.serialization.SerialName
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.Body
import retrofit2.http.POST

@Serializable
data class MessageRewriteRequest(
    @SerialName("original_message") val originalMessage: String,
    val tone: String
)

@Serializable
data class RewriteVariant(
    val tone: String,
    @SerialName("rewritten_message") val rewrittenMessage: String,
    @SerialName("processing_time_ms") val processingTimeMs: Int
)

@Serializable
data class MessageRewriteResponse(
    @SerialName("original_message") val originalMessage: String,
    val rewrites: List<RewriteVariant>,
    @SerialName("total_processing_time_ms") val totalProcessingTimeMs: Int
)

interface MessageRewriteApi {
    @POST("/api/v1/rewrite-both")
    suspend fun rewriteBothTones(
        @Body request: MessageRewriteRequest
    ): MessageRewriteResponse
}

class MessageRewriter {
    private val api: MessageRewriteApi
    
    init {
        val retrofit = Retrofit.Builder()
            .baseUrl("https://your-api.com")
            .addConverterFactory(GsonConverterFactory.create())
            .build()
        
        api = retrofit.create(MessageRewriteApi::class.java)
    }
    
    suspend fun rewriteMessage(message: String): MessageRewriteResponse {
        return api.rewriteBothTones(
            MessageRewriteRequest(
                originalMessage = message,
                tone = "business-casual"
            )
        )
    }
}

// Usage Example (in a ViewModel or Repository)
class MessagingViewModel : ViewModel() {
    private val rewriter = MessageRewriter()
    
    fun rewriteMessage(message: String) {
        viewModelScope.launch {
            try {
                val response = rewriter.rewriteMessage(message)
                response.rewrites.forEach { variant ->
                    println("${variant.tone}: ${variant.rewrittenMessage}")
                }
            } catch (e: Exception) {
                println("Error: ${e.message}")
            }
        }
    }
}
```

## 💰 Cost Analysis

### Per Message Cost (Claude Sonnet)

Based on average message size (50 words):
- Input: ~65 tokens
- Output (both tones): ~200 tokens total
- **Cost per rewrite: ~$0.0004** (4 hundredths of a cent)

### At Scale

| Daily Messages | Monthly Cost |
|----------------|--------------|
| 1,000          | $12          |
| 10,000         | $120         |
| 100,000        | $1,200       |
| 1,000,000      | $12,000      |

**Cost Optimization Tips:**
1. Cache common phrases (not implemented yet)
2. Use Claude Haiku for development (5x cheaper)
3. Implement user rate limits
4. Consider batch processing for non-real-time use cases

## ⚡ Performance

### Expected Latency

- **Single tone**: 800ms - 1.5s
- **Both tones**: 1.5s - 2.5s
- **95th percentile**: < 3s

Latency breakdown:
- Network: ~100-200ms
- LLM processing: 700-1200ms (Sonnet)
- API overhead: < 50ms

### Optimization Options

1. **Use Claude Haiku**: ~2x faster (400-600ms per rewrite)
2. **Parallel processing**: Generate both tones simultaneously
3. **Caching**: Store rewrites for common phrases
4. **CDN deployment**: Reduce network latency

## 🚀 Deployment

### Option 1: Heroku (Easiest)

```bash
# Install Heroku CLI, then:
heroku create your-app-name
heroku config:set ANTHROPIC_API_KEY=sk-ant-...
git push heroku main
```

### Option 2: Railway

```bash
# Install Railway CLI, then:
railway init
railway add
railway up
```

### Option 3: AWS/GCP/Azure

See `DEPLOYMENT.md` for detailed cloud deployment guides.

### Environment Variables (Production)

```bash
ANTHROPIC_API_KEY=sk-ant-...
ENVIRONMENT=production
HOST=0.0.0.0
PORT=8000
```

## 🔒 Security Best Practices

1. **API Key Security**
   - Never commit `.env` files
   - Use environment variables in production
   - Rotate keys periodically

2. **Rate Limiting** (TODO - Phase 3)
   - Implement per-user limits (e.g., 50 rewrites/hour)
   - Use Redis for distributed rate limiting

3. **Input Validation**
   - Already implemented: length limits, content validation
   - Consider adding content moderation API

4. **CORS Configuration**
   - Update `allow_origins` in production to your app domains
   - Don't use `["*"]` in production

## 🎯 Roadmap

### Phase 1: MVP ✅
- [x] Core rewrite functionality
- [x] Both tone variants
- [x] Quality prompt engineering
- [x] Test suite
- [x] Mobile client examples

### Phase 2: Production Hardening
- [ ] Rate limiting per user
- [ ] Caching layer (Redis)
- [ ] Content moderation integration
- [ ] Monitoring/logging (Sentry)
- [ ] Performance metrics (DataDog)

### Phase 3: Advanced Features
- [ ] A/B testing framework
- [ ] Custom tone training
- [ ] Multi-language support
- [ ] Analytics dashboard

## 🐛 Troubleshooting

### "ANTHROPIC_API_KEY not found"
Make sure your `.env` file exists and contains:
```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

### Tests failing with 502 errors
Check that your API key is valid and you have API credits.

### Slow response times
- Try using Claude Haiku instead of Sonnet (change model in `main.py`)
- Check your internet connection
- Verify you're not rate-limited

## 📚 Additional Resources

- [Anthropic API Documentation](https://docs.anthropic.com/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Prompt Engineering Guide](https://docs.anthropic.com/claude/docs/prompt-engineering)

## 🤝 Contributing

This is an MVP implementation. Suggested improvements:
- Add more tone variants
- Implement caching
- Add analytics
- Build admin dashboard
- Multi-language support

## 📄 License

MIT License - feel free to use in your dating app!
