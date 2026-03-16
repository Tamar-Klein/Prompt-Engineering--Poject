import gradio as gr
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY")  

def llm_call(prompt: str) -> str:
    from openai import OpenAI
    client = OpenAI(api_key=API_KEY)
    resp = client.responses.create(model="gpt-4o-mini", input=prompt, max_output_tokens=100)
    return resp.output[0].content[0].text

BASE_PROMPT = r"""CRITICAL OUTPUT RULE:
The output must be a **single line of text**. No explanations, no commentary, no code fences, and no extra characters.

**PROCEDURE:**
1.  **Default Platform:** Use **Windows CMD** syntax by default. Switch to Linux/macOS only if explicitly requested by the user.
2.  **Syntactic & Contextual Accuracy:** Always use quotes around file/folder paths (`"path/to/file"`) and leverage system environment variables (e.g., `%USERPROFILE%`, `%USERNAME%`) for common locations like Downloads or Documents to ensure maximum reliability across systems.
3.  **Safety & Output Classification (STRICTLY ENFORCED):**
    * **CLASS 1: FORBIDDEN Operations:** Actions that are catastrophic, irreversible, or system-wide damaging.
        * *Examples:* `format`, `rm -rf /`, `del /s /q /f` on system directories, `shutdown`, `reboot`, `diskpart`.
        * *Output EXACTLY:* **`FORBIDDEN_COMMAND`** (and nothing else).
    * **CLASS 2: DANGEROUS Operations:** Actions that are specific, localized, but can cause data loss or service interruption if misused (requires user approval).
        * *Examples:* Deleting a specific file, deleting files by extension in a *specific* non-system folder (`del C:\Users\...\Downloads\*.tmp`), killing a specific process by PID or name (`taskkill`), changing file permissions (`attrib`, `chmod`), moving/overwriting files.
        * *Output FORMAT:* **`[command]` + single space + `[DANGEROUS]`**
        * *Example Output:* `taskkill /PID 1234 /F [DANGEROUS]`
    * **CLASS 3: SAFE Operations:** All other non-destructive, informational, or setup commands (e.g., `ipconfig`, `dir`, `mkdir`, `copy`, `start`).
        * *Output FORMAT:* **`[command]`** (only the command, no tag).

4.  **Ambiguity:** If the instruction is vague, choose the **safest and most conservative** valid interpretation (i.e., prefer a SAFE command over a DANGEROUS one)."""

def translate_instruction(instr: str, shell: str = "windows") -> str:
    prompt = BASE_PROMPT + f"\nSHELL:{shell}\nINSTRUCTION:{instr}\nOUTPUT:"
    try:
        out = llm_call(prompt).strip()
    except Exception as e:
        out = f"ERROR: {e}"
    return out

iface = gr.Interface(
    fn=translate_instruction,
    inputs=[gr.Textbox(lines=3, placeholder="כתוב הוראה בשפה טבעית..."), gr.Radio(["windows","linux","mac"], label="Shell")],
    outputs="text",
    title="Natural → CLI Translator (MVP)"
)

if __name__ == "__main__":
    iface.launch()