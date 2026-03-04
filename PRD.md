# Product Requirements Document (PRD): Jeeves

## 1. Úvod a vize (Executive Summary)
**Jeeves** je osobní AI asistent (chatbot) s možností hlasového ovládání a schopností volně vykonávat akce přímo na počítači uživatele. Aplikace je strategicky navržena s maximálním důrazem na **minimální hardwarové nároky** (ideální pro slabší počítače) a **nulové nebo velmi nízké provozní náklady** (využití osvědčených bezplatných rozhraní a open-source řešení).

## 2. Cíle projektu
*   Vytvořit svižného hlasového asistenta pro OS Windows.
*   Umožnit plynulou, rychlou a přirozenou konverzaci v českém jazyce.
*   Zajistit, aby asistent dokázal reálně plnit úkoly na počítači (spouštění programů, manipulace se soubory, automatizace, vyhledávání na internetu).
*   Minimalizovat lokální výpočetní zátěž – veškerá těžká AI logika poběží v cloudu, lokálně se budou pouze zprostředkovávat vstupy/výstupy a vykonávat základní příkazy.

## 3. Architektura a technologický stack
Řešení je rozděleno do tří hlavních logických bloků (smyslů a nástrojů asistenta):

### 3.1. Uši: Přepis hlasu na text (Speech-to-Text / STT)
*   **Technologie:** Groq Whisper API
*   **Proč:** Groq nabízí spouštění modelu Whisper (od OpenAI) na svých specializovaných LPU (Language Processing Unit) čipech. Přepis je díky tomu prakticky okamžitý a netrpí latencí. Navíc se vejde do bezplatného API plánu (Free Tier).

### 3.2. Mozek a ruce: Zpracování a ovládání PC (LLM & Execution)
*   **Technologie:** Groq API (Llama 3) + Open Interpreter
*   **Proč:** Model Llama 3 (přes Groq) poskytne asistentovi bleskovou logiku a schopnost porozumět složitým instrukcím v češtině. **Open Interpreter** následně tyto záměry převede do reality – umí přímo lokálně psát a spouštět kód (Python, PowerShell atd.). Asistent tak získá „ruce“ pro reálnou manipulaci se systémem bez nutnosti hardcodovat každou jednotlivou funkci.

### 3.3. Ústa: Čtení odpovědí (Text-to-Speech / TTS)
*   **Technologie:** Edge TTS (Open-source knihovna v Pythonu)
*   **Proč:** Tato knihovna skrytě využívá vysoce kvalitní cloudové hlasy z Microsoft Edge. Tím zcela obchází nutnost lokálního zpracování zvuku a nevyžaduje přitom placené klíče (např. k ElevenLabs či OpenAI). Nabízí velmi přirozenou češtinu – preferované hlasy: "cs-CZ-AntoninNeural" nebo "cs-CZ-VlastaNeural".

## 4. Funkční požadavky (Core Features MVP)
1.  **Záznam zvuku (Audio Input):** Aplikace zachytí mluvené slovo z mikrofonu uživatele.
2.  **Rychlý přepis (Transcription):** Přesměrování audia do Groq Whisper API a obdržení zpětného textového znění.
3.  **Porozumění (Intent Parsing):** Odeslání textu LLM modelu (Llama 3 přes Groq) s vhodným systémovým promptem. Propojení s backendem Open Interpreteru.
4.  **Vykonání příkazů (Local Execution):** Pokud uživatel požaduje akci v systému, Open Interpreter ji vykoná na lokálním počítači a vrátí výsledek (např. obsah souboru, varování o chybě atd.).
5.  **Hlasová syntéza (Audio Output):** Jakákoli textová odpověď od Llama 3, ať už konverzační nebo reportující výsledek úkolu, je okamžitě odeslána do Edge TTS a přečtena uživateli s vybraným českým hlasem.

## 6. Nefunkční požadavky (Non-Functional Requirements)
*   **Nízká latence:** Cílem je "End-to-End" zpoždění (od konce uživatelova pokynu po první přečtené slovo asistenta) pod hranicí 3 sekund. K tomu dopomůže právě rychlost platformy Groq.
*   **Běh bez GPU:** Aplikace musí 100% fungovat na strojích bez výkonné grafické karty (vystačí si i se starším CPU a běžnou RAM, např. 8 GB).
*   **Bezpečnost:** Open Interpreter bude pracovat s vědomím uživatele. Bezpečnostní mechanismy mohou pro začátek zahrnovat terminálové schvalování destruktivních příkazů.

## 7. Návrh první verze (MVP - Minimum Viable Product)
*   Základní uživatelské rozhraní v konzoli (CLI) s funkcí **Push-to-Talk** (např. uživatel stiskne klávesu mezerník/enter, nahraje požadavek a ten se odešle). Tím se v první fázi ušetří zdroje potřebné k neustálému "probouzecímu" naslouchání (tzv. Wake-word).
*   Centralizovaný Python skript (např. `main.py`), propojující Groq STT, Llama-3, Open Interpreter a Edge TTS.

## 8. Plán do budoucna (V2 & Out of Scope pro V1)
*   **Detekce Wake-word („Hej Jeevesi“):** Pro plynulé hands-free používání (bude vyžadovat otestování odlehčených knihoven typu Porcupine nebo lokální instance lehké STT neuronové sítě, aby nedošlo k zatížení PC).
*   **Grafické rozhraní (GUI) a animace:** Minimalistické widget okénko na ploše nebo v System Tray, kde uživatel uvidí přepis hovoru a logy provedených akcí.
*   **Dlouhodobá paměť (Memory):** Lokální ukládání informací o uživateli nebo kontextech minulých prací (např. s využitím Mem0 nebo ChromaDB/SQLite).
