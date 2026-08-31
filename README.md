# Scum — Backend

Backend do Scum. Ele recebe mensagens do aplicativo mobile, consulta a Groq, mantém o histórico de conversa e guarda memórias essenciais em SQLite local ou Turso.

## Tecnologias

- Python 3.12
- FastAPI
- Uvicorn
- Groq
- SQLite
- Turso Serverless
- Modelo `openai/gpt-oss-20b`

## Estrutura

```text
sky-companion/
├── app/
│   ├── __init__.py
│   ├── assistant.py
│   ├── auth.py
│   ├── config.py
│   ├── database.py
│   ├── episodic_memory.py
│   ├── migrations.py
│   ├── main.py
│   └── memory.py
├── tests/
│   ├── test_assistant.py
│   ├── test_auth.py
│   ├── test_config.py
│   ├── test_database.py
│   ├── test_episodic_memory.py
│   ├── test_isolation.py
│   ├── test_main.py
│   ├── test_memory.py
│   └── test_migrations.py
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
| `app/config.py` | Ambientes, banco, autenticação, modelo Groq, limites de contexto e personalidade do Scum. |
| `app/auth.py` | Autenticação Bearer e identidade estável do dono dos dados. |
| `app/database.py` | Adaptador de conexão SQLite/Turso e criação das tabelas. |
| `app/episodic_memory.py` | Criação, associação, ranking e contexto da memória episódica. |
| `app/migrations.py` | Detecção, criação e migração transacional do schema isolado por dono. |
| `app/memory.py` | Extração, gravação, consulta, atualização e esquecimento de memórias. |
| `app/assistant.py` | Comunicação exclusiva com a Groq e geração de respostas. |
| `app/main.py` | Rotas FastAPI e coordenação das partes do backend. |
| `tests/test_assistant.py` | Testes da integração com a Groq, proteção para consultas em tempo real e contexto de personalidade. |
| `tests/test_auth.py` | Testes da autenticação e da identidade estável. |
| `tests/test_config.py` | Testes das configurações do modelo e das regras do prompt de sistema. |
| `tests/test_database.py` | Testes locais do adaptador SQLite/Turso e das transações. |
| `tests/test_episodic_memory.py` | Testes determinísticos da memória episódica e sua recuperação. |
| `tests/test_main.py` | Testes das rotas de chat e saúde da API. |
| `tests/test_memory.py` | Testes de extração, seleção, atualização e exclusão de memórias e histórico. |
| `tests/test_isolation.py` | Testes de isolamento de memórias, histórico e configurações por dono. |
| `tests/test_migrations.py` | Testes da criação, migração, idempotência e rollback do schema. |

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

Configure o ambiente local no arquivo `.env`:

```dotenv
SCUM_ENV=development
GROQ_API_KEY=sua-chave
SCUM_OWNER_ID=local
```

Em `development` e `test`, SQLite é usado quando as duas credenciais Turso estão vazias. Para usar Turso, configure juntas `TURSO_DATABASE_URL` e `TURSO_AUTH_TOKEN`, além de `SCUM_API_TOKEN`. Em `production`, essas três variáveis e `SCUM_OWNER_ID` são obrigatórias; configuração incompleta interrompe a inicialização e nunca recua para SQLite. `SCUM_OWNER_ID` identifica o dono dos dados e é independente do token Bearer.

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
| `GET` | `/memorias` | Lista as memórias essenciais; exige Bearer quando configurado. |
| `DELETE` | `/memorias/{chave}` | Apaga uma memória específica; exige Bearer quando configurado. |
| `POST` | `/chat?pergunta=...` | Envia uma mensagem para o Scum; exige Bearer quando configurado. |

Exemplo de teste:

```bash
curl http://127.0.0.1:8000/health
```

Em ambientes autenticados, envie `Authorization: Bearer <SCUM_API_TOKEN>`. Saúde, documentação e OpenAPI permanecem públicos. Somente o servidor define a identidade; query, body e headers do cliente não aceitam `owner_id`. Memórias, conversas e configurações são isoladas por essa identidade. Na primeira inicialização, dados do schema antigo são atribuídos ao `SCUM_OWNER_ID` configurado.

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

## Memória episódica associativa

Episódios são acontecimentos separados das memórias essenciais e do histórico recente. O backend extrai associações simples de pessoas e assuntos, deduplica o conteúdo e recupera no máximo três episódios por relevância, importância e recência, dentro de um orçamento próprio. Um episódio disponível não precisa ser mencionado: sem correspondência suficiente, nenhum bloco episódico é enviado ao modelo.

## Executar os testes

```bash
cd ~/sky-companion
source .venv/bin/activate
python -m unittest discover -s tests -v
```

Os testes usam um banco temporário e não modificam `memoria.db`.

## Implantação HTTPS

O backend inclui um `Dockerfile` para Python 3.12, executado por usuário sem privilégios e sem depender de armazenamento persistente. O processo escuta em `0.0.0.0` e usa a variável `PORT`. `.dockerignore` exclui `.env`, bancos SQLite, Git, testes, ambientes virtuais, caches e artefatos.

Plataforma recomendada para homologação: **Render Web Service**, usando o `render.yaml`. O plano Free oferece HTTPS/TLS gerenciado, logs e container, mas suspende após 15 minutos sem tráfego, pode levar cerca de um minuto para acordar, possui filesystem efêmero e limites mensais. Ele é adequado somente ao MVP/homologação; Turso mantém os dados fora do container.

Cadastre no Render, sem colocar valores no repositório:

```text
SCUM_ENV
GROQ_API_KEY
TURSO_DATABASE_URL
TURSO_AUTH_TOKEN
SCUM_API_TOKEN
SCUM_OWNER_ID
```

Use `SCUM_ENV=production`. A inicialização falha antes de atender requisições quando qualquer variável obrigatória estiver ausente e nunca recua para SQLite. O comando do container equivale a:

```bash
uvicorn app.main:app --host 0.0.0.0 --port "$PORT"
```

Após cadastrar credenciais Turso em um ambiente controlado, execute uma única vez:

```bash
.venv/bin/python -m scripts.check_turso
```

O script aplica migrações idempotentes, cria um dono temporário com prefixo `homologacao-`, valida acesso por nome e índice, commit e rollback, e remove somente seus próprios registros. Ele nunca remove tabelas nem imprime credenciais.

Não execute chat real ou implantação sem autorização. Após a implantação, valide `/health`, os retornos 401 sem Bearer e com Bearer incorreto, acesso privado autenticado, persistência após reinício e ausência de segredos em respostas e logs antes de autorizar uma única mensagem de teste à Groq.

## Limitações atuais

- O modo Online depende de um backend HTTPS disponível e das credenciais embutidas na configuração pública do aplicativo.
- Sem acesso à Groq, o chat retorna uma mensagem curta de indisponibilidade.
- A extração de memória usa regras simples e não entende qualquer frase.
- O backend possui identidade estável e isolamento de schema por dono; provisionamento de múltiplas credenciais ainda não faz parte desta etapa.
- A LLM não funciona diretamente no celular.

## Licença

Este projeto está distribuído sob a licença MIT. Consulte o arquivo [LICENSE](LICENSE) para mais informações.
