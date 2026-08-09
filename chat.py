import ollama
import sqlite3

# Conecta no banco de memória
conn = sqlite3.connect("memoria.db")
cursor = conn.cursor()

# Pergunta do usuário
pergunta = input("Você: ")

# Pergunta pro modelo
resposta = ollama.chat(
    model="llama3.2:1b",
    messages=[
        {"role": "user", "content": pergunta}
    ]
)

texto_resposta = resposta["message"]["content"]
print("Sky:", texto_resposta)

# Salva no banco de memória
cursor.execute(
    "INSERT INTO conversas (pergunta, resposta) VALUES (?, ?)",
    (pergunta, texto_resposta)
)
conn.commit()
conn.close()
