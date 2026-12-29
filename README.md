# YUVA NEX

YUVA NEX is a Streamlit chat assistant powered by a real OpenAI-compatible language model API. It supports free-form questions and keeps the conversation history available as context for follow-up questions.

## Run locally

1. Install Python 3.10 or newer.
2. From this folder, install the dependency:

   ```powershell
   py -m pip install -r requirements.txt
   ```

3. Set your API key in the environment. In PowerShell, for the current terminal:

   ```powershell
   $env:OPENAI_API_KEY = "your_api_key"
   ```

4. Start the app:

   ```powershell
   py -m streamlit run app.py
   ```

Streamlit opens the app in your browser. The key is read on the server and is not included in the interface or conversation.

## Optional configuration

The default model is `gpt-4o-mini`. Configure a different OpenAI-compatible service using:

```powershell
$env:OPENAI_MODEL = "your-model-name"
$env:OPENAI_BASE_URL = "https://your-provider.example/v1"
```

Set these variables before starting Streamlit. Never commit API keys to source control.
