# Offline AI Assistant

A locally hosted AI assistant powered by **Ollama**, **Flask**, and open-weight language models.

## Features

- Local AI conversations
- Persistent chat history using SQLite
- Multiple conversations
- Private conversations stored on your device
- No paid API required

## Requirements

- Windows, Linux, or macOS
- Python 3.10+
- Ollama
- A compatible local language model
- Recommended: 8 GB RAM or more

## Installation

1. Clone this repository:

   ```bash
   git clone YOUR_REPOSITORY_URL
   cd OfflineAI
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Install Ollama from https://ollama.com/

4. Download a compatible model:

   ```bash
   ollama pull qwen2.5:1.5b
   ```

5. Start the application:

   ```bash
   python app.py
   ```

6. Open your browser:

   http://127.0.0.1:5000/

## Important: Local Execution Only

**This project is designed to run locally on your computer. It is not a hosted online AI service.**

The application communicates with Ollama running on your local machine through `localhost:11434`.

Simply deploying this project to platforms such as Vercel, Netlify, or Render will not make the AI work because:

- The Ollama service must be running.
- The language model must be downloaded locally.
- The application requires access to the local Ollama API.

To make this project accessible online, additional infrastructure and deployment changes would be required.

## Privacy

Conversations are stored locally in an SQLite database (`assistant.db`). The database and downloaded AI models are not included in this repository.

## Technology Stack

- Python
- Flask
- Ollama
- SQLite
- HTML
- CSS
- JavaScript

## License

Add your preferred open-source license before distributing this project.
