# Drafter

Drafter is a writing assistant agent that helps you create, update, and save documents interactively. It uses LangGraph and OpenAI to guide you through drafting content and saving it to a file.

### LangGraph flow

The agent is built as a small graph: the **agent** node talks to you and the LLM, then always passes to the **tools** node (which runs `update` or `save`). After tools run, a conditional edge checks whether `save` was used; if not, the graph loops back to the agent for another turn, and if yes, it goes to **END**.

```mermaid
flowchart TD
    START([START]) --> Agent
    Agent["**Agent**<br/>Prompt user, call LLM,<br/>may request tools"]
    Agent --> Tools["**Tools**<br/>update | save"]
    Tools --> Decision{save used?}
    Decision -->|No| Agent
    Decision -->|Yes| END([END])
```

## Prerequisites

- **Python 3.10+**
- An **OpenAI API key** ([create one here](https://platform.openai.com/api-keys))

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/Drafter.git
cd Drafter
```

### 2. Create and activate a virtual environment (venv)

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your prompt when the environment is active.

### 3. Create a `.env` file and add your secrets

In the project root (same folder as `Drafter.py`), create a file named `.env` with the following content:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

Replace `your_openai_api_key_here` with your actual OpenAI API key. The app loads this file at startup and uses it for the chat model.

**Required secret:**

| Variable         | Description |
|------------------|-------------|
| `OPENAI_API_KEY` | Your OpenAI API key. Used by the agent to call GPT-4. |

Do not commit `.env` or share your API key; it is already listed in `.gitignore`.

### 4. Install requirements

With your venv activated:

```bash
pip install -r requirements.txt
```

### 5. Run the agent

```bash
python Drafter.py
```

---

## How to use the agent

1. **Start** – Run `python Drafter.py`. You’ll see the Drafter welcome message.

2. **Interact** – When prompted with *"What would you like to do with the document?"*, you can:
   - **Create or edit content** – Describe what you want (e.g. “Write a short thank-you email” or “Change the second paragraph to …”). The agent will use the **update** tool to set the document content.
   - **Save and finish** – Say you want to save (e.g. “Save this as thank_you.txt”). The agent will use the **save** tool to write the current content to a `.txt` file and then exit.

3. **Flow** – You can go back and forth: ask for edits, then when you’re happy, ask to save. The agent shows the current document state and any tool results (e.g. “Document content updated”, “Document content saved to …”).

4. **End** – After the agent saves to a file, the run ends and you’ll see the “DRAFTER AGENT ENDED” message.

**Example session:**

- You: “Write a short shopping list for breakfast.”
- Drafter: updates the document and shows the content.
- You: “Add eggs and milk at the top.”
- Drafter: updates again and shows the new content.
- You: “Save this as breakfast_list.txt.”
- Drafter: saves to `breakfast_list.txt` and exits.
