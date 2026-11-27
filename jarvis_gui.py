import tkinter as tk
import threading
import queue
import os
import datetime
import subprocess
import sys
import webbrowser
import math

BG = "#061321"
CYAN = "#63dcff"
events = queue.Queue()
jobs = queue.Queue()

def responder(text):
    cmd = text.lower().strip().removeprefix("jarvis").strip(" ,:")
    if cmd in ("hora", "que horas são"):
        return datetime.datetime.now().strftime("Agora são %H:%M.")
    if cmd in ("calculadora", "bloco de notas"):
        if sys.platform != "win32":
            return "Este comando requer Windows."
        subprocess.Popen(["calc.exe" if cmd == "calculadora" else "notepad.exe"])
        return "Abrindo " + cmd
    if cmd in ("github", "navegador"):
        webbrowser.open("https://github.com" if cmd == "github" else "https://www.google.com")
        return "Abrindo navegador."
    if not os.getenv("OPENAI_API_KEY"):
        return "IA não configurada. Defina OPENAI_API_KEY no ambiente."
    from openai import OpenAI
    result = OpenAI(timeout=30).responses.create(
        model=os.getenv("JARVIS_MODEL", "gpt-4.1-mini"),
        instructions="Você é JARVIS, assistente em português brasileiro de planejamento industrial. Não invente dados. Não afirme executar ações que não executou.",
        input=text,
        store=False)
    return result.output_text or "Sem resposta textual."

def worker():
    engine = None
    while True:
        kind, value, voice = jobs.get()
        try:
            if kind == "mic":
                import speech_recognition as sr
                recognizer = sr.Recognizer()
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = recognizer.listen(source, timeout=6, phrase_time_limit=15)
                value = recognizer.recognize_google(audio, language="pt-BR")
                events.put(("user", value))
            reply = responder(value)
            events.put(("reply", reply))
            if voice:
                try:
                    import pyttsx3
                    if engine is None:
                        engine = pyttsx3.init()
                        for v in engine.getProperty("voices"):
                            if "portugu" in v.name.lower() or "brazil" in v.name.lower():
                                engine.setProperty("voice", v.id)
                                break
                    engine.say(reply)
                    engine.runAndWait()
                except Exception:
                    events.put(("reply", "Áudio indisponível; resposta exibida em texto."))
        except Exception as e:
            events.put(("reply", "Não foi possível concluir. Verifique microfone, conexão e configuração da IA. (" + type(e).__name__ + ")"))
        finally:
            events.put(("ready", ""))

def main():
    root = tk.Tk()
    root.title("JARVIS v0.2")
    root.geometry("800x720")
    root.minsize(480, 600)
    root.configure(bg=BG)
    tk.Label(root, text="J.A.R.V.I.S.", font=("Segoe UI", 28, "bold"), fg=CYAN, bg=BG).pack(pady=10)
    status = tk.StringVar(value="ONLINE | IA " + ("CONFIGURADA" if os.getenv("OPENAI_API_KEY") else "LOCAL"))
    tk.Label(root, textvariable=status, fg=CYAN, bg=BG).pack()
    canvas = tk.Canvas(root, width=260, height=210, bg=BG, highlightthickness=0)
    canvas.pack()
    for r in (35, 48, 68, 88):
        canvas.create_oval(130-r, 105-r, 130+r, 105+r, outline=CYAN, width=2 if r==48 else 1)
    for i in range(40):
        a = i*math.pi/20
        canvas.create_line(130+75*math.cos(a),105+75*math.sin(a),130+81*math.cos(a),105+81*math.sin(a),fill=CYAN)
    canvas.create_text(130,105,text="AI",fill=CYAN,font=("Segoe UI",24,"bold"))
    log = tk.Text(root, bg="#0b2234", fg="#d8f6ff", wrap="word", height=10, state="disabled")
    log.pack(fill="both", expand=True, padx=20,pady=8)
    def append(who, value):
        log.configure(state="normal")
        log.insert("end", who + ": " + value + "\n\n")
        log.see("end")
        log.configure(state="disabled")
    entry = tk.Entry(root, bg="#163448", fg="white", insertbackground="white", font=("Segoe UI",14))
    entry.pack(fill="x",padx=20,pady=8)
    voice = tk.BooleanVar(value=True)
    tk.Checkbutton(root,text="Responder por voz",variable=voice,bg=BG,fg=CYAN,selectcolor="#163448",activebackground=BG,activeforeground=CYAN).pack()
    bar = tk.Frame(root,bg=BG)
    bar.pack(pady=12)
    busy = False
    def send(kind="text"):
        nonlocal busy
        if busy:
            return
        value = entry.get().strip()
        if kind=="text":
            if not value:
                return
            entry.delete(0,"end")
            append("Você",value)
        busy = True
        status.set("OUVINDO..." if kind=="mic" else "PROCESSANDO...")
        jobs.put((kind,value,voice.get()))
    tk.Button(bar,text="ENVIAR",command=send,bg="#144a62",fg="white",width=14).pack(side="left",padx=6)
    tk.Button(bar,text="MICROFONE",command=lambda:send("mic"),bg="#144a62",fg="white",width=14).pack(side="left",padx=6)
    entry.bind("<Return>",lambda e:send())
    def poll():
        nonlocal busy
        while True:
            try:
                kind,value = events.get_nowait()
            except queue.Empty:
                break
            if kind=="ready":
                busy=False
                status.set("ONLINE")
            else:
                append("Você" if kind=="user" else "JARVIS",value)
        root.after(100,poll)
    threading.Thread(target=worker,daemon=True).start()
    append("JARVIS","Online. Digite um comando ou clique no microfone.")
    poll()
    root.mainloop()

if __name__ == "__main__":
    main()
