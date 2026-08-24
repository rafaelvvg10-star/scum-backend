# 🗺️ Scum — Roadmap Mobile Local

> Atualizado em 23/08/2026 — marco atual: **Scum Beta 0.10.0 validado no
> Redmi Note 14; contexto Local limitado, interface principal redesenhada e
> personalidade Groq refinada após a primeira inferência offline**.

Este arquivo preserva o caminho iniciado como Sky Companion e registra a fase
atual do Scum. Não avance para a próxima etapa sem validar a anterior no
ambiente real.

> A versão `1.0.0` permanece reservada para a primeira versão estável e
> autônoma. Enquanto o aplicativo depender de validações de Beta, o
> versionamento continua na série `0.x`.

## ✅ Fase 1: O cérebro local no PC — CONCLUÍDA

- [x] Configurar o ambiente Python no Linux Mint.
- [x] Instalar o Ollama.
- [x] Baixar e executar o `llama3.2:1b` em CPU.
- [x] Criar o primeiro script de conversa pelo terminal.
- [x] Confirmar a primeira resposta local da Sky.

## ✅ Fase 2: Memória local e API de desenvolvimento — CONCLUÍDA

- [x] Criar backend Python com FastAPI.
- [x] Criar SQLite para histórico e memórias essenciais.
- [x] Separar memória de longo prazo do histórico recente.
- [x] Reconhecer, consultar, atualizar e apagar memórias.
- [x] Preservar o banco durante as migrações.
- [x] Proteger dados sensíveis contra memorização básica.
- [x] Modularizar configurações, banco, memória, assistente e rotas.
- [x] Criar testes automatizados.

## ✅ Fase 3: Protótipo mobile conectado ao PC — CONCLUÍDA

- [x] Criar aplicativo com React Native, Expo e TypeScript.
- [x] Configurar Expo Router.
- [x] Criar a primeira interface de chat.
- [x] Conectar celular e FastAPI pela rede Wi-Fi local.
- [x] Receber no Android respostas reais do Ollama executado no PC.
- [x] Criar tela para visualizar e apagar memórias.
- [x] Preservar a conversa durante a navegação.
- [x] Configurar a URL do backend por `EXPO_PUBLIC_API_URL`.

## ✅ Fase 3.5: Estabilização e otimização — CONCLUÍDA

### Estrutura e segurança

- [x] Criar backups antes de alterações estruturais.
- [x] Dividir o backend em módulos com responsabilidades claras.
- [x] Documentar instalação, execução, rotas e limitações.
- [x] Isolar `.env`, banco SQLite e ambientes virtuais do Git.
- [x] Criar testes para memória, configuração, assistente e API.

### Desempenho e contexto

- [x] Medir tempo total, carregamento, geração e tokens por segundo.
- [x] Limitar as respostas do Ollama a 80 tokens.
- [x] Selecionar somente histórico e memórias relevantes.
- [x] Limitar memória a 400 caracteres e histórico a 600 caracteres.
- [x] Responder diretamente a fatos simples da memória.
- [x] Evitar invenção de clima, notícias, preços, placares e trânsito.
- [x] Validar o backend e o fluxo mobile após cada etapa.

## ✅ Fase 3.6: Cérebro híbrido — CONCLUÍDA COMO MARCO HISTÓRICO

> Esta fase funcionou e foi validada, mas depois foi substituída pela
> simplificação Groq-only do backend conectado.

- [x] Integrar Groq com `openai/gpt-oss-20b`.
- [x] Usar Groq como padrão e Ollama no PC como fallback.
- [x] Permitir seleção de provedor e modelo pelo aplicativo.
- [x] Informar provedor e modelo efetivamente usados.
- [x] Validar fallback, respostas vazias e falha dupla.

## ✅ Fase 3.7: Simplificação e identidade Scum — CONCLUÍDA

- [x] Alterar a persona principal de Sky para Scum.
- [x] Preservar a história da Sky como origem e legado do projeto.
- [x] Tornar a Groq o único provedor do chat conectado no backend atual.
- [x] Remover do aplicativo a seleção antiga de modelos do PC.
- [x] Preservar FastAPI, SQLite, histórico e memórias essenciais.
- [x] Executar e aprovar 44 testes do backend.
- [x] Validar TypeScript e lint do aplicativo.

## ✅ Fase 4: Interface do Beta — CONCLUÍDA

- [x] Priorizar a conversa na tela principal.
- [x] Aplicar fundo preto e evoluir a identidade visual azul-roxo para uma
  conversa minimalista em cinza e azul elétrico.
- [x] Respeitar áreas seguras e manter o campo visível com o teclado.
- [x] Preservar rolagem automática e estado da conversa.
- [x] Manter acesso às memórias.
- [x] Substituir referências visuais e textuais principais pela identidade
  Scum.
- [x] Adicionar animações curtas de entrada, processamento e pressão sem nova
  dependência e com suporte a redução de movimento.

## ✅ Fase 4.5: Primeira publicação no GitHub — CONCLUÍDA

