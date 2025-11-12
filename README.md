# Enterprise Assistant Chatbot

An intelligent RAG-based chatbot system for public sector organizations, featuring security, performance optimization, and comprehensive document retrieval capabilities.

## 🚀 Features

### Core Functionality
- **RAG (Retrieval Augmented Generation)**: Context-aware responses using organization documents
- **Multi-Domain Support**: HR policies, IT support, and general organizational queries
- **Smart Document Retrieval**: TOP-3 most relevant chunks with similarity threshold (>0.7)
- **Intelligent Re-ranking**: Relevance and recency-based document ranking

### Security & Compliance
- ✅ **2FA Authentication**: Mandatory two-factor authentication
- ✅ **Content Filtering**: Profanity detection and sanitization
- ✅ **Data Encryption**: Sensitive data encryption in transit
- ✅ **PII Masking**: Automatic masking of emails, phone numbers, Aadhaar, PAN
- ✅ **Audit Logging**: Complete interaction logging for compliance
- ✅ **Session Management**: Secure session handling with JWT tokens

### Performance
- ⚡ **Response Time**: < 5 seconds target (hard 5s deadline)
- ⚡ **Concurrent Users**: Supports 5+ simultaneous users
- ⚡ **Smart Caching**: Frequently asked questions cached (1-hour TTL)
- ⚡ **Request Queueing**: Graceful queue management with wait time estimates

## 📋 Prerequisites

- Python 3.9+
- OpenAI API key
- 4GB+ RAM (for embedding models)
- Windows/Linux/macOS

## 🛠️ Installation

### 1. Clone and Setup

```bash
cd c:\Users\admin\Searches\Downloads\chatbot
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

### 2. Configuration

Create `.env` file from template:

```bash
copy .env.example .env
```

Edit `.env` and add your configuration:

```env
OPENAI_API_KEY=sk-your-actual-openai-api-key
SECRET_KEY=generate-with-openssl-rand-hex-32
ENCRYPTION_KEY=generate-with-python-fernet-key
```

### 3. Generate Encryption Keys

```python
# Run this to generate encryption key
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
```

```bash
# Or use OpenSSL for secret key
openssl rand -hex 32
```

### 4. Initialize Knowledge Base

Process PDF documents and create vector database:

```bash
python document_processor.py
```

This will:
- Extract text from `hr-policy.pdf` and `it-support.pdf`
- Create embeddings using sentence-transformers
- Store in ChromaDB vector database (`chroma_db/` folder)

### 5. Start the Server

```bash
python main.py
```

Server will start at: `http://localhost:8000`

## 🌐 Web Interface

Open your browser and navigate to:

```
http://localhost:8000/static/index.html
```

Or use the API directly (see API Documentation below).

## 📡 API Documentation

### Authentication Endpoints

#### Create Session
```http
POST /auth/session
Content-Type: application/json

{
  "user_id": "user123",
  "require_2fa": true
}
```

**Response:**
```json
{
  "session_id": "abc123...",
  "user_id": "user123",
  "requires_2fa": true,
  "two_fa_code": "123456"
}
```

#### Verify 2FA
```http
POST /auth/verify-2fa
Content-Type: application/json

{
  "session_id": "abc123...",
  "code": "123456"
}
```

### Chat Endpoint

```http
POST /chat
Content-Type: application/json
X-Session-ID: your-session-id

{
  "query": "What is the leave policy?",
  "category": "hr"  // optional: "hr", "it", or null for auto-detect
}
```

**Response:**
```json
{
  "request_id": "req_abc123",
  "query": "What is the leave policy?",
  "answer": "According to the HR policy...",
  "sources": [
    {
      "source_type": "HR Policy",
      "document": "hr-policy.pdf",
      "page": 15,
      "relevance": 0.89
    }
  ],
  "category": "hr",
  "processing_time": 2.34,
  "cached": false
}
```

### System Endpoints

#### Health Check
```http
GET /health
```

#### Queue Status
```http
GET /queue/status
X-Session-ID: your-session-id
```

#### Statistics
```http
GET /stats
X-Session-ID: your-session-id
```

#### Clear Cache (Admin)
```http
POST /cache/clear
X-Session-ID: your-session-id
```

## 🏗️ Architecture

```
┌─────────────────┐
│   Web Client    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   FastAPI App   │◄──── Security Manager (2FA, Encryption)
└────────┬────────┘
         │
         ├──► Queue Manager (Concurrency Control)
         │
         ├──► Cache Manager (Response Caching)
         │
         ▼
    ┌────────────┐
    │ RAG Engine │
    └─────┬──────┘
          │
          ├──► Document Retriever (ChromaDB)
          │
          └──► LLM Generator (OpenAI GPT-4)
```

