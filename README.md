<div align="center">

# 🤖 AI Messenger Bot

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)](https://flask.palletsprojects.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4-orange.svg)](https://openai.com/)
[![Gemini](https://img.shields.io/badge/Google-Gemini-blue.svg)](https://ai.google.dev/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](http://makeapullrequest.com)

**An intelligent AI-powered chatbot for Facebook Messenger that automatically responds to your business messages using OpenAI GPT or Google Gemini.**

[Features](#-features) •
[Quick Start](#-quick-start) •
[Configuration](#%EF%B8%8F-configuration) •
[Deployment](#-deployment) •
[Contributing](#-contributing)

</div>

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🧠 **AI-Powered Responses** | Intelligent replies using OpenAI GPT-4/3.5 or Google Gemini |
| 📚 **Knowledge Base** | Customizable company knowledge for accurate responses |
| 💬 **Conversation History** | Maintains context across messages for natural conversations |
| ⚡ **Quick Replies** | Interactive buttons for common questions |
| ⌨️ **Typing Indicators** | Shows "..." while generating responses |
| 🔄 **Multi-LLM Support** | Switch between OpenAI and Gemini easily |
| 🔒 **Secure** | Webhook verification and secure token handling |

## 📁 Project Structure

```
ai-messenger-bot/
├── app.py                 # Main Flask application
├── config.py              # Centralized configuration
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
├── knowledge/
│   ├── __init__.py
│   └── company.py         # Your company knowledge base
└── services/
    ├── __init__.py
    ├── messenger.py       # Messenger API service
    └── llm.py             # LLM integration (OpenAI/Gemini)
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- A Facebook Page
- Meta Developer Account
- OpenAI API key or Google AI API key

### Installation

```bash
# Clone the repository
git clone https://github.com/Niainarisoa01/AI_MESSENGER_BOT.git
cd AI_MESSENGER_BOT

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
```

### Run Locally

```bash
python app.py
```

The server will start at `http://localhost:5000`

### Expose with ngrok (for testing)

```bash
ngrok http 5000
```

Use the ngrok URL as your webhook URL in Meta Developer Console.

## ⚙️ Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```env
# Meta/Facebook Messenger
META_PAGE_ACCESS_TOKEN=your_page_access_token
META_VERIFY_TOKEN=your_custom_verify_token
META_APP_SECRET=your_app_secret

# LLM Provider: "openai" or "gemini"
LLM_PROVIDER=openai

# OpenAI
OPENAI_API_KEY=sk-your-openai-key
OPENAI_MODEL=gpt-3.5-turbo

# Google Gemini
GOOGLE_API_KEY=your-google-key
GEMINI_MODEL=gemini-pro

# Server
PORT=5000
FLASK_DEBUG=0
```

### Customize Knowledge Base

Edit `knowledge/company.py` to add your business information:

```python
SYSTEM_PROMPT = """
You are the virtual assistant for [YOUR COMPANY NAME].

INFORMATION:
- Company: [Your company name]
- Services: [Your services]
- Contact: [Contact info]
...
"""
```

## 🔧 Meta Developer Setup

### Step 1: Create Meta App

1. Go to [developers.facebook.com](https://developers.facebook.com)
2. Create a new app → Type: "Business"
3. Add the "Messenger" product

### Step 2: Configure Facebook Page

1. Link a Facebook Page to your app
2. Generate the **Page Access Token**
3. Copy the token to your `.env` file

### Step 3: Configure Webhook

1. In "Webhooks", click "Edit Subscription"
2. **Callback URL**: `https://your-domain.com/webhook`
3. **Verify Token**: Same as in your `.env`
4. Subscribe to: `messages`, `messaging_postbacks`

### Step 4: Permissions

Request these permissions:
- `pages_messaging`
- `pages_read_engagement`

## 🌐 Deployment

### Heroku

```bash
# Create Procfile
echo "web: gunicorn app:app" > Procfile

# Deploy
heroku create your-bot-name
heroku config:set META_PAGE_ACCESS_TOKEN=xxx
heroku config:set META_VERIFY_TOKEN=xxx
heroku config:set OPENAI_API_KEY=xxx
heroku config:set LLM_PROVIDER=openai
git push heroku main
```

### Railway / Render

These platforms auto-detect Flask apps. Just connect your GitHub repo.

### Docker

```bash
docker build -t ai-messenger-bot .
docker run -p 5000:5000 --env-file .env ai-messenger-bot
```

### VPS (Ubuntu)

```bash
# Install dependencies
sudo apt update && sudo apt install python3-pip nginx

# Set up Gunicorn
pip install gunicorn
gunicorn --bind 0.0.0.0:5000 app:app

# Configure Nginx as reverse proxy
```

## 🧪 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check / Server status |
| `/health` | GET | Health check endpoint |
| `/webhook` | GET | Webhook verification |
| `/webhook` | POST | Receive messages |

## 🐛 Troubleshooting

<details>
<summary><strong>Webhook verification fails</strong></summary>

- Ensure `META_VERIFY_TOKEN` matches in both Meta Developer and `.env`
- Make sure the server is accessible (ngrok must be running)
</details>

<details>
<summary><strong>Bot doesn't respond</strong></summary>

- Check logs: `python app.py`
- Verify `META_PAGE_ACCESS_TOKEN` is correct
- Ensure Messenger permissions are granted
</details>

<details>
<summary><strong>LLM errors</strong></summary>

- Verify your API key is valid
- OpenAI: Check if you have credits
- Gemini: Check usage limits
</details>

## 🤝 Contributing

Contributions are welcome! Please read our [Contributing Guide](CONTRIBUTING.md) first.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⭐ Show Your Support

Give a ⭐️ if this project helped you!

## 🔗 Links

- [Meta Messenger Platform](https://developers.facebook.com/docs/messenger-platform/)
- [OpenAI API](https://platform.openai.com/docs/)
- [Google Gemini API](https://ai.google.dev/)

---

<div align="center">
Made with ❤️ by <a href="https://github.com/Niainarisoa01">Niainarisoa01</a>
</div>
