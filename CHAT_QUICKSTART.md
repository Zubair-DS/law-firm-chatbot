# Law Firm Chatbot - Chat API Quick Start Guide

## 🚀 New Chat Features with GPT-4.1-mini

Your law firm chatbot now includes powerful chat capabilities powered by Azure OpenAI's GPT-4.1-mini model!

## ✨ What's New

### Chat Features
- **Interactive Chat**: Have conversations with the AI assistant about legal topics
- **Document-Aware Responses**: Assistant can search and reference your uploaded documents
- **Document Summarization**: Generate comprehensive summaries of legal documents
- **Information Extraction**: Extract key information from contracts, cases, and correspondence

### Available Endpoints

#### 1. Chat with Assistant
```
POST /chat
```
Have conversations with the AI assistant. The assistant can search through your uploaded documents to provide contextual responses.

**Example Request:**
```json
{
  "message": "Can you help me understand the key terms in my employment contracts?",
  "use_documents": true,
  "conversation_history": [
    {"role": "user", "content": "Hello!"},
    {"role": "assistant", "content": "Hello! How can I help you today?"}
  ]
}
```

#### 2. Document Summarization
```
POST /chat/summarize
```
Generate comprehensive summaries of legal documents.

**Example Request:**
```json
{
  "content": "Your legal document content here...",
  "document_name": "Employment Contract - John Doe"
}
```

#### 3. Information Extraction
```
POST /chat/extract
```
Extract structured information from legal documents.

**Example Request:**
```json
{
  "content": "Your legal document content here...",
  "extraction_type": "contract"
}
```

**Extraction Types:**
- `general`: General key information
- `contract`: Contract-specific details (parties, dates, terms)
- `case`: Case information (parties, court, dates, rulings)
- `correspondence`: Communication details (sender, recipient, action items)

## 🧪 Testing Your Setup

### 1. Quick Connection Test
```powershell
cd c:\Users\poc\Music\Integration\law-firm-chatbot
python scripts\test_chatbot.py
```

### 2. Start the Application
```powershell
# Create virtual environment (if not done already)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn app.main:app --reload
```

### 3. Test the API
Open your browser to: http://localhost:8000/docs

You'll see the interactive API documentation with all endpoints including the new chat features.

## 📋 Configuration Summary

Your `.env` file now includes:

```env
# Chat Model Configuration
AZURE_OPENAI_CHAT_MODEL=gpt-4-turbo
AZURE_OPENAI_CHAT_DEPLOYMENT=gpt-4.1-mini

# Chat Parameters
CHAT_MAX_TOKENS=4000
CHAT_TEMPERATURE=0.7
CHAT_TOP_P=0.95
CHAT_FREQUENCY_PENALTY=0.0
CHAT_PRESENCE_PENALTY=0.0
CHAT_MAX_RESPONSE_TOKENS=1500
```

## 🎯 Example Use Cases

### 1. Contract Analysis
```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: law-firm-api-key-2024" \
  -d '{
    "message": "What are the termination clauses in our service agreements?",
    "use_documents": true
  }'
```

### 2. Document Summary
```bash
curl -X POST "http://localhost:8000/chat/summarize" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: law-firm-api-key-2024" \
  -d '{
    "content": "Your legal document content...",
    "document_name": "Client Agreement 2024"
  }'
```

### 3. Case Information Extraction
```bash
curl -X POST "http://localhost:8000/chat/extract" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: law-firm-api-key-2024" \
  -d '{
    "content": "Your case document content...",
    "extraction_type": "case"
  }'
```

## 🔒 Security Notes

- All chat endpoints require API key authentication
- Document content is processed securely through Azure OpenAI
- No data is stored permanently in the chat service
- All requests are logged for auditing purposes

## 🎉 Ready to Use!

Your law firm chatbot with GPT-4.1-mini is now fully configured and ready to help with:

- ✅ Document uploads and processing
- ✅ Vector search across your documents  
- ✅ Interactive chat with document context
- ✅ Document summarization
- ✅ Information extraction
- ✅ Legal document analysis

Start the application and begin chatting with your AI legal assistant!