- [x] Revisar README do backend.
- [x] Documentar o estado experimental do mobile.
- [x] Confirmar que chaves, `.env`, bancos, modelos e builds não estão no Git.
- [x] Adicionar licença MIT aos dois projetos.
- [x] Publicar `rafaelvvg10-star/scum-backend`.
- [x] Publicar `rafaelvvg10-star/scum-mobile`.
- [x] Sincronizar a branch `main` dos dois repositórios.

## ✅ Fase 5: LLM diretamente no celular — CONCLUÍDA

> O objetivo desta fase era provar que um GGUF pequeno poderia ser importado e
> executado no Redmi Note 14 sem Ollama, backend ou internet. A prova foi
> concluída em hardware real com Qwen2.5 0.5B Instruct Q4_K_M.

### Base nativa

- [x] Escolher `llama.rn` como ponte nativa inicial.
- [x] Adicionar dependências nativas e configuração para Development Build.
- [x] Definir CPU-only, `n_gpu_layers: 0`, contexto de 1024 e saída de 120
  tokens.
- [x] Limitar o modo Local a uma geração por vez.
- [x] Não incluir nem baixar automaticamente o GGUF dentro do APK.

### Development Build

- [x] Configurar o EAS Build.
- [x] Vincular o projeto a `@okvvg/scum`.
- [x] Gerar Android Keystore pelo EAS.
- [x] Gerar a Development Build Android.
- [x] Instalar e abrir o APK no Redmi Note 14 `arm64-v8a`.
- [x] Conectar o Development Client ao Metro.
- [x] Confirmar o chat Groq pelo backend na rede local.

### Importação e persistência do GGUF

- [x] Permitir escolher manualmente um arquivo `.gguf`.
- [x] Criar uma cópia temporária legível a partir da URI Android
  `content://`.
- [x] Copiar o modelo para o armazenamento privado persistente.
- [x] Validar bytes copiados, tamanho físico e cabeçalho `GGUF`.
- [x] Validar extensão, URI, espaço livre e metadados.
- [x] Remover cópias temporárias, parciais ou inválidas com segurança.
- [x] Preservar o arquivo GGUF original do usuário.
- [x] Sanitizar diagnósticos para não expor caminhos privados.
- [x] Separar **Carregar**, **Descarregar** e **Remover modelo**.
- [x] Reutilizar o GGUF persistido sem exigir nova importação.
- [x] Evitar carregamento automático após reinício ou recarga do aplicativo.

### Roteamento Groq e Local

- [x] Criar estado explícito `groq | local`.
- [x] Tornar Groq e Local selecionáveis no menu.
- [x] Indicar visualmente o modo ativo.
- [x] Impedir a seleção de Local sem contexto carregado.
- [x] Fazer o modo Local chamar somente `runLocalCompletion()`.
- [x] Garantir que Local não execute `fetch` nem fallback silencioso para Groq.
- [x] Converter o histórico para mensagens compatíveis com `llama.rn`.
- [x] Extrair e exibir corretamente a resposta local.
- [x] Bloquear envios duplicados.
- [x] Identificar no chat e no rodapé se a resposta veio de Groq ou Local.

### Validação no Redmi Note 14

- [x] Importar `qwen2.5-0.5b-instruct-q4_k_m.gguf`.
- [x] Confirmar que o `llama.rn` reconhece e abre o modelo.
- [x] Carregar o contexto em CPU com `n_ctx: 1024`.
- [x] Selecionar explicitamente o modo Local.
- [x] Desligar Wi-Fi e dados móveis.
- [x] Gerar e exibir uma resposta totalmente offline.
- [x] Confirmar que nenhuma chamada ao backend foi necessária.
- [x] Confirmar que o modelo pode ser descarregado e carregado novamente.
- [x] Registrar que a qualidade do modelo 0.5B é limitada e adequada somente
  como reserva emergencial.

### Validações técnicas

- [x] `npx tsc --noEmit`.
- [x] `npm run lint`.
- [x] `npm test` — 10/10 testes.
- [x] `git diff --check`.
- [x] `npx expo-doctor` — 18/18 verificações.
- [x] `npm ls --depth=0` sem dependências inválidas.

## 🟨 Fase 5.5: Endurecimento e experiência do Beta — EM ANDAMENTO

> A inferência funciona. Esta fase reduz riscos, melhora o feedback visual e
> prepara o aplicativo para operar sem a oficina de desenvolvimento.

### Higiene e segurança do projeto

- [ ] Remover arquivos `.swp` não rastreados.
- [x] Ignorar explicitamente `*.swp`, `*.gguf`, `*.apk` e `*.aab`.
- [x] Consolidar e revisar o limite de contexto e o redesign da tela principal.
- [x] Atualizar changelog, roadmap e legado com o marco offline e seus
  endurecimentos posteriores.
- [x] Confirmar novamente que nenhuma chave Groq está no aplicativo mobile.

### Chat e contexto

- [x] Limitar o histórico enviado ao Qwen de emergência.
- [x] Usar como referência até 4 mensagens e aproximadamente 1.200 caracteres,
  respeitando o contexto total de 1024 tokens.
