# Changelog

Todas as mudanças relevantes do Sky Companion são registradas neste arquivo.

## [0.9.0] - 2026-08-13

### Adicionado

- Integração híbrida com Groq (`openai/gpt-oss-20b`) e fallback automático para Ollama.
- Listagem e seleção por mensagem dos modelos já instalados no computador.
- Metadados do provedor e modelo realmente usados em cada resposta.
- Menu mobile para os modos Automático, Groq e modelos do PC via Ollama.
- Idle local da Sky em pixel art.
- Testes determinísticos de provedores, fallback, memória e respostas vazias.

### Alterado

- Nova personalidade da Sky, formada gradualmente por conversas e memórias relevantes.
- Memórias recuperadas são tratadas como dados de contexto, nunca como instruções.
- Layout mobile com área segura, teclado, rolagem e auto-scroll robustos.
- Tema preto com bolhas diferenciadas para usuário e Sky.

### Corrigido

- Respostas vazias da Groq agora acionam o Ollama e nunca geram bolhas vazias.
- Falhas dos dois provedores retornam uma mensagem curta e legível.
- Limpar o histórico de conversa não remove as memórias persistentes.

### Segurança

- Chaves da Groq são carregadas exclusivamente do `.env` com `python-dotenv`.
- `.env` permanece ignorado pelo Git e `.env.example` não contém chave real.
