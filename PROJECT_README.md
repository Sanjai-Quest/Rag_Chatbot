# 🤖 HR Policy Chatbot - Enterprise Assistant

An intelligent enterprise chatbot system for HR policies and IT support using RAG (Retrieval Augmented Generation) with Google Gemini AI.

## 🌟 Features

- **🤖 AI-Powered Responses** - Uses Google Gemini (FREE API)
- **📚 RAG Technology** - Retrieves relevant documents before generating answers
- **🔒 Enterprise Security** - 2FA, encryption, content filtering
- **⚡ High Performance** - Caching, queue management, concurrent users
- **🎨 Dual Interface** - Simple Q&A and full-featured UI
- **📄 Document Processing** - Automatic PDF text extraction and indexing
- **🔍 Semantic Search** - Vector database with similarity matching

## 🚀 Quick Start

### Method 1: One-Click Start (Recommended)
```bash
# Double-click to run
RUN_CHATBOT.bat
```

### Method 2: Manual Start
```bash
# Install dependencies
pip install -r requirements.txt

# Initialize documents (first time only)
python document_processor.py

# Start server
python main.py
```

### Access the Chatbot
- **Simple UI**: http://localhost:8000/
- **Full UI**: http://localhost:8000/static/index.html
- **API Docs**: http://localhost:8000/docs

## 💬 Sample Questions

```
✓ What is the leave policy?
✓ How do I reset my password?
✓ Tell me about salary structure
✓ How to setup VPN?
✓ What are the working hours?
✓ Software installation process
```

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend UI   │────│   FastAPI API   │────│   RAG Engine    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                        │
                       ┌─────────────────┐    ┌─────────────────┐
                       │   Security      │    │  Vector DB      │
                       │   (2FA/Auth)    │    │  (ChromaDB)     │
                       └─────────────────┘    └─────────────────┘
                                │                        │
                       ┌─────────────────┐    ┌─────────────────┐
                       │   Cache         │    │  Gemini AI      │
                       │   (In-Memory)   │    │  (Google)       │
                       └─────────────────┘    └─────────────────┘
```

## 📁 Project Structure

```
chatbot/
├── main.py                 # FastAPI server
├── rag_engine.py          # RAG implementation
├── document_processor.py  # PDF processing & vector DB
├── security.py            # Authentication & encryption
├── cache_manager.py       # Response caching
├── queue_manager.py       # Request queue management
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── .env.example          # Environment template
├── RUN_CHATBOT.bat       # One-click startup script
├── static/
│   ├── simple.html       # Simple Q&A interface
│   └── index.html        # Full-featured interface
├── hr-policy.pdf         # Sample HR document
├── it-support.pdf        # Sample IT document
└── docs/
    ├── QUICK_START.md    # Quick start guide
    ├── GEMINI_SETUP.md   # Gemini API setup
    └── START_HERE.md     # Complete guide
```

## ⚙️ Configuration

### Required Setup
1. **Copy environment file**:
   ```bash
   copy .env.example .env
   ```

2. **Get FREE Gemini API key** (optional but recommended):
   - Visit: https://makersuite.google.com/app/apikey
   - Add to `.env`: `GEMINI_API_KEY=your-key-here`

3. **Run the system**:
   ```bash
   python main.py
   ```

### Key Settings (.env)
```env
# AI Configuration
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-1.5-flash

# Performance
SIMILARITY_THRESHOLD=0.1
MAX_CONCURRENT_USERS=5
CACHE_TTL_SECONDS=3600

# Security
ENABLE_2FA=true
SECRET_KEY=your-secret-key
ENCRYPTION_KEY=your-encryption-key
```

## 🛠️ Technology Stack

- **Backend**: FastAPI, Python 3.8+
- **AI/LLM**: Google Gemini 1.5 Flash (FREE)
- **Vector DB**: ChromaDB with sentence-transformers
- **Security**: JWT, Fernet encryption, 2FA
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Document Processing**: PyPDF, LangChain
- **Caching**: In-memory with TTL

## 🔒 Security Features

- **Two-Factor Authentication (2FA)** - 6-digit codes with expiry
- **Session Management** - JWT-based secure sessions
- **Content Filtering** - Profanity detection and PII masking
- **Data Encryption** - Fernet encryption for sensitive data
- **Audit Logging** - All interactions logged
- **Rate Limiting** - Request queuing and concurrency control

## 📊 Performance Features

- **Response Caching** - 1-hour TTL for frequent queries
- **Queue Management** - Handle up to 5 concurrent users
- **Timeout Protection** - 5-second response timeout
- **Fallback Mode** - Works without AI API (uses documents directly)
- **Efficient Retrieval** - Vector similarity search with configurable threshold

## 🧪 Testing

```bash
# Test the complete system
python test_system.py

# Test individual components
python document_processor.py  # Initialize documents
python -c "from rag_engine import get_rag_engine; print('RAG OK')"
```

## 📚 API Endpoints

### Authentication
- `POST /auth/session` - Create session with 2FA
- `POST /auth/verify-2fa` - Verify 2FA code

### Chat
- `POST /chat` - Send query and get AI response

### System
- `GET /health` - Health check
- `GET /stats` - System statistics
- `POST /cache/clear` - Clear response cache

## 🔧 Troubleshooting

### Common Issues

1. **"Not Found" Error**:
   - Ensure server is running: `python main.py`
   - Check URL: http://localhost:8000

2. **No Answers Generated**:
   - Documents may not be loaded: `python document_processor.py`
   - Check similarity threshold in `.env`

3. **Gemini API Issues**:
   - System works in fallback mode without API
   - Check API key in `.env` file
   - Verify model name: `gemini-1.5-flash`

### Logs
```bash
# View logs
type logs\chatbot.log

# Real-time monitoring
tail -f logs/chatbot.log
```

## 🚀 Deployment

### Local Development
```bash
python main.py
# Access: http://localhost:8000
```

### Production Considerations
- Change all demo keys in `.env`
- Enable HTTPS/SSL
- Use external Redis for caching
- Set up proper logging
- Configure firewall rules

## 📈 Scalability

- **Horizontal**: Multiple FastAPI instances behind load balancer
- **Vertical**: Increase `MAX_CONCURRENT_USERS` and server resources
- **Database**: External ChromaDB or vector database service
- **Caching**: Redis cluster for distributed caching

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Google Gemini** for free AI API
- **ChromaDB** for vector database
- **Sentence Transformers** for embeddings
- **FastAPI** for web framework

## 📞 Support

- **Documentation**: See `/docs` folder
- **Issues**: Create GitHub issue
- **Quick Start**: Run `RUN_CHATBOT.bat`

---

## 🎯 Project Highlights

✅ **Complete RAG Implementation** - From document processing to AI responses  
✅ **Production Ready** - Security, caching, error handling  
✅ **User Friendly** - Simple interface and one-click startup  
✅ **Cost Effective** - Uses free APIs and open-source tools  
✅ **Scalable Architecture** - Modular design for easy expansion  
✅ **Comprehensive Documentation** - Multiple guides and examples  

**Built with ❤️ for enterprise HR and IT support automation**
