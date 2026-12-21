# MarinaGPTv7.0VN,Improvements come from Kirozaku.

<p align="center">
  <b>An Extensible AI Agent Powered by OpenRouter & DeepSeek</b>
</p><p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue">
  <img src="https://img.shields.io/badge/Platform-Android-green">
  <img src="https://img.shields.io/badge/License-MIT-yellow">
  <img src="https://img.shields.io/badge/Status-Active_Development-orange">
</p>---

📖 About

Marina-GPT is a Python-based AI agent designed for intelligent conversations, automated tool selection, web research, and extensible tool generation.

Built with a modular architecture, Marina-GPT supports Android through Termux and other Python-compatible environments.

Compatible with Termux environment

We have localized it from Kirozaku's MarinaGPTv7.0.
✨ Features

Feature| Description
AI Conversation| OpenRouter & DeepSeek integration
Smart Tool Selection| Automatically selects suitable tools
Web Search| Search and retrieve web content
Conversation Memory| Conversation history and summarization
Tool Builder| Generate Python tool drafts
Tool Validation| Validate tools before approval
Tool Registry| Manage approved tools
Tool Runtime| Execute approved tools

---

📦 Installation

1. Install Requirements

Install Python and Git:

pkg update && pkg upgrade -y
pkg install python git -y

2. Download Marina-GPT

git clone https://github.com/KLT3556/MarinaGPTv3.0

Enter the project directory:

cd Marina-GPT

3. Install Dependencies

pip install -r requirements.txt

4. Configure API Key

Get your API key from:

https://openrouter.ai/keys

Run Marina-GPT and enter your API key when prompted.

5. Launch Marina-GPT

python marina.py

---

🧰 Tool System

Marina-GPT includes an extensible tool architecture.

Tool workflow:

User Request
     |
     v
AI Planner
     |
     v
Tool Selection
     |
     v
Tool Validation
     |
     v
Approved Tool Runtime
     |
     v
Result Returned to AI

Tool Commands

Command| Description
"/tool-create"| Generate a tool draft
"/tool-check"| Validate a tool
"/tool-approve"| Approve a tool
"/tool-list"| List registered tools

---

📂 Project Structure

Marina-GPT/
│
├── marina.py
├── agent_tools.py
├── web_tools.py
├── tool_builder.py
├── tool_registry.py
├── tool_runtime.py
├── tool_validator.py
├── requirements.txt
│
└── workspace/
    ├── tool_drafts/
    └── tool_registry.json

---

🔐 Security

- Never publish API keys or credentials.
- Review generated code before approval.
- Do not execute untrusted tools.
- Runtime restrictions are not a complete OS-level sandbox.

---

🚧 Project Status

Active Development

Marina-GPT is continuously evolving. Features and architecture may change between releases.

📄 License

This project is licensed under the MIT License.

See "LICENSE" (LICENSE) for details.

---

<p align="center">
  <b>Marina-GPT</b><br>
  An AI Agent Designed to Expand Its Capabilities.
</p>
