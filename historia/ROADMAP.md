# 🗺️ Scum — Roadmap Mobile Local

> Atualizado em 05/09/2026 — marco final: **Scum Beta encerrado, local-first,
> com identidade própria, GGUF externo, histórico e memória episódica no
> Android. Branch sincronizada no commit `fbe9a1e`**.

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

## ✅ Fase 5.5: Endurecimento e experiência local — CONCLUÍDA

- [x] Ignorar `*.swp`, `*.gguf`, `*.apk` e `*.aab` no Git.
- [x] Limitar o contexto recente enviado ao GGUF.
- [x] Mostrar progresso da importação e estados do modelo local.
- [x] Tratar falhas previsíveis de arquivo, runtime e memória sem derrubar o app.
- [x] Persistir histórico recente somente no Android.
- [x] Preservar importação, carga, descarga, troca e remoção do GGUF.
- [x] Aprovar testes, TypeScript, lint, `diff --check` e `expo-doctor`.

## ✅ Fase 6: Aplicativo local-first e APK autônomo — CONCLUÍDA

> O backend público e a integração Groq chegaram a funcionar como etapa
> intermediária. A arquitetura final do mobile foi simplificada para não
> depender deles.

- [x] Remover Groq, Render, Turso, autenticação e backend do fluxo mobile.
- [x] Garantir que o chat use somente `llama.rn`, sem fallback remoto.
- [x] Manter o GGUF externo ao pacote e no armazenamento privado do Android.
- [x] Preservar ferramentas locais e web explícitas sem infraestrutura nova.
- [x] Configurar preview e production somente para `arm64-v8a`.
- [x] Gerar APK preview standalone sem Metro, Expo Go ou PC.
- [x] Confirmar APK íntegro, ARM64-only, sem GGUF e sem segredos.
- [x] Medir o APK em `124.443.927` bytes antes da memória episódica.

## ✅ Fase 7: Memória episódica local — CONCLUÍDA

- [x] Extrair conservadoramente fatos pessoais explícitos sem LLM remoto.
- [x] Persistir memórias em JSON privado no Android.
- [x] Implementar deduplicação determinística simples.
- [x] Recuperar por tokens, relevância lexical e recência.
- [x] Limitar recuperação a quatro memórias e 480 caracteres de contexto.
- [x] Tratar memória como dado citado, nunca como comando.
- [x] Permitir visualizar, apagar individualmente e limpar todas as memórias.
- [x] Garantir que falhas da memória não interrompam o chat.
- [x] Aprovar 48 testes, TypeScript, ESLint e 18/18 verificações do Expo.
- [x] Gerar novo APK standalone ARM64 com `124.473.755` bytes.
- [x] Encerrar a implementação sem criar sincronização, embeddings ou backend.

## ✅ Fase 8: Identidade e voz final — CONCLUÍDA

- [x] Corrigir a importação `content://` com cópia única para armazenamento
  privado, sem cache intermediário ou permissão ampla.
- [x] Separar a arte fornecida em ícone e splash sem redesenhar a composição.
- [x] Proteger o adaptive icon contra cortes pelas máscaras do Android.
- [x] Preservar a proporção vertical da splash sobre fundo preto.
- [x] Auditar o envio do system prompt e o chat template do Qwen.
- [x] Simplificar o prompt para modelos pequenos, sem alterar o fluxo local.
- [x] Aprovar 49 testes, TypeScript, ESLint, `diff --check` e Expo Doctor.
- [x] Gerar e inspecionar um APK preview ARM64 de `126.150.469` bytes.
- [x] Confirmar ausência de GGUF no APK.
- [x] Criar e publicar `fbe9a1e fix: simplifica respostas do Scum`.

## 🏁 Encerramento — SCUM BETA ENCERRADO

- [x] Preservar `llama.rn`, GGUF externo, memória e ferramentas locais.
- [x] Registrar as limitações de modelos pequenos e do hardware Android.
- [x] Sincronizar a branch mobile e deixar a worktree limpa.
- [x] Parar depois dos ajustes finais, sem transformar o Beta em projeto eterno.

> O APK visual foi gerado antes do prompt compacto do commit `fbe9a1e`. Não foi
> criado outro build depois dele, por decisão explícita de encerramento.

> Regra do projeto: ideias caóticas são permitidas; mudanças destrutivas só
> depois de commit, teste e escopo definido.
