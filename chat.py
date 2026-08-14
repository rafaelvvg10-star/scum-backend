import sqlite3

from app.assistant import gerar_resposta

# Conecta no banco de memória
conn = sqlite3.connect("memoria.db")
cursor = conn.cursor()

# Pergunta do usuário
pergunta = input("Você: ")

# Pergunta para a Groq
texto_resposta, _, _ = gerar_resposta(pergunta, [], [])
print("Scum:", texto_resposta)

# Salva no banco de memória
cursor.execute(
    "INSERT INTO conversas (pergunta, resposta) VALUES (?, ?)",
    (pergunta, texto_resposta)
)
conn.commit()
conn.close()
