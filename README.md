# Linux Hardware AI Assistant

An AI-powered chatbot that answers natural-language questions about a Linux system's hardware using approved, read-only system inspection tools.

## Features

- Natural-language hardware questions.
- CPU information using `lscpu`.
- RAM information using `free`.
- Storage information using `lsblk`.
- GPU information using `lspci`.
- Structured hardware data extraction.
- LLM-based tool selection and response generation.
- Conversation history and follow-up questions.
- Read-only command execution through a fixed allow-list.
- Clear responses when hardware information is unavailable.

## Technology Stack

- Python
- Streamlit
- OpenRouter API
- OpenAI-compatible Python SDK
- Linux system utilities
- JSON

## Project Architecture

1. **Streamlit Interface:** Accepts user questions and displays responses.
2. **LLM Agent:** Understands questions and selects the appropriate hardware tool.
3. **Hardware Tools:** Collects system information using Linux utilities.
4. **Tool Executor:** Validates and executes only approved hardware functions.
5. **Hardware Parser:** Provides parsing and normalization functionality.
6. **Response Generation:** Converts collected information into understandable answers.

## Safety and Reliability

- Uses a fixed allow-list of hardware tools.
- Does not execute arbitrary shell commands.
- Uses read-only hardware inspection commands.
- Validates tool arguments.
- Handles missing commands and execution timeouts.
- Avoids guessing unavailable hardware specifications.
- Distinguishes WSL-visible resources from physical hardware.

## Installation

Clone or download the project and navigate to its directory.

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file and configure your OpenRouter API key:

```text
OPENROUTER_API_KEY=your_api_key
```

## Run the Application

```bash
python -m streamlit run app.py
```

Open `http://localhost:8501` in your browser.

## Example Questions

- Which processor does my laptop use?
- How much RAM is available?
- What storage devices are detected?
- Is my storage SSD or HDD?
- Which GPU is detected?
- What is the maximum RAM capacity supported by my laptop?

## Environment Limitation

When running inside Windows Subsystem for Linux (WSL), the application may report virtualized hardware information. Physical disk type, maximum RAM capacity, and available memory slots may not be accessible through the Linux environment.

The application reports unavailable information rather than inventing specifications.

## Privacy

Hardware inspection is performed through local Linux commands. The LLM response generation uses the configured OpenRouter API, so relevant questions and collected hardware results are sent to that external service for processing.

## Author

Meghana