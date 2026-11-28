# AI Writing Assistant

A Streamlit app with four writing tools powered by Google's official Gemini Python SDK. Each tool uses its own prompt template, validates its inputs, and returns readable Markdown.

## Features

- Blog writing: creates a title, introduction, descriptive sections, detailed content, and conclusion for a selected audience, tone, and approximate length.
- Professional email drafting: prepares a subject, greeting, email body, and closing from the recipient, purpose, details, and tone.
- Code explanation: explains code at beginner, intermediate, or advanced level, including structure, important names, determinable output, and possible improvements. Submitted code is treated as text and is never executed.
- Social media post generation: adapts one post to LinkedIn, Instagram, or X, with optional hashtags.
- Temperature control from 0.0 to 2.0 and an editable Gemini model field seeded from GEMINI_MODEL.
- Friendly errors for missing or invalid credentials, quota and rate limits, network failures, unavailable models, and other Gemini API errors.
- Copy-friendly Markdown source for each generated result.

The prompts ask Gemini to avoid making up facts and to mark uncertainty when user-provided information is incomplete. Model output can still be inaccurate, so review it before use.

## Technology stack

- Python 3.10 or later
- Streamlit
- Google's official google-genai Python SDK and Gemini Interactions API
- python-dotenv
- pytest

## Folder structure

    AI Writing Assistant/
    ├── app.py
    ├── config.py
    ├── validation.py
    ├── requirements.txt
    ├── .env
    ├── .env.example
    ├── .gitignore
    ├── README.md
    ├── prompts/
    │   ├── __init__.py
    │   └── templates.py
    ├── services/
    │   ├── __init__.py
    │   └── gemini_service.py
    └── tests/
        ├── __init__.py
        ├── test_gemini_service.py
        ├── test_prompts.py
        └── test_validation.py

## Install on Windows

Open PowerShell in the project folder, then create and activate a virtual environment:

    py -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    pip install -r requirements.txt

If PowerShell blocks activation, run this once in the current terminal and activate again:

    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
    .\.venv\Scripts\Activate.ps1

## Configure your Gemini API key

Create a Gemini API key in Google AI Studio at https://aistudio.google.com/apikey. Set these values in .env:

    GEMINI_API_KEY=your_real_gemini_api_key
    GEMINI_MODEL=gemini-3.8-flash

The app reads GEMINI_API_KEY and GEMINI_MODEL. It does not use previous OPENAI_API_KEY or OPENAI_MODEL entries in .env. Keep the Gemini key private. .env is listed in .gitignore, and the app never renders or logs the key.

The app uses the Gemini Interactions API through Google's official Python SDK. The API requires a temperature above 0.0 through 2.0. The slider remains 0.0 to 2.0; a selection of 0.0 is sent as 0.01, with an in-app notice.

## Run the application

From the project directory with the virtual environment active:

    streamlit run app.py

Streamlit opens the app in your browser. If the Gemini API key is missing, the interface still loads and displays a setup message when you request a draft.

## Run the tests

    pytest

The automated tests use local mocks and do not make API calls.

## Example usage

### Blog writing

Choose Blog Writing, enter a topic such as balcony herb gardens, an audience such as first-time apartment gardeners, a tone, and a word count, then select Generate blog.

### Professional email drafting

Choose Professional Email Drafting, enter the recipient, a purpose such as requesting a project status update, the details to include, and a tone, then select Draft email.

### Code explanation

Choose Code Explanation, select or enter the language, paste code such as print("Hello, world!"), and choose an explanation level. Select Explain code. The app sends code to Gemini as text; it never runs the code.

### Social media post generation

Choose Social Media Post Generation, describe the topic, select LinkedIn, Instagram, or X, choose a tone, decide whether to include hashtags, then select Generate post.

## Limitations

- A working Gemini API key, account quota, network access, and model permission are required to generate content.
- API usage may incur charges according to the account's pricing and model.
- The selected Gemini model must be available to the configured API key.
- The blog word count is an approximate instruction to the model, not a strict guarantee.
- Generated text may be incomplete or incorrect; check consequential claims before relying on them.
- This app sends submitted writing prompts to Google's Gemini API. Do not submit confidential material unless you are permitted to share it under your organization's policies.

## References

- Gemini API setup: https://ai.google.dev/gemini-api/docs/get-started
- Gemini Interactions API: https://ai.google.dev/gemini-api/docs/interactions
- Google Gen AI Python SDK: https://googleapis.github.io/python-genai/