- [ ] Adicionar timeout às chamadas do chat e das memórias.
- [ ] Migrar a pergunta de `POST /chat` da query string para corpo JSON.
- [ ] Tratar separadamente timeout, resposta vazia, indisponibilidade e erro
  HTTP.
- [ ] Melhorar a mensagem para consultas que exigem dados em tempo real.

### Personalidade e continuidade do backend

- [x] Refinar a voz do Scum sem transformar o backend em agente autônomo.
- [x] Preservar o último par de conversa mesmo em perguntas curtas sem
  sobreposição de palavras.
- [x] Manter pares antigos relevantes sem duplicação e dentro do orçamento de
  600 caracteres.
- [x] Proteger o prompt contra instruções em memórias, lore tratado como fato e
  invenção de dados atuais.

### Ciclo de vida do modelo

- [ ] Definir e implementar política ao entrar em segundo plano.
- [ ] Descarregar o Qwen após permanência prolongada em background.
- [ ] Cancelar geração local com segurança ao minimizar o aplicativo.
- [ ] Testar repetidamente background → foreground.
- [ ] Medir tempo de carregamento e de geração de forma visível.
- [ ] Observar RAM, temperatura, bateria e estabilidade em sessões maiores.

### Loaders e feedback visual

- [ ] Mostrar progresso da cópia do GGUF em porcentagem e bytes.
- [ ] Exibir etapas: **Copiando → Validando → Carregando → Pronto**.
- [x] Exibir indicador durante geração Local.
- [x] Exibir indicador durante chamada Groq.
- [x] Exibir estados de carregamento das memórias.
- [x] Bloquear botões durante operações incompatíveis.
- [ ] Permitir cancelamento apenas nas etapas em que for seguro.
- [ ] Mostrar tempo decorrido e orientação durante a primeira carga.
- [ ] Garantir acessibilidade nos novos estados visuais.

### Regressão no Development Client

- [ ] Testar Groq com backend disponível.
- [ ] Testar Groq com backend indisponível e por timeout.
- [ ] Testar Local completamente offline.
- [ ] Testar importação, carregamento, descarregamento e remoção.
- [ ] Testar histórico longo sem ultrapassar o orçamento local.
- [ ] Testar fechamento, recarga e retorno do aplicativo.
- [ ] Reexecutar TypeScript, lint, testes, `diff --check` e `expo-doctor`.

## 🟥 Fase 6: Backend público e APK autônomo — PENDENTE

> Esta fase remove as duas dependências restantes do uso cotidiano: o Metro
> para carregar a interface e o PC doméstico para acessar a Groq.

### Backend HTTPS

- [ ] Escolher hospedagem para o FastAPI.
- [ ] Publicar o backend usando HTTPS.
- [ ] Manter `GROQ_API_KEY` somente no ambiente do servidor.
- [ ] Configurar a URL externa do aplicativo sem manter
  `10.0.0.105:8000` no APK autônomo.
- [ ] Revisar CORS, logs, limites e exposição dos endpoints.
- [ ] Validar chat, memórias e tratamento de erros em redes externas.
- [ ] Confirmar a Groq funcionando fora da rede doméstica.

### Variantes do aplicativo

- [ ] Criar configuração dinâmica em `app.config.*`.
- [ ] Definir `Scum Dev` como `com.kunh.scum.dev`.
- [ ] Preservar `Scum` como `com.kunh.scum`.
- [ ] Gerar uma nova Development Build para a variante Dev.
- [ ] Aceitar que cada variante terá armazenamento e GGUF separados.

### Preview autônomo

- [ ] Definir versão `0.10.0` e `versionCode: 10` para o primeiro preview.
- [ ] Criar perfil EAS `preview` com APK instalável.
- [ ] Confirmar que bundle JavaScript e assets são incorporados.
- [ ] Confirmar que nenhum GGUF ou segredo é incorporado.
- [ ] Gerar o Preview APK.
- [ ] Instalar e abrir o Scum sem Metro e sem PC.
- [ ] Importar o GGUF na variante autônoma.
- [ ] Testar Local offline após fechar e abrir o aplicativo.
- [ ] Testar Groq usando dados móveis e outra rede Wi-Fi.
- [ ] Validar memórias, histórico, loaders e tratamento de erros.
- [ ] Registrar limitações conhecidas e criar uma release Beta.

## 🔮 Depois do primeiro Preview

- [ ] Avaliar EAS Update com `runtimeVersion` e canais separados.
- [ ] Avaliar busca de dados atuais sem quebrar a personalidade.
- [ ] Avaliar cache de memórias no próprio celular.
- [ ] Avaliar sincronização opcional entre memória mobile e backend.
- [ ] Testar modelos locais maiores somente em hardware adequado.
- [ ] Avaliar animações adicionais além das transições leves já implementadas,
  somente se o desempenho permitir.
- [ ] Expandir lore e personalidade sem transformar o Scum em agente autônomo.
- [ ] Preparar AAB somente quando houver decisão de publicação na Google Play.
- [ ] Reservar `1.0.0` para a primeira versão estável, autônoma e validada.

> Regra do projeto: ideias caóticas são permitidas; mudanças destrutivas só
> depois de commit, teste e escopo definido.
