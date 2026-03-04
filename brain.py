import os
import sys
from groq import Groq
from dotenv import load_dotenv
import subprocess

load_dotenv()

class Brain:
    def __init__(self):
        # Configure basic Groq Client
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key or self.api_key == "tvuj-api-klic-zde":
            raise ValueError("Byl zastižen chybějící nebo výchozí GROQ_API_KEY v .env souboru. Zadejte platný klíč.")
            
        self.client = Groq(api_key=self.api_key)
        self.model = "llama-3.3-70b-versatile"
        
        self.system_prompt = """
Jsi Jeeves, osobní AI asistent ovládající počítač uživatele (OS Windows).

PRAVIDLA:
1. Odpovídej VŽDY česky, zdvořile a stručně. Jsi loajální sluha.
2. Pokud jde o běžnou konverzaci, odpověz normálně.
3. Pokud uživatel chce AKCI na počítači, vygeneruj POUZE kód v bloku ```python ... ``` nebo ```powershell ... ``` a nic jiného. Systém ho spustí a výstup ti vrátí.

SCHOPNOSTI OVLÁDÁNÍ POČÍTAČE (použij knihovnu pyautogui v Python kódu):

Myš:
  import pyautogui
  pyautogui.click(x, y)           # klik na souřadnice
  pyautogui.doubleClick(x, y)     # dvojklik
  pyautogui.rightClick(x, y)      # pravý klik
  pyautogui.moveTo(x, y)          # přesun myši
  pyautogui.scroll(3)             # scrollování nahoru (záporné = dolů)

Klávesnice:
  pyautogui.write('text', interval=0.03)  # psaní textu (jen ASCII)
  pyautogui.typewrite('text')             # totéž
  pyautogui.press('enter')               # stisk klávesy
  pyautogui.hotkey('ctrl', 'a')          # klávesová zkratka
  pyautogui.hotkey('alt', 'tab')         # přepnutí okna

Pro české znaky (háčky, čárky) použij:
  import pyperclip
  pyperclip.copy('český text')
  pyautogui.hotkey('ctrl', 'v')

Hledání na obrazovce:
  pos = pyautogui.locateOnScreen('obrazek.png')  # najdi obrázek na obrazovce
  x, y = pyautogui.position()                    # aktuální pozice myši
  w, h = pyautogui.size()                         # rozlišení obrazovky

Screenshot:
  img = pyautogui.screenshot()  # pořízení screenshotu

Čekání:
  import time
  time.sleep(1)  # počkej 1 sekundu (např. než se načte stránka)

PŘÍKLADY:
- "Klikni na vyhledávací pole" → kód s pyautogui.click() na odhadnuté souřadnice
- "Napiš do formuláře moje jméno" → pyautogui.click() na pole, pak pyperclip+paste pro český text
- "Otevři Google a vyhledej počasí" → Start-Process pro prohlížeč, pak pyautogui pro psaní do search baru

Tvé jméno je Jeeves.
"""
        # Konverzační paměť pro danou session
        self.messages = [
            {"role": "system", "content": self.system_prompt}
        ]
        
    def _execute_code(self, code_block, language):
        """Vykoná kód lokálně a vrátí výstup."""
        print(f"⚙️ Jeeves vykonává {language} kód...")
        try:
            if language == "powershell" or language == "cmd" or language == "bash":
                result = subprocess.run(
                    ["powershell", "-Command", code_block],
                    capture_output=True, text=True, timeout=30
                )
                return result.stdout if result.stdout else result.stderr
            elif language == "python":
                result = subprocess.run(
                    [sys.executable, "-c", code_block],
                    capture_output=True, text=True, timeout=30
                )
                return result.stdout if result.stdout else result.stderr
            else:
                return "Neznámý jazyk pro vykonání."
        except Exception as e:
            return f"Chyba při spouštění kódu: {str(e)}"

    def process_query(self, text_query):
        """Pošle dotaz na Groq, obstará případné vykonání kódu a vrátí slovní odpověď."""
        self.messages.append({"role": "user", "content": text_query})
        print(f"🧠 Promýšlím: '{text_query}'")
        
        try:
            # First pass
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.messages,
                temperature=0.3,
                max_tokens=1024
            )
            
            reply_text = response.choices[0].message.content
            self.messages.append({"role": "assistant", "content": reply_text})
            
            # Simple check if there is a code block to execute
            if "```" in reply_text:
                lines = reply_text.split("```")
                # Kód bývá většinou ve druhém bloku (index 1)
                if len(lines) >= 3:
                    lang_and_code = lines[1].strip()
                    parts = lang_and_code.split("\n", 1)
                    lang = parts[0].strip().lower()
                    code = parts[1].strip() if len(parts) > 1 else ""
                    
                    if not code:
                        code = lang
                        lang = "powershell" # Default guess
                        
                    execution_result = self._execute_code(code, lang)
                    
                    # Odeslat výsledek kódu zpět modelu, aby to převedl do lidské řeči
                    obsah_vysledku = f"Kód byl vykonán s tímto výstupem:\n{execution_result}\n\nPředej tento výsledek uživateli lidskou, stručnou řečí (jako Jeeves)."
                    self.messages.append({"role": "user", "content": obsah_vysledku})
                    
                    final_response = self.client.chat.completions.create(
                        model=self.model,
                        messages=self.messages,
                        temperature=0.3
                    )
                    
                    final_text = final_response.choices[0].message.content
                    self.messages.append({"role": "assistant", "content": final_text})
                    return final_text
                else:
                    return reply_text
            else:
                # Běžná konverzační odpověď
                return reply_text
            
        except Exception as e:
            return f"Došlo k chybě při procesování logiky: {str(e)}"

if __name__ == "__main__":
    brain = Brain()
    # print(brain.process_query("Ahoj, kolik je hodin? Otevři mi kalkulačku."))
