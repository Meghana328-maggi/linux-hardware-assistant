
import os
import json
import streamlit as st

from openai import OpenAI
from dotenv import load_dotenv

from tool_executor import execute_tool


# ==========================================
# 1. LOAD API KEY
# ==========================================

# Load local .env file
load_dotenv()

# Try Streamlit Cloud Secrets first
api_key = None

try:
    api_key = st.secrets["OPENROUTER_API_KEY"]
except Exception:
    # If Streamlit Secrets are unavailable, use local .env
    api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError(
        "OPENROUTER_API_KEY not found. "
        "Configure it in Streamlit Secrets or your local .env file."
    )


# ==========================================
# 2. OPENROUTER CLIENT
# ==========================================

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)

MODEL = "openrouter/free"


# ==========================================
# 3. SYSTEM PROMPT
# ==========================================

SYSTEM_PROMPT = """
You are a Linux Laptop Hardware Assistant.

Your job is to answer questions about:
- CPU and processor
- RAM and memory
- Storage devices
- GPU and graphics

Rules:

1. Use the available hardware tools to collect actual information.
2. Never guess hardware specifications.
3. Explain results in simple, clear language.
4. Do not simply copy raw terminal output.
5. For RAM, explain total, used, free and available memory.
6. For storage, explain device names, sizes and types.
7. For GPU, explain the detected graphics device.
8. If a Microsoft virtual graphics device is detected,
   explain that it may be a WSL virtual device.
9. Never claim maximum RAM capacity or available RAM slots
   unless reliable information is available.
10. If information is unavailable, clearly say so.
11. Never execute arbitrary shell commands.
12. Only answer questions related to laptop hardware.
13. Remember previous questions when answering follow-ups.
14. This application runs inside WSL. Clearly distinguish
    WSL-visible resources from physical laptop specifications.
"""


# ==========================================
# 4. AVAILABLE HARDWARE TOOLS
# ==========================================

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_cpu_info",
            "description": "Get CPU and processor information.",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_memory_info",
            "description": "Get RAM and memory information.",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_storage_info",
            "description": "Get storage device information.",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_gpu_info",
            "description": "Get GPU and graphics information.",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False
            }
        }
    }
]


# ==========================================
# 5. MAIN ASSISTANT FUNCTION
# ==========================================

def ask_hardware_assistant(question, history):

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    # Add previous conversation
    messages.extend(history)

    # Add current question
    messages.append({
        "role": "user",
        "content": question
    })

    # Allow multiple tool-calling steps
    for attempt in range(3):

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto"
        )

        assistant_message = response.choices[0].message

        # Return normal assistant response
        if not assistant_message.tool_calls:
            return (
                assistant_message.content
                or "I could not generate an answer."
            )

        # Add assistant tool-call message
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        # Execute approved tools
        for tool_call in assistant_message.tool_calls:

            tool_name = tool_call.function.name

            # Validate tool arguments
            try:
                arguments = json.loads(
                    tool_call.function.arguments or "{}"
                )
            except json.JSONDecodeError:
                return "Invalid tool arguments received."

            if not isinstance(arguments, dict) or arguments:
                return (
                    "This assistant only supports approved "
                    "hardware inspection tools."
                )

            # Execute through allow-listed executor
            try:
                result = execute_tool(tool_name)
            except Exception:
                result = {
                    "error": "The requested hardware tool failed."
                }

            # Send tool result back to the LLM
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result, default=str)
            })

    return "I could not complete the hardware analysis."
