# JARVIS v0.2
Assistente Python para Windows com interface Tkinter, comandos locais, síntese de voz, reconhecimento de voz em português e IA opcional.

## Instalação
Use Python 3.10 ou superior. No terminal PowerShell, dentro da pasta do projeto:
```powershell
python -m pip install -r requirements.txt
python jarvis_gui.py
```
Se PyAudio não instalar, a interface ainda funciona: instale openai, pyttsx3 e SpeechRecognition separadamente. O microfone requer PyAudio e permissão de áudio.

## IA
Configure OPENAI_API_KEY como variável de ambiente local. Nunca publique sua chave. JARVIS_MODEL permite escolher um modelo disponível na conta (padrão gpt-4.1-mini). A API tem cobrança separada. Sem chave, comandos locais continuam funcionando.

## Privacidade
O botão Microfone envia áudio ao serviço de reconhecimento Google; textos não reconhecidos como comandos locais são enviados à API OpenAI quando configurada. Não envie dados sigilosos sem autorização. O aplicativo não executa comandos arbitrários gerados pela IA.

## Comandos
hora, calculadora, bloco de notas, navegador, github. A versão de terminal anterior permanece em jarvis.py.

## Estado
Interface e integrações implementadas; instalação, áudio e chamadas externas precisam de teste no computador do usuário.
