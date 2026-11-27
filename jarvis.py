import datetime
import subprocess
import webbrowser
import sys

def falar(texto):
    print("JARVIS:", texto)
    try:
        import pyttsx3
        engine = pyttsx3.init()
        for voice in engine.getProperty("voices"):
            if "portugu" in voice.name.lower() or "brazil" in voice.name.lower():
                engine.setProperty("voice", voice.id)
                break
        engine.say(texto)
        engine.runAndWait()
    except Exception:
        pass

def comando(texto):
    texto = texto.strip().lower()
    if texto == "sair":
        falar("Até logo!")
        return False
    if texto in ("hora", "que horas são"):
        falar(datetime.datetime.now().strftime("Agora são %H horas e %M minutos."))
    elif texto in ("calculadora", "bloco de notas"):
        if sys.platform != "win32":
            falar("Este comando requer Windows.")
        else:
            try:
                subprocess.Popen(["calc.exe" if texto == "calculadora" else "notepad.exe"])
                falar("Abrindo " + texto)
            except OSError:
                falar("Não consegui abrir o programa.")
    elif texto in ("navegador", "github"):
        webbrowser.open("https://github.com" if texto == "github" else "https://www.google.com")
        falar("Abrindo navegador.")
    else:
        falar("Comando não reconhecido. Digite hora, calculadora, bloco de notas, navegador, github ou sair.")
    return True

if __name__ == "__main__":
    falar("JARVIS online. Como posso ajudar?")
    try:
        while comando(input("Você: ")):
            pass
    except (EOFError, KeyboardInterrupt):
        print("\nEncerrado.")