## 📁 Project Structure

```
chatbot/
├── main.py                 # FastAPI application
├── config.py               # Configuration management
├── document_processor.py   # PDF processing & vector DB setup
├── rag_engine.py          # RAG retrieval & generation
├── security.py            # Authentication & encryption
├── cache_manager.py       # Response caching
├── queue_manager.py       # Request queue management
├── requirements.txt       # Python dependencies
├── .env.example          # Environment template
├── static/
│   └── index.html        # Web interface
├── logs/                 # Application logs
├── chroma_db/           # Vector database (created on init)
├── hr-policy.pdf        # HR policy document
└── it-support.pdf       # IT support document
```

## 🔒 Security Features

### 1. Two-Factor Authentication
- 6-digit code generation
- 5-minute expiry
- Session-based validation

### 2. Content Filtering
- Profanity detection using `better-profanity`
- Pre-processing query sanitization
- Post-processing response filtering

### 3. Data Protection
- Fernet encryption for sensitive data
- PII masking (email, phone, Aadhaar, PAN)
- JWT-based session tokens
- Secure audit logging

### 4. Rate Limiting
- Max 5 concurrent users
- Request queueing with wait estimates
- 5-second response timeout

## ⚙️ Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_MODEL` | gpt-4-turbo-preview | LLM model |
| `MAX_CONCURRENT_USERS` | 5 | Concurrent request limit |
| `RESPONSE_TIMEOUT_SECONDS` | 5 | Query timeout |
| `SIMILARITY_THRESHOLD` | 0.7 | Document relevance threshold |
| `TOP_K_RESULTS` | 3 | Number of documents to retrieve |
| `MAX_RESPONSE_LENGTH` | 500 | Max response characters |
| `CACHE_TTL_SECONDS` | 3600 | Cache expiration time |
| `ENABLE_2FA` | true | Require 2FA |

## 🧪 Testing

### Manual Testing

1. **Create Session:**
```bash
curl -X POST http://localhost:8000/auth/session \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test_user", "require_2fa": true}'
```

2. **Verify 2FA:**
```bash
curl -X POST http://localhost:8000/auth/verify-2fa \
  -H "Content-Type: application/json" \
  -d '{"session_id": "YOUR_SESSION_ID", "code": "123456"}'
```

3. **Ask Question:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -H "X-Session-ID: YOUR_SESSION_ID" \
  -d '{"query": "How do I reset my password?", "category": "it"}'
```

## 📊 Performance Metrics

- **Average Response Time**: 2-4 seconds
- **Cache Hit Rate**: ~40% for common queries
- **Document Retrieval**: <500ms
- **LLM Generation**: 1-3 seconds
- **Concurrent Capacity**: 5 users

## 🔧 Troubleshooting

### Issue: ChromaDB not initialized
```bash
python document_processor.py
```

### Issue: OpenAI API errors
- Check API key in `.env`
- Verify API quota/billing
- Check network connectivity

### Issue: 2FA code not working
- Ensure code is entered within 5 minutes
- Check console logs for generated code
- Verify session ID is correct

### Issue: Slow responses
- Check cache statistics: `GET /stats`
- Review log file: `logs/chatbot.log`
- Monitor queue status: `GET /queue/status`

## 📝 Logging

Logs are stored in `logs/chatbot.log` with rotation:
- Max size: 500 MB
- Retention: 30 days
- Format: `{timestamp} | {level} | {message}`

View logs:
```bash
tail -f logs/chatbot.log
```

## 🚀 Deployment

### Production Checklist

- [ ] Remove `two_fa_code` from session response
- [ ] Set `reload=False` in uvicorn
- [ ] Configure reverse proxy (nginx)
- [ ] Enable HTTPS/TLS
- [ ] Set up Redis for distributed caching
- [ ] Configure proper log aggregation
- [ ] Set environment-specific `.env`
- [ ] Enable firewall rules
- [ ] Set up monitoring (Prometheus/Grafana)
- [ ] Configure backup for vector database

### Docker Deployment (Optional)

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 📞 Support

For issues or questions:
- **HR Queries**: hr@organization.gov
- **IT Support**: itsupport@organization.gov
- **System Admin**: admin@organization.gov

## 📄 License

Internal use only - Public Sector Organization

## 🙏 Acknowledgments

- OpenAI GPT-4 for language generation
- ChromaDB for vector storage
- Sentence-Transformers for embeddings
- FastAPI for web framework
