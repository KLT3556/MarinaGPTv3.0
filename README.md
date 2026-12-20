# MariaGPTv3.0
Marina-GPT v3.0 - Improved model based on Maria GPT (from other archives)
Marina-GPT

An Extensible AI Agent Powered by OpenRouter & DeepSeek

Marina-GPT is a Python-based AI assistant designed to provide intelligent conversations, automated tool selection, web research, and extensible tool creation.

Built with modular architecture, Marina-GPT can run on Android through Termux or other Python-compatible environments.

✨ Features

- AI Conversation – Powered by OpenRouter API and DeepSeek.
- Intelligent Tool Selection – Automatically selects tools based on user requests.
- Web Search – Search the internet and retrieve web content.
- Conversation Memory – Maintains conversation history and long-term summaries.
- Tool Builder – Generate Python tool drafts using AI.
- Tool Validation – Validate generated tools before approval.
- Tool Registry – Manage registered and approved tools.
- Tool Runtime – Execute approved tools through a constrained runtime.
- Modular Architecture – Extend functionality with additional Python modules.
- Android Support – Designed to work with Termux.

🛠️ Requirements

- Python 3.10+
- OpenRouter API key
- Internet connection
- Termux (for Android)

📥 Installation

1. Clone the repository

git clone YOUR_REPOSITORY_URL
cd Marina-GPT

2. Install dependencies

pip install -r requirements.txt

3. Configure API Key

Get an API key from:

https://openrouter.ai/keys

Run Marina-GPT and enter your API key when prompted.

The application stores the key locally in "key.txt".

Never upload "key.txt" or expose your API key publicly.

4. Start Marina-GPT

python marina.py

📱 Android / Termux

Install Termux, then run:

pkg update && pkg upgrade
pkg install python git

Follow the installation steps above.

🧰 Tool System

Marina-GPT includes an extensible tool system:

1. AI analyzes the user's request.
2. Planner selects a suitable approved tool.
3. Runtime validates the tool.
4. Runtime executes the requested function.
5. Results are returned to Marina-GPT.

Tool Commands

Command| Description
"/tool-create"| Create a tool draft
"/tool-check"| Validate a tool draft
"/tool-approve"| Approve a validated tool
"/tool-list"| List registered tools

Generated tools should be reviewed before approval. The runtime's restrictions are not a complete operating-system security sandbox.

📂 Project Structure

Marina-GPT/
├── marina.py
├── agent_tools.py
├── web_tools.py
├── tool_builder.py
├── tool_registry.py
├── tool_runtime.py
├── tool_validator.py
├── requirements.txt
└── workspace/
    ├── tool_drafts/
    └── tool_registry.json

🔐 Security

- Keep API keys private.
- Review generated Python code before approval.
- Do not execute untrusted tools.
- Protect sensitive data and credentials.
- Runtime restrictions do not guarantee complete isolation.

🚧 Project Status

Active Development

Marina-GPT is continuously evolving. Features, architecture, and capabilities may change between versions.

📄 License

Choose and add an open-source license before redistributing this project.

---

Marina-GPT — An AI Agent Designed to Expand Its Capabilities.


MIT License

Copyright (c) 2026 Marina-GPT Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
NOT RECOMMENDED FOR MISUSE, FOR EDUCATIONAL USE ONLY.
