# Scum — Backend

Backend do Scum. Ele recebe mensagens do aplicativo mobile, consulta a Groq, mantém o histórico de conversa e guarda memórias essenciais em SQLite.

## Tecnologias

- Python 3.12
- FastAPI
- Uvicorn
- Groq
- SQLite
- Modelo `openai/gpt-oss-20b`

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
│   ├── test_assistant.py
│   ├── test_config.py
│   ├── test_main.py
│   └── test_memory.py
├── .env.example
├── .gitignore
├── api.py
├── chat.py
├── requirements.txt
└── README.md
```

## Responsabilidade de cada arquivo

| Arquivo | Responsabilidade |
|---|---|
| `api.py` | Ponto de entrada compatível com o comando antigo do Uvicorn. |
| `app/config.py` | Modelo Groq, caminho do banco, limites de contexto e personalidade do Scum. |
| `app/database.py` | Conexão SQLite e criação das tabelas. |
| `app/memory.py` | Extração, gravação, consulta, atualização e esquecimento de memórias. |
| `app/assistant.py` | Comunicação exclusiva com a Groq e geração de respostas. |
| `app/main.py` | Rotas FastAPI e coordenação das partes do backend. |
| `tests/test_assistant.py` | Testes da integração com a Groq, proteção para consultas em tempo real e contexto de personalidade. |
| `tests/test_config.py` | Testes das configurações do modelo e das regras do prompt de sistema. |
| `tests/test_main.py` | Testes das rotas de chat e saúde da API. |
| `tests/test_memory.py` | Testes de extração, seleção, atualização e exclusão de memórias e histórico. |

## Preparação

Ative o ambiente virtual:

```bash
cd ~/sky-companion
source .venv/bin/activate
```

Instale as dependências, se necessário:

```bash
python -m pip install -r requirements.txt
```

Configure a chave da Groq no arquivo `.env`:

```dotenv
GROQ_API_KEY=sua-chave
```

## Iniciar o backend

```bash
cd ~/sky-companion
source .venv/bin/activate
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
| `POST` | `/chat?pergunta=...` | Envia uma mensagem para o Scum usando somente a Groq. |

Exemplo de teste:

```bash
curl http://127.0.0.1:8000/health
```

## Memória essencial

O Scum separa duas formas de informação:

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
cd ~/sky-companion
source .venv/bin/activate
python -m unittest discover -s tests -v
```

Os testes usam um banco temporário e não modificam `memoria.db`.

## Limitações atuais

- O celular ainda depende da rede local para acessar o backend.
- Sem acesso à Groq, o chat retorna uma mensagem curta de indisponibilidade.
- A extração de memória usa regras simples e não entende qualquer frase.
- O backend ainda não possui autenticação ou múltiplos usuários.
- A LLM não funciona diretamente no celular.

## Licença

Este projeto está distribuído sob a licença MIT. Consulte o arquivo [LICENSE](LICENSE) para mais informações.
