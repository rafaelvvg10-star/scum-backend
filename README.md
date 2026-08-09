# Sky Companion — Backend Local

Backend local da Sky Companion. Ele recebe mensagens do aplicativo mobile, consulta o modelo local Ollama, mantém o histórico de conversa e guarda memórias essenciais em SQLite.

## Tecnologias

- Python 3.12
- FastAPI
- Uvicorn
- Ollama
- SQLite
- Modelo `llama3.2:1b`

## Estrutura

```text
sky-companion/
├── app/
│   ├── __init__.py
│   ├── assistant.py
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   └── memory.py
├── tests/
│   └── test_memory.py
├── api.py
├── chat.py
├── memoria.db
├── requirements.txt
└── README.md
```

## Responsabilidade de cada arquivo

| Arquivo | Responsabilidade |
|---|---|
| `api.py` | Ponto de entrada compatível com o comando antigo do Uvicorn. |
| `app/config.py` | Modelo, caminho do banco, limite do histórico e personalidade da Sky. |
| `app/database.py` | Conexão SQLite e criação das tabelas. |
| `app/memory.py` | Extração, gravação, consulta, atualização e esquecimento de memórias. |
| `app/assistant.py` | Comunicação com o Ollama e geração de respostas. |
| `app/main.py` | Rotas FastAPI e coordenação das partes do backend. |
| `tests/test_memory.py` | Testes automatizados da memória. |

## Preparação

Ative o ambiente virtual:

```bash
cd /home/w/sky-companion
source venv/bin/activate
```

Instale as dependências, se necessário:

```bash
python -m pip install -r requirements.txt
```

O Ollama também precisa estar instalado no computador e o modelo precisa existir:

```bash
ollama list
```

O projeto usa:

```text
llama3.2:1b
```

## Iniciar o backend

```bash
cd /home/w/sky-companion
source venv/bin/activate
python -m uvicorn api:app --host 0.0.0.0 --port 8000
```

O servidor ficará disponível em:

```text
http://127.0.0.1:8000
```

Para o celular na mesma rede Wi‑Fi, o aplicativo usa o IP local do computador, por exemplo:

```text
http://10.0.0.105:8000
```

Esse IP pode mudar após reiniciar o roteador ou o computador.

## Rotas da API

| Método | Rota | Função |
|---|---|---|
| `GET` | `/health` | Confirma que a API está ativa. |
| `GET` | `/memorias` | Lista as memórias essenciais. |
| `DELETE` | `/memorias/{chave}` | Apaga uma memória específica. |
| `POST` | `/chat?pergunta=...` | Envia uma mensagem para a Sky. |

Exemplo de teste:

```bash
curl http://127.0.0.1:8000/health
```

## Memória essencial

A Sky separa duas formas de informação:

- **Histórico recente:** últimas conversas, usadas para manter continuidade.
- **Memórias essenciais:** fatos importantes guardados no banco.

Exemplos de memórias reconhecidas:

```text
Meu nome é Kunh.
Meu planeta imaginário favorito se chama Lumina.
Eu gosto de programação.
Estou cursando Sistemas de Informação.
Meu objetivo é me tornar um desenvolvedor melhor.
```

Comandos de memória:

```text
O que você sabe sobre mim?
Esqueça meu planeta favorito.
Esqueça tudo sobre mim.
```

Dados sensíveis, como senha, token, CPF, cartão, CVV e PIN, não devem ser guardados.

## Executar os testes

```bash
cd /home/w/sky-companion
source venv/bin/activate
python -m unittest discover -s tests -v
```

Os testes usam um banco temporário e não modificam `memoria.db`.

## Limitações atuais

- O modelo executa no PC; o celular ainda depende da rede local.
- O modelo `llama3.2:1b` é pequeno e pode gerar respostas confusas.
- A extração de memória usa regras simples e não entende qualquer frase.
- O backend ainda não possui autenticação ou múltiplos usuários.
- A LLM ainda não funciona diretamente no celular.
