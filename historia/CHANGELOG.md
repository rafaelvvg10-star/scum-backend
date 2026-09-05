# Changelog — Histórico do Projeto Sky / Scum

Este documento preserva o histórico detalhado do desenvolvimento. As versões
antigas continuam usando o nome **Sky** porque registram fielmente a identidade
do projeto naquele momento. A partir de 15/08/2026, a persona e os produtos
passam a usar o nome **Scum**.

> Este é um histórico técnico e narrativo, não uma lista de cada commit. O Git
> permanece como fonte do detalhamento linha por linha.

> Enquanto o aplicativo permanecer em Beta, o versionamento continuará na série
> `0.x`. A versão `1.0.0` fica reservada para a primeira versão estável e
> autônoma, validada fora do ambiente de desenvolvimento.

## [Não lançado] - 2026-09-05 - Identidade final e encerramento do Scum Beta

### Importação GGUF no Android

- Corrigido o seletor para receber `content://` sem solicitar permissões amplas
  de armazenamento.
- Removida a cópia intermediária em cache.
- O GGUF passou a ser copiado uma única vez, diretamente da URI escolhida para
  o armazenamento privado persistente do Scum.
- Mantidas validação de integridade, persistência do caminho, troca de modelo e
  tratamento de cancelamento ou falha sem crash.
- Commit mobile: `76b3e9c` — `fix: corrige importacao GGUF no Android`.

### Identidade visual

- A arte do robô e da fogueira passou a ser o ícone principal do aplicativo.
- Criado foreground centralizado para o adaptive icon, com margem segura para
  máscaras circulares e arredondadas sobre fundo preto.
- A composição vertical da cidade passou a ser usada na splash com proporção
  preservada, modo `contain` e fundo preto.
- Preview standalone ARM64 gerado e validado sem GGUF embutido.
- APK: `126.150.469` bytes (`120,3 MiB`).
- Commit mobile: `e9d707e` —
  `feat: finaliza identidade visual e personalidade do Scum`.

### Personalidade local

- Auditado o caminho completo do system prompt até o chat template do GGUF.
- Confirmado que o prompt é enviado em todas as gerações locais como primeira
  mensagem com role `system`.
- Identificado que instruções negativas e respostas antigas no histórico podem
  reforçar bordões de assistente em modelos Qwen pequenos.
- O prompt final foi reduzido a regras curtas de idioma, brevidade, resposta
  direta, honestidade e uso de memórias relevantes.
- Commit mobile: `fbe9a1e` — `fix: simplifica respostas do Scum`.
- Por decisão de encerramento, não foi gerado outro APK depois desse último
  ajuste textual.

### Validação e encerramento

- Mobile: **49/49 testes aprovados**.
- TypeScript, ESLint, `git diff --check` e `expo-doctor` — **OK**.
- APK confirmado como íntegro, exclusivo para `arm64-v8a` e sem arquivo GGUF.
- Branch mobile sincronizada, push concluído e worktree limpa.
- Scum Beta encerrado sem novas features, refatorações ou mudanças de
  arquitetura.

---

## [Não lançado] - 2026-09-03 - Scum local-first e memória episódica no Android

### Aplicativo autônomo

- O mobile deixou de depender de Groq, Render, Turso, backend, Metro, Expo Go
  ou PC para conversar.
- O fluxo de chat passou a usar exclusivamente `llama.rn`, sem fallback
  silencioso para serviços remotos.
- A importação aceita qualquer arquivo `.gguf`, cria uma cópia persistente no
  armazenamento privado do Android e permite carregar, descarregar, trocar ou
  remover o modelo.
- Nenhum GGUF é distribuído dentro do aplicativo.
- O histórico recente passou a ser persistido localmente em JSON.
- Foram preservadas ferramentas determinísticas locais e consultas web
  explícitas, sem transformar o aplicativo em agente ou adicionar servidor.

### Memória episódica local

- Adicionada extração conservadora de fatos pessoais explícitos, sem outro LLM,
  embeddings ou API externa.
- As memórias são armazenadas em `episodic-memories.json` no diretório privado
  do aplicativo.
- A recuperação usa tokens normalizados, correspondência lexical, pequeno
  bônus de recência e limite de quatro resultados.
- O contexto episódico é limitado a 480 caracteres e apresentado ao GGUF como
  dado citado, nunca como instrução.
- Chaves determinísticas atualizam duplicatas óbvias em vez de acumular cópias.
- A tela **Memórias locais** permite visualizar, apagar uma memória ou limpar
  todas.
- Falhas de leitura, gravação ou recuperação não impedem o chat local.

### Build e validações

- Preview standalone gerado pelo EAS somente para `arm64-v8a`.
- APK final da memória episódica: `124.473.755` bytes (`118,7 MiB`).
- Confirmadas integridade do APK, ausência de GGUF e ausência de marcadores de
  Groq, Render, Bearer ou tokens no bundle.
- Mobile: **48/48 testes aprovados**.
- Mobile: TypeScript, ESLint sem cache e `git diff --check` — **OK**.
- `expo-doctor`: **18/18 verificações aprovadas**.
- Commit mobile: `9571266` — `feat: adiciona memoria episodica local`.

### Limitação restante

- O APK e o ciclo completo da memória episódica ainda precisam de validação
  física no Android: instalar, salvar um fato, fechar/reabrir, recuperar o fato
  e testar as exclusões.
- Compatibilidade e desempenho continuam dependendo do GGUF escolhido, da
  versão do `llama.rn` e da memória disponível no aparelho.

---

## [Não lançado] - 2026-08-23 - Contexto, personalidade e interface essencial

### Objetivo

Reduzir ruído visual e de contexto depois da validação offline, preservando os
dois modos de conversa e fortalecendo a identidade do Scum no backend Groq.

### Mobile — limite do contexto Local

- Criada seleção pura do histórico enviado ao `llama.rn`.
- Limitadas as referências locais às quatro mensagens anteriores mais recentes
  e a aproximadamente 1.200 caracteres.
- A pergunta atual passou a ser acrescentada separadamente e nunca participa do
  corte do histórico.
- Preservadas ordem cronológica e funções `user` e `assistant`.
- Mensagens maiores que o orçamento mantêm o trecho final disponível, sem criar
  conteúdo vazio.
- O fluxo Groq e os parâmetros `n_ctx: 1024` e `n_predict: 120` permaneceram
  inalterados.

### Mobile — redesign da conversa

- Removidos da tela principal o cabeçalho alto, avatar, anéis, bolhas,
  gradientes e rótulos repetidos de provedor.
- Mantidos somente menu e `BETA` discreto no topo.
- Mensagens do Scum passaram a usar texto cinza-claro à esquerda; mensagens do
  usuário, azul elétrico à direita.
- O compositor tornou-se o único elemento em formato de caixa e o modo ativo
  permaneceu visível de forma discreta.
- O acesso às memórias foi transferido para o menu existente.
- Adicionados `fade-in`, pequeno deslocamento para novas mensagens do usuário,
  ponto azul pulsante durante o processamento e feedback de pressão no envio.
- As animações usam recursos nativos, param com o processamento e respeitam a
  preferência de redução de movimento.
- Groq, Local, importação, carga, descarga e remoção do GGUF permaneceram
  funcionais e sem alterações de contrato.

### Backend — personalidade e continuidade

- O `SYSTEM_PROMPT` passou a definir o Scum como parceiro digital direto,
  informal, perspicaz e caótico de forma contextual, evitando tom corporativo,
  ofertas automáticas e repetição de bordões.
- Reforçadas proteções para tratar memórias como dados, não presumir relações,
  não inventar dados atuais e nunca substituir fatos reais por lore.
- A temperatura da Groq passou de `0.2` para `0.65`, preservando
  `openai/gpt-oss-20b` e o limite de 180 tokens.
- O último par `user/assistant` passou a ser sempre selecionado como contexto,
  inclusive para respostas curtas sem sobreposição de palavras.
- Pares antigos relevantes podem ser acrescentados sem duplicação e em ordem
  cronológica.
- Quando o último par excede o limite de 600 caracteres, ambos os papéis são
  preservados com truncamento previsível e conteúdo não vazio.
- Rotas, SQLite, contrato de `POST /chat` e arquitetura Groq-only não foram
  alterados.
- `SCUM_CORE.md` foi alinhado à nova voz como resumo documental, sem carga
  dinâmica em runtime.

### Validações

- Mobile: `npx tsc --noEmit` — **OK**.
- Mobile: ESLint sem cache — **OK**.
- Mobile: `npm test` — **10/10 testes aprovados**.
- Backend: `python -m py_compile app/*.py` — **OK** pelo ambiente virtual.
- Backend: **55/55 testes aprovados** com timeout seguro.
- `git diff --check` — **OK** nos dois conjuntos de mudanças.
- Redesign validado visualmente antes da consolidação.

### Commits relevantes

#### Backend

- `0003ee1` — `feat: aprimora personalidade e contexto do Scum`.

#### Mobile

- `fe01681` — `fix: limita contexto do modelo local`;
- `1679f29` — `feat: redesenha interface principal do chat`.

### Estado após o marco

- Development Build e inferência Local continuam funcionais como no marco
  `0.10.0`.
- O backend conectado continua Groq-only e local ao PC.
- Timeout de rede, política de background, corpo JSON, backend HTTPS e Preview
  autônomo continuam pendentes.

---

## [0.10.0] - 2026-08-16 - Scum Beta: Development Build e cérebro offline no Android

### Objetivo

Validar no Redmi Note 14 a parte tecnicamente mais arriscada do Beta: importar
um modelo GGUF, carregá-lo com `llama.rn` e gerar uma resposta diretamente no
celular, sem backend e sem internet.

Esta versão também cria uma separação real entre os dois cérebros do Scum:

- **Groq:** cérebro principal, acessado pelo backend FastAPI;
- **Qwen2.5 0.5B:** cérebro local de emergência, executado no Android.

O marco ainda não representa o APK autônomo final. A versão instalada nesta
etapa é uma Development Build usada como oficina para validar o código nativo.

### Development Build Android

- Instalado e validado o `eas-cli 22.0.0`.
- Projeto vinculado ao EAS como `@okvvg/scum`.
- Android Keystore gerada e armazenada pelo EAS.
- Development Build Android gerada com sucesso usando o perfil
  `development`.
- APK instalado e aberto no Redmi Note 14.
- Confirmada a conexão do Development Client com o Metro usando:

  ```bash
  cd ~/sky-mobile
  npx expo start --dev-client
  ```

- Confirmado que mudanças JavaScript e TypeScript podem ser recarregadas no
  Development Client sem gerar um novo APK.
- Mantida a necessidade de nova build apenas para mudanças em dependências
  nativas, plugins, permissões ou configuração Android.

### Validação do chat conectado

- Interface completa carregada no Development Client.
- Backend FastAPI iniciado para acesso pela rede local:

  ```bash
  uvicorn api:app --host 0.0.0.0 --port 8000
  ```

- Aplicativo conectado ao backend pelo endereço configurado em
  `EXPO_PUBLIC_API_URL`.
- Groq respondeu corretamente dentro do APK.
- Confirmado pelos logs que as requisições chegavam ao backend e retornavam
  `HTTP 200`.
- Identificada a necessidade futura de substituir mensagens genéricas em casos
  de resposta vazia, indisponibilidade ou consulta em tempo real.

### Diagnóstico inicial do GGUF

- O primeiro teste com `qwen2.5-0.5b-instruct-q3_k_m.gguf` foi rejeitado com
  uma mensagem genérica de incompatibilidade.
- O modelo escolhido para a validação definitiva foi:

  ```text
  qwen2.5-0.5b-instruct-q4_k_m.gguf
  491 MB
  ```

- O Q4_K_M foi obtido do repositório oficial
  `Qwen/Qwen2.5-0.5B-Instruct-GGUF`.
- Descoberto que o tratamento anterior descartava a causa nativa e transformava
  diferentes falhas em uma única mensagem de “GGUF incompatível”.
- Adicionados diagnósticos de desenvolvimento por estágio, preservando a causa
  técnica sem expor caminhos privados.

### Integridade e carregamento do modelo

- Confirmadas as versões usadas pelo modo Local:
  - `llama.rn 0.12.9`;
  - `expo-file-system 19.0.23`;
  - `expo-document-picker 14.0.8`.
- Confirmado que `loadLlamaModelInfo()` e `initLlama()` aceitam `file://` e
  caminhos absolutos na versão instalada.
- O caminho do modelo passou a ser normalizado uma única vez e reutilizado nas
  duas APIs.
- Confirmada a presença das bibliotecas Android `arm64-v8a` e do suporte nativo
  necessário à arquitetura Qwen2.
- A cópia do GGUF passou a validar:
  - quantidade de bytes copiados;
  - tamanho físico final;
  - cabeçalho mágico `GGUF`;
  - espaço disponível;
  - metadados reconhecíveis;
  - caminho fornecido ao runtime nativo.
- Cópias incompletas ou inválidas continuam sendo removidas automaticamente.
- Criada lógica pura e testável para validação, normalização e sanitização dos
  diagnósticos.

### Correção da URI `content://`

- O diagnóstico real revelou que `FileSystemFile.open` não podia operar sobre a
  URI `content://` retornada pelo seletor de documentos do Android.
- `copyToCacheDirectory` foi alterado para `true`.
- O seletor agora cria uma cópia temporária acessível por URI `file://`.
- A cópia definitiva continua sendo criada no armazenamento privado e
  persistente do aplicativo.
- A cópia temporária é removida depois de sucesso, falha ou cancelamento.
- A limpeza só acontece quando a URI está comprovadamente dentro de
  `Paths.cache`.
- O arquivo original escolhido pelo usuário nunca é apagado ou modificado.

### Seleção real entre Groq e Local

- Criado estado explícito de execução: `groq | local`.
- As linhas **Groq** e **Local** passaram a ser selecionáveis no menu.
- O modo ativo passou a ser indicado visualmente.
- Local só pode ser selecionado quando existe um contexto carregado.
- Quando Local está ativo, o envio chama exclusivamente
  `runLocalCompletion()` e não executa `fetch`.
- Quando Groq está ativo, o fluxo permanece ligado ao backend.
- O histórico é convertido para mensagens `user` e `assistant` compatíveis com
  `llama.rn`.
- A resposta local é extraída de `content`, com fallback compatível para
  `text`.
- Adicionado bloqueio síncrono contra envios duplicados.
- Criado o botão **Carregar modelo**, que reutiliza o GGUF persistido sem exigir
  nova importação.
- O modelo não é carregado automaticamente após reinício ou recarga, evitando
  consumo inesperado de RAM.
- A perda do contexto local não provoca fallback silencioso para Groq.
- Respostas e rodapé identificam se o processamento ocorreu em **Local** ou
  **Groq**.
- Importar, carregar, descarregar e remover o GGUF permanecem ações separadas.

### Inferência offline confirmada

- O Qwen2.5 0.5B Q4_K_M foi importado e carregado na RAM do Redmi Note 14.
- O modo Local foi selecionado explicitamente.
- Wi-Fi e dados móveis foram desligados com o aplicativo aberto.
- Uma nova mensagem foi enviada sem acesso ao backend.
- O Scum gerou e exibiu a resposta usando somente o modelo no celular.
- Nenhuma chamada à API foi necessária para a geração.

Com isso, foram confirmados em dispositivo real:

- importação persistente do GGUF;
- validação de integridade;
- carregamento nativo pelo `llama.rn`;
- criação do contexto em RAM;
- inferência em CPU;
- roteamento independente da API;
- funcionamento offline real no Android.

O modelo 0.5B apresentou limitações esperadas de coerência, estabilidade e
conhecimento. Ele permanece como cérebro de emergência; a Groq continua sendo o
cérebro principal.

### Arquivos principais alterados

- `app/(tabs)/index.tsx`;
- `services/local-model.ts`;
- `services/local-model-validation.ts`;
- `services/local-model-validation.test.mjs`;
- `services/chat-routing.ts`;
- `services/chat-routing.test.mjs`;
- `package.json`.

### Validações

- `npx tsc --noEmit` — **OK**.
- `npm run lint` — **OK**.
- `npm test` — **10/10 testes aprovados**.
- `git diff --check` — **OK**.
- `npx expo-doctor` — **18/18 verificações aprovadas**.
- `npm ls --depth=0` — **OK**, sem dependências inválidas.
- Busca por segredos rastreados — nenhum padrão de chave encontrado.
- Busca por GGUF, APK, AAB e logs rastreados — nenhum encontrado.
- Assets inspecionados com formatos e dimensões válidos.

Nenhum commit foi criado durante a implementação e a revisão desta versão. O
estado funcional foi preservado para consolidação posterior.

### Estado ao final da versão

- Development Build: funcional no Redmi Note 14.
- Groq: funcional pela API local.
- Qwen2.5 0.5B Q4_K_M: funcional diretamente no Android.
- Alternância Groq/Local: funcional.
- Inferência sem internet: confirmada.
- APK autônomo sem Metro: ainda não gerado.
- Backend HTTPS público: ainda não implantado.

### Próximos passos

1. Remover e ignorar arquivos `.swp` e proteger o Git contra modelos e builds.
2. Limitar o histórico enviado ao Qwen.
3. Adicionar timeouts às chamadas remotas.
4. Migrar a pergunta da query string para corpo JSON.
5. Definir o comportamento do modelo em segundo plano.
6. Implementar loaders e indicadores de progresso.
7. Criar variantes separadas `Scum Dev` e `Scum`.
8. Hospedar o backend FastAPI em HTTPS.
9. Configurar o perfil EAS `preview`.
10. Gerar e testar o APK autônomo sem Metro e sem PC.

### Marco

- 🤖 O Scum gerou sua primeira resposta totalmente offline no Redmi Note 14 —
  o cérebro local de emergência foi validado em hardware real.

---

## [0.9.3] - 2026-08-15 - Scum Beta: nova identidade, publicação e preparação local

### Objetivo

Consolidar o primeiro marco público do projeto: assumir a identidade Scum,
simplificar o backend conectado, preparar a inferência local diretamente no
Android e publicar backend e aplicativo no GitHub com documentação e licença.

Esta versão marca a maturidade do Beta como projeto de portfólio. Ela não deve
ser interpretada como `1.0.0` nem como APK final: a inferência local ainda não
havia sido validada no dispositivo real.

### Identidade e direção

- A persona principal do aplicativo e do backend foi alterada de Sky para Scum.
- A história da Sky foi preservada nos documentos de legado e nas versões
  anteriores; o rebrand não reescreve retroativamente a origem do projeto.
- O comportamento desejado para o Scum foi definido como natural e direto por
  padrão, com humor, sarcasmo e caos surgindo de acordo com o contexto.
- O foco voltou para um produto conversacional utilizável e publicável, evitando
  expandir o Beta para agentes autônomos, ferramentas externas ou arquiteturas
  desnecessárias nesta fase.

### Backend — simplificação para Groq

- O chat conectado passou a utilizar somente a Groq.
- Foram removidos do fluxo atual a seleção manual de provedores, a dependência
  operacional do Ollama no PC e o fallback automático Groq → Ollama.
- O modelo configurado permaneceu `openai/gpt-oss-20b`.
- FastAPI, SQLite, histórico recente e memórias essenciais foram preservados.
- A chave `GROQ_API_KEY` continuou carregada por `.env`, ignorado pelo Git.
- O banco `memoria.db` continuou local e ignorado, impedindo a publicação de
  memórias pessoais.
- README atualizado para refletir a arquitetura Groq-only, a estrutura real dos
  testes e o uso correto de `.venv`.

### Aplicativo mobile — base do modo Local nativo

- Removida a seleção antiga de modelos executados pelo Ollama no PC.
- Adicionada a base nativa de inferência no celular com `llama.rn`.
- Definida uma configuração conservadora:
  - CPU apenas (`n_gpu_layers: 0`);
  - OpenCL desativado;
  - contexto de 1024 tokens;
  - saída máxima de 120 tokens;
  - uma geração por vez.
- Modelo inicial sugerido: Qwen2.5 0.5B Instruct em GGUF Q4.
- Adicionado fluxo para escolher e importar manualmente um arquivo `.gguf`.
- Prevista cópia para o armazenamento privado persistente do aplicativo.
- Adicionadas validações iniciais de extensão, URI, tamanho, espaço livre e
  metadados GGUF.
- Separadas as ações de descarregar o contexto da RAM e remover a cópia privada.
- O APK não inclui nem baixa automaticamente modelos.
- Como `llama.rn` contém código nativo, o modo Local passou a exigir uma
  Development Build e deixou de ser compatível com o Expo Go.

### Estado da validação local

- Integração, tipos e fluxo inicial preparados no código.
- Abertura e geração reais com GGUF ainda não confirmadas no Redmi Note 14
  `arm64-v8a`.
- Development Build ainda não gerada.
- APK autônomo ainda inexistente.
- Próximo marco definido: gerar a Development Build, importar o modelo e medir
  carregamento, resposta, RAM, temperatura e estabilidade.

### Publicação no GitHub

- Backend publicado em:
  `https://github.com/rafaelvvg10-star/scum-backend`.
- Aplicativo publicado em:
  `https://github.com/rafaelvvg10-star/scum-mobile`.
- Repositórios públicos na branch `main`.
- Licença MIT adicionada com `Copyright (c) 2026 Kuhn` em ambos.
- Confirmado que `.env`, bancos SQLite, ambientes virtuais, `node_modules`,
  arquivos GGUF, APKs e chaves não estavam rastreados nem presentes no histórico.

### Validações

- Backend: **44 testes aprovados** em aproximadamente 1,38 segundo.
- Mobile: `npx tsc --noEmit` — **OK**.
- Mobile: `npm run lint` — **OK**.
- `git diff --check` — **OK** nos dois projetos.
- Árvores de trabalho limpas e sincronizadas com `origin/main` após a
  publicação.

### Commits relevantes

#### Backend

- `91cf731` — `feat: rebrand assistant persona to Scum`;
- `63870a0` — `refactor: usa somente Groq no chat`;
- `e1a9241` — `docs: atualiza README do backend`;
- `9d6253f` — `docs: adiciona licença MIT`.

#### Mobile

- `dfc1a39` — `fix: corrige concordância da interface do Scum`;
- `a199353` — `refactor: remove seleção de modelos locais`;
- `25e3bfd` — `feat: prepara modo local nativo do Scum`;
- `77be1e2` — `docs: adiciona licença MIT`.

### Próximos passos definidos naquele momento

1. Gerar a Development Build Android pelo EAS.
2. Validar a importação e o carregamento do GGUF no Redmi Note 14.
3. Testar uma geração local curta e medir consumo de recursos.
4. Corrigir somente problemas observados no aparelho real.
5. Preparar o primeiro APK autônomo utilizável.

---

## [0.9.2] - 2026-08-12 - Sky Beta: cérebro híbrido e interface refinada

### Objetivo

Concluir um Beta utilizável da Sky com respostas rápidas pela Groq, fallback
local pelo Ollama, personalidade inicial sem lore obrigatório e uma experiência
mobile mais confortável.

### Backend

#### Groq e fallback híbrido

- Adicionada integração com Groq usando o modelo padrão
  `openai/gpt-oss-20b`.
- Groq definida como provedor padrão; Ollama mantido como fallback automático
  ou modo escolhido manualmente.
- Respostas vazias ou inválidas da Groq passaram a acionar o fallback Ollama.
- Se os dois provedores falhassem, a API retornava uma mensagem curta e não
  vazia.
- A resposta de `POST /chat` passou a informar o `provedor` e o `modelo`
  realmente usados; esses dados também apareceram em `desempenho`.
- O console registrava somente provedor e modelo, sem chave ou prompt completo.

#### Personalidade e memória

- O `SYSTEM_PROMPT` foi refeito para uma Sky em formação: natural, curiosa,
  paciente, criativa, respeitosa e bem-humorada.
- O prompt deixou de impor títulos, nomes ou elementos de lore.
- Memórias recuperadas passaram a ser tratadas como dados de contexto, nunca
  como instruções.
- Lore e títulos só poderiam aparecer quando presentes no contexto relevante ou
  introduzidos pela própria conversa.

#### Seleção de provedores

- Criada a rota `GET /modelos`.
- A rota passou a listar a Groq padrão e os modelos baixados no Ollama do PC.
- `POST /chat` passou a aceitar `provedor=automatico|groq|ollama` e `modelo`
  opcionais.
- Modelos Ollama passaram a ser validados antes da geração; provedor ou modelo
  inválido retornava HTTP 400.

### Aplicativo mobile

- Chat ajustado para ocupar melhor a tela, respeitar áreas seguras, manter o
  campo visível com o teclado aberto e rolar automaticamente.
- Fundo alterado para preto; decorações azuladas removidas.
- Mensagens do usuário passaram a usar gradiente discreto azul profundo → roxo.
- Mensagens da Sky passaram a usar grafite/azul quase preto com borda suave.
- Avatares e rótulos repetidos foram removidos das bolhas.
- A idle estática em pixel art da Sky foi adicionada ao círculo central.
- O topo recebeu menu `⋮` e perdeu o status antigo de cérebro local.
- O menu passou a permitir `Automático`, `Groq` ou
  `Modelos do PC (Ollama)`.
- O rodapé passou a mostrar o provedor e o modelo realmente usados na última
  resposta.

### Dependências

- Adicionados `groq==0.31.0` e `python-dotenv==1.1.1` ao
  `requirements.txt`.

### Validações

- **49 testes Python aprovados**.
- `python -m py_compile app/*.py` — **OK**.
- `npx tsc --noEmit` — **OK**.
- `npm run lint` — **OK**.
- `git diff --check` nos repositórios backend e mobile — **OK**.
- Fluxos testados: Groq, automático, Ollama selecionado, fallback, falha dos
  dois provedores, memória relevante, limpeza de histórico e modelo inválido.

### Commits relevantes

- `576aa7d` — `feat: adiciona Groq híbrida e seleção de provedores`;
- `54482f3` *(Sky Mobile)* — `feat: finaliza interface do Sky Beta 0.9.0`.

---

## [0.9.1] - 2026-08-09 - Estabilização e organização do backend

### Objetivo

Consolidar o backend local antes do refinamento visual do aplicativo: contexto
mais eficiente, conexão mobile configurável e respostas honestas sobre dados em
tempo real.

### Alterações concluídas

#### Contexto e memória

- Adicionado limite de memórias por caracteres para evitar prompts
  desnecessariamente grandes.
- Seleção de histórico tornada mais relevante, evitando reenviar perguntas
  repetidas ao modelo.
- Memórias essenciais e histórico recente preservados como partes separadas do
  contexto.

#### Configuração mobile

- Removido o endereço IP fixo do código do aplicativo Expo.
- URL da API passou a ser definida por `EXPO_PUBLIC_API_URL` no `.env`.
- Criado `.env.example` como modelo de configuração.
- `.env` adicionado ao `.gitignore`, mantendo o IP local fora do Git.
- Removido arquivo de configuração duplicado do aplicativo.

#### Respostas mais confiáveis

- Reforçada no `SYSTEM_PROMPT` a regra de não inventar fatos.
- Perguntas conceituais continuaram sendo respondidas normalmente.
- Criada proteção determinística para perguntas que exigiam dados atualizados:
  - clima e tempo;
  - notícias;
  - preços e cotações;
  - horários;
  - placares e resultados;
  - trânsito.
- Essas perguntas deixaram de chamar o Ollama. A Sky respondia rapidamente:

  > Não consigo consultar informações atualizadas em tempo real agora — tô sem
  > internet kkk.

- Conversas gerais, informais e assuntos variados permaneceram livres; não foi
  criada censura por tema.

### Validações realizadas

- Conexão celular → API local testada pela rede Wi-Fi.
- Memória confirmada no aplicativo:
  `planeta_imaginario_favorito = Lumina`.
- Pergunta conceitual sobre API respondida normalmente pelo modelo.
- Pergunta sobre clima bloqueada antes do Ollama, com métricas do modelo em
  `null` e resposta em aproximadamente 21 ms.
- Testes automatizados: **29 testes aprovados**.
- `python3 -m py_compile api.py app/*.py` — **OK**.
- `git diff --check` — **OK**.

### Commits relevantes

- `cc9c993` — `feat: limita memorias por caracteres`;
- `a026e79` — `feat: evita respostas inventadas`;
- `db577a1` — `feat: bloqueia consultas em tempo real`;
- `12568ed` *(Sky Mobile)* — `chore: cria estrutura inicial do Sky Mobile`.

### Estado ao final da fase

- Backend local: FastAPI + SQLite + Ollama.
- Modelo: `llama3.2:1b`.
- Limite de geração: 80 tokens.
- Histórico recente: até 4 mensagens relevantes.
- API mobile configurável por ambiente.
- Troca futura para outro modelo Ollama concentrada na configuração `MODEL`.

### Próxima fase definida naquele momento

**Fase 4 — refinamento visual do Sky Mobile:** interface de chat minimalista e
presença visual da Sky.

---

## [0.9.0] - 2026-08-09 - Otimização de contexto e memórias

### Contexto e memória

- Inicializado o repositório Git local do backend e criados commits pequenos
  para cada etapa da otimização.
- Memórias passaram a ser selecionadas por relevância antes de serem enviadas
  ao Ollama.
- Histórico passou a ser selecionado pelo assunto da pergunta atual, evitando
  que conversas antigas e sem relação contaminassem a resposta.
- Perguntas repetidas deixaram de reutilizar respostas antigas com os mesmos
  tokens relevantes.
- Criadas respostas determinísticas para perguntas factuais diretas com uma
  única memória relevante.
  - Exemplo: `Qual é meu planeta imaginário favorito?` passou a responder
    `Lumina` diretamente pelo backend.
  - Esse caminho não chamava o Ollama, não enviava contexto e evitava
    alucinações do modelo pequeno.
- Criados limites de contexto em caracteres:
  - `MEMORY_CONTEXT_CHAR_LIMIT = 400`;
  - `HISTORY_CONTEXT_CHAR_LIMIT = 600`.
- Os limites passaram a preservar memórias e pares de conversa completos;
  nenhuma pergunta ou resposta era cortada no meio.
- Quando não havia memória relevante, a mensagem vazia de memórias deixou de
  ser enviada ao modelo.
- O `SYSTEM_PROMPT` foi reduzido de 1031 para 774 caracteres e reforçado para
  priorizar fatos confirmados.

### Telemetria de contexto

- Adicionado o objeto `contexto` à resposta normal de `POST /chat`.
- A telemetria passou a informar:
  - caracteres do prompt do sistema;
  - caracteres das memórias;
  - caracteres e quantidade de mensagens do histórico;
  - caracteres da pergunta atual;
  - total de caracteres enviados ao modelo.
- `desempenho.tokens_prompt` continuou sendo a contagem total exata fornecida
  pelo Ollama.
- A separação por componente foi registrada em caracteres, pois o Ollama não
  fornecia a contagem de tokens de cada mensagem individualmente.

### Resultados medidos

- Antes da otimização, um teste chegou a 577 tokens de contexto.
- Com memória relevante enviada ao modelo, o contexto caiu para 283 tokens.
- Em pergunta aberta sem memória nem histórico relacionado, o contexto ficou em
  246 tokens e 791 caracteres.
- Em conversa com um par de histórico relacionado, foram enviados 355
  caracteres de histórico, dentro do limite de 600 caracteres.
- Em consulta direta de memória, o backend respondeu corretamente sem chamar o
  Ollama:
  - 0 tokens de prompt;
  - 0 caracteres enviados ao modelo;
  - aproximadamente 15,6 ms no teste inicial e 20,2 ms na validação final.

### Validação técnica

- `venv/bin/python -m unittest discover -s tests -v` — **21 testes
  aprovados**.
- `venv/bin/python -m py_compile api.py app/*.py` — **OK**.
- `git diff --check` — **OK**.
- Testes reais confirmaram:
  - filtragem de memória e histórico;
  - exclusão de histórico repetido;
  - orçamento de memória e histórico;
  - telemetria de contexto;
  - resposta factual direta sem Ollama.

---

## [0.8.0] - 2026-08-07 - Memórias no mobile e telemetria do backend

### Tela de memórias no aplicativo

- Criada a tela `app/(tabs)/memorias.tsx`.
- Adicionado botão acessível **Memórias** no cabeçalho do chat.
- A nova tela passou a consultar as memórias salvas usando `GET /memorias`.
- Cada memória passou a mostrar:
  - categoria;
  - chave formatada;
  - valor salvo.
- Adicionado botão para recarregar a lista manualmente.
- Criados estados de carregamento, erro e lista vazia.
- Adicionada exclusão individual de memória com confirmação.
- A exclusão passou a usar `DELETE /memorias/{chave}`.
- Após apagar uma memória, a lista era atualizada imediatamente, sem reiniciar o
  aplicativo.
- A tela usava a mesma configuração de endereço da API existente em
  `config/api.ts`.
- Mantido o tema escuro azul da interface da Sky.

### Correção de navegação

- Corrigido o retorno da tela de memórias para o chat.
- Antes, a tela usava `router.replace('/')`, criando uma nova instância do
  chat e fazendo as mensagens desaparecerem ao voltar.
- A navegação foi alterada para `router.back()`.
- O fluxo passou a ser:
  - chat abre Memórias com `router.push('/memorias')`;
  - Memórias retorna com `router.back()`;
  - conversa atual permanece preservada.

### Medição de desempenho do backend

- Adicionada medição detalhada de desempenho ao endpoint `POST /chat`.
- A resposta da API passou a incluir o objeto `desempenho`.
- Métricas disponibilizadas:
  - `ollama_total_ms`;
  - `ollama_carregamento_ms`;
  - `tokens_prompt`;
  - `tokens_gerados`;
  - `tempo_geracao_ms`;
  - `tokens_por_segundo`;
  - `tempo_total_ms`.
- As métricas passaram a usar `time.perf_counter_ns()`.
- Quando o Ollama não informava alguma métrica, o campo retornava `null` sem
  quebrar a API.
- Comandos de memória continuaram funcionando e retornavam métricas do Ollama
  como `null`.

### Resultado das medições

- Primeiro teste, com o modelo sendo carregado:
  - aproximadamente 20 segundos no total;
  - mais de 10 segundos usados no carregamento inicial.
- Com o modelo já carregado, respostas curtas ficaram entre aproximadamente 3 e
  6 segundos.
- Teste de resposta longa:
  - 152 tokens gerados;
  - aproximadamente 28,77 segundos no total;
  - velocidade de aproximadamente 5,61 tokens por segundo.
- O processo `llama-server` utilizou cerca de 1,5 GB de RAM.
- O modelo usou intensamente a CPU durante a geração, comportamento esperado
  pela execução local.

### Limite de tamanho das respostas

- Criada a constante `MAX_OUTPUT_TOKENS = 80` em `app/config.py`.
- O limite passou a ser enviado ao Ollama com
  `options={"num_predict": MAX_OUTPUT_TOKENS}`.
- A Sky passou a gerar no máximo 80 tokens por resposta.
- Prompt principal, memórias, SQLite, endpoints e frontend foram preservados.

### Comparação após o limite

- Antes do limite:
  - 152 tokens;
  - aproximadamente 28,77 segundos.
- Depois do limite:
  - 80 tokens;
  - aproximadamente 21,39 segundos;
  - aproximadamente 5,31 tokens por segundo.
- O limite foi respeitado corretamente.
- Parte do tempo restante vinha da leitura do contexto, que chegou a 577 tokens
  no teste.

### Validação técnica

- `npx tsc --noEmit` — **OK**.
- `git diff --check` — **OK**.
- `venv/bin/python -m py_compile api.py app/*.py` — **OK**.
- `venv/bin/python -m unittest discover -s tests -v` — **10 testes
  aprovados**.
- Testes reais confirmaram:
  - tela de memórias;
  - exclusão de memórias;
  - preservação da conversa ao voltar ao chat;
  - métricas de desempenho;
  - limite de 80 tokens.

---

## [0.7.0] - 2026-08-05 - Configuração centralizada da API mobile

### Configuração da API

- Removido o IP fixo `10.0.0.105` de `app/(tabs)/index.tsx`.
- Criado `config/api.ts` como ponto único de configuração da URL da API.
- Criado `.env` local com a URL usada no ambiente doméstico:

  ```text
  EXPO_PUBLIC_API_URL=http://10.0.0.105:8000
  ```

- O aplicativo passou a ler `process.env.EXPO_PUBLIC_API_URL` em vez de manter
  o endereço dentro da tela.
- A configuração permitiu trocar IP, porta ou ambiente sem alterar o componente
  principal do chat.
- O `.env` permaneceu local e fora do versionamento.

### Validação

- Bundle Expo iniciado corretamente após a centralização.
- Aplicativo Android continuou alcançando o backend em `0.0.0.0:8000` pela rede
  Wi-Fi.
- Envio e recebimento de mensagens preservados sem mudança no contrato da API.

### Marco

- 🔌 A conexão mobile deixou de depender de um endereço gravado diretamente na
  interface e passou a ser configurável por ambiente.

---

## [0.6.0] - 2026-08-04 - Backend modular, documentado e testável

### Visão geral

Esta versão reorganizou o backend sem alterar o contrato da API nem quebrar o
aplicativo Android. O objetivo foi transformar um único arquivo grande em
módulos menores, compreensíveis e testáveis.

### Segurança antes da refatoração

- Criadas cópias de segurança antes da alteração estrutural:
  - `api_backup_antes_refatoracao.py`;
  - `memoria_backup_antes_refatoracao.db`.
- A cópia do banco preservou histórico e memórias para eventual recuperação.
- Um desligamento inesperado do computador ocorreu durante a organização; a
  verificação posterior confirmou que módulos, sintaxe e testes continuavam
  íntegros.

### Arquitetura do backend

- Criada a pasta Python `app/`.
- Configurações movidas para `app/config.py`:
  - modelo `llama3.2:1b`;
  - caminho do banco;
  - limite do histórico;
  - prompt de personalidade da Sky.
- Conexão SQLite e criação das tabelas movidas para `app/database.py`.
- Regras de memória movidas para `app/memory.py`:
  - normalização de texto;
  - extração de fatos;
  - proteção contra dados sensíveis;
  - gravação e atualização de memórias;
  - consulta de histórico;
  - comandos de listar e esquecer memórias.
- Chamada ao Ollama movida para `app/assistant.py`.
- Rotas FastAPI e coordenação do fluxo movidas para `app/main.py`.
- O arquivo raiz `api.py` foi reduzido à responsabilidade de expor `app` para o
  Uvicorn.
- O comando de execução foi preservado:

  ```bash
  python -m uvicorn api:app --host 0.0.0.0 --port 8000
  ```

### Corrigido — esquecimento com pontuação

- Encontrado um erro ao testar `Esqueça meu planeta favorito.`.
- A função tratava `favorito.` como se o ponto fizesse parte da palavra e não
  encontrava `planeta_imaginario_favorito`.
- A separação de palavras passou a usar expressão regular, removendo sinais de
  pontuação antes da busca.
- Confirmada a resposta correta: `Certo. Esqueci: Lumina.`.

### Limpeza

- Identificado `app/encontrar_memorias.py`, arquivo duplicado criado durante uma
  tentativa interrompida de correção.
- Confirmado que nenhum módulo dependia dele.
- Arquivo removido após validar que a implementação correta já estava em
  `app/memory.py`.

### Reprodução e documentação

- Criado `requirements.txt` com as dependências diretas usadas naquele momento:
  - `fastapi==0.140.0`;
  - `uvicorn==0.51.0`;
  - `ollama==0.6.2`.
- Criado `README.md` do backend com:
  - tecnologias;
  - estrutura de pastas;
  - responsabilidade de cada módulo;
  - instalação;
  - execução;
  - rotas da API;
  - funcionamento da memória;
  - limitações conhecidas;
  - comando dos testes.

### Testes automatizados

- Criada a pasta `tests/` e o arquivo `tests/test_memory.py`.
- Os testes passaram a usar SQLite temporário, sem alterar `memoria.db` real.
- Criados e aprovados 10 testes:
  - salvar nome;
  - salvar gosto;
  - salvar curso;
  - salvar objetivo;
  - salvar projeto;
  - salvar item favorito;
  - atualizar memória sem duplicar;
  - esquecer memória seletiva com ponto final;
  - esquecer todas as memórias;
  - impedir armazenamento de dado sensível.

  ```text
  Ran 10 tests
  OK
  ```

### Validações finais

- `python -m py_compile api.py app/*.py` — **OK**.
- `GET /health` respondeu `200 OK` com o modelo configurado.
- `GET /memorias` confirmou leitura e escrita no SQLite.
- `POST /chat` confirmou salvamento, recuperação e esquecimento de memória.
- O aplicativo Android voltou a conversar com o backend modularizado.
- Algumas respostas continuaram limitadas pelo `llama3.2:1b`, mas o fluxo
  técnico foi validado.

### Marco

- 🧱 O backend da Sky deixou de ser monolítico e passou a ter arquitetura
  modular, documentação e testes automatizados.

---

## [0.5.0] - 2026-08-04 - Memória essencial estruturada

### Visão geral

Esta versão concluiu a primeira memória estruturada da Sky. O sistema deixou de
usar somente mensagens antigas como se fossem memória e passou a separar o
histórico recente dos fatos importantes sobre Kunh.

### Memória essencial

- Criada automaticamente a tabela SQLite `memorias` em `memoria.db`.
- Cada informação passou a ser armazenada em três partes:
  - `categoria`: identidade, preferência, estudo, projeto ou objetivo;
  - `chave`: identificador único, como `nome_usuario` ou
    `planeta_imaginario_favorito`;
  - `valor`: informação fornecida por Kunh, como `Lumina`.
- Adicionados `criado_em` e `atualizado_em` para acompanhar criação e
  modificação.
- Criado sistema de atualização por chave, substituindo valores antigos em vez
  de duplicá-los.
- Adicionadas regras locais em Python para reconhecer:
  - nome do usuário;
  - gostos e preferências;
  - itens favoritos;
  - curso ou área de estudo;
  - projeto atual;
  - objetivo principal;
  - pedidos explícitos com “guarde”, “lembre” ou “memorize”.
- Adicionada proteção básica contra armazenamento de senhas, tokens, CPF,
  cartão, CVV, PIN, chaves privadas e códigos de segurança.
- Criada a tabela `configuracoes` para controles internos da API.

### Controle das memórias

- Criado o comando `O que você sabe sobre mim?`.
- Criado o comando `Esqueça...`, que procura e remove somente a memória
  mencionada.
- Criado comando para esquecer todas as informações essenciais.
- Criado `GET /memorias` para inspeção em JSON.
- Criado `DELETE /memorias/{chave}` para remoção específica.
- Criado `GET /health` para confirmar a disponibilidade da API e o modelo em
  uso.

### Qualidade da conversa

- Histórico recente e memórias essenciais passaram a ter funções diferentes:
  - histórico mantém o contexto das últimas mensagens;
  - `memorias` mantém fatos importantes por longo prazo.
- O histórico enviado ao modelo foi reduzido para quatro conversas.
- Memórias confirmadas passaram a ser enviadas ao Ollama em mensagem separada.
- O prompt da Sky foi reforçado para:
  - responder em português brasileiro;
  - ser acolhedora, curiosa, leve e direta;
  - explicar tecnologia com palavras simples;
  - não inventar fatos ou capacidades;
  - responder diretamente quando uma memória contém a resposta;
  - não transformar fatos comuns em segredos;
  - não pedir que Kunh adivinhe algo já conhecido.
- Temperatura ajustada para `0.2`.
- Tamanho máximo esperado ajustado com `num_predict: 220`.
- `POST /chat` permaneceu compatível com o aplicativo.
- A resposta passou a informar memórias usadas e memórias salvas na mensagem.

### Migração e preservação de dados

- A tabela antiga `conversas` foi preservada.
- Na primeira inicialização, perguntas antigas foram analisadas para recuperar
  fatos úteis já informados.
- Criado o marcador `historico_inicio` para arquivar logicamente respostas
  antigas.
- Respostas antigas permaneceram no banco, mas deixaram de ser enviadas como
  contexto ativo.
- O isolamento impediu que respostas evasivas antigas ensinassem a Sky a repetir
  frases como “não vou dizer agora”.

### Testes realizados

- Confirmada a criação das novas tabelas sem destruir o banco existente.
- Confirmado o reconhecimento de
  `Meu planeta imaginário favorito se chama Lumina`.
- Confirmado o uso da memória essencial na pergunta sobre o planeta favorito.
- Confirmada a listagem por `O que você sabe sobre mim?`.
- Confirmada a remoção seletiva por `Esqueça meu planeta favorito`.
- Confirmado que o histórico antigo permanecia arquivado e fora do contexto.
- Confirmados pelo Android os fluxos de conversa, memória e esquecimento.

### Corrigido

- Corrigido o comportamento em que a Sky lembrava de `Lumina`, mas evitava
  responder diretamente.
- Separadas memória de longo prazo e conversa recente.
- Reduzida a influência de respostas antigas de baixa qualidade.
- Evitada duplicação quando uma memória era atualizada.

### Limitações conhecidas naquele momento

- Extração baseada em regras; frases muito diferentes podiam não ser
  reconhecidas.
- `llama3.2:1b` ainda podia produzir respostas simples ou imprecisas.
- LLM e banco executavam no PC; o celular dependia da mesma rede local.
- Comunicação por HTTP local, sem autenticação.

### Marco

- 🧠 A Sky passou a possuir memória essencial estruturada, editável e separada
  do histórico — Fase 2 concluída.

---

## [0.4.0] - 2026-08-02 - Primeiro protótipo mobile conectado

### Visão geral

Esta versão criou o primeiro protótipo mobile funcional e conectou o aplicativo
Android ao cérebro local executado no PC.

### Ambiente de desenvolvimento

- Identificado que o terminal estava usando `/bin/sh`.
- Descoberto que o NVM existia em `/home/w/.nvm`, mas não era carregado pelo
  `sh`.
- Confirmado que `.bashrc` já possuía a configuração para carregar `nvm.sh`.
- Terminal trocado para Bash com `exec /bin/bash`.
- Ferramentas confirmadas:
  - Node.js `v22.23.1`;
  - npm `10.9.8`;
  - npx `10.9.8`.
- Registrado que novos terminais deveriam usar Bash para disponibilizar Node,
  npm e npx.

### Expo e recriação do projeto mobile

- O primeiro projeto Expo SDK 57 foi verificado com `npx expo-doctor`.
- Dependências incompatíveis foram corrigidas até `20/20 checks passed`.
- Identificada incompatibilidade entre aquele projeto e a versão do Expo Go
  disponível no Android.
- Uma tentativa manual de rebaixamento gerou conflitos entre Expo Router, React
  e React Native.
- O projeto inconsistente foi descartado e recriado do zero.
- Recriado `/home/w/sky-mobile` com Expo, React Native, TypeScript e Expo Router
  em versões compatíveis.
- Confirmado o primeiro bundle Android com
  `node_modules/expo-router/entry.js`.
- Confirmada a abertura da tela inicial no Expo Go.

### Backend local

- Confirmado o modelo Ollama `llama3.2:1b`, com aproximadamente 1,3 GB.
- Confirmado o ambiente virtual Python em `/home/w/sky-companion/venv`.
- Criada e executada a API FastAPI pelo Uvicorn.
- A API passou a escutar em `0.0.0.0:8000`.
- Testado `POST /chat` com `curl` em `127.0.0.1:8000`.
- Recebidos `HTTP 200` e resposta real do modelo.
- Confirmado que perguntas e respostas eram salvas em `conversas` no
  `memoria.db`.
- Verificado o esquema inicial: `id`, `pergunta` e `resposta`.

### Interface mobile

- Tela padrão do Expo substituída pela primeira interface oficial do Beta.
- Criado cabeçalho da Sky com nome, conexão e selo `BETA`.
- Criada área visual de identidade com o símbolo `S`.
- Criada a apresentação “Sua companheira de jornada”.
- Criada área rolável de mensagens.
- Criados estilos distintos para Kunh e Sky.
- Criado campo `Converse com a Sky...` e botão de envio.
- Adicionados estados visuais para conexão e processamento.
- Mantido o tema escuro azul como identidade inicial.

### Conexão celular → PC

- Identificado o endereço local `10.0.0.105`.
- Aplicativo configurado inicialmente para
  `http://10.0.0.105:8000/chat`.
- Confirmado que celular e PC estavam na mesma rede Wi-Fi.
- Confirmado o fluxo aplicativo → FastAPI → Ollama → aplicativo.
- Rodapé passou a indicar `Ollama local • llama3.2:1b`.
- Cabeçalho passou a indicar `Cérebro local conectado`.

### Personalidade inicial

- Adicionado prompt definindo a Sky como companheira digital de Kunh.
- Português brasileiro definido como idioma principal.
- Definido comportamento acolhedor, curioso, simples e direto.
- Adicionadas orientações para ensinar programação, software, IA e bancos de
  dados.
- Adicionada regra de não inventar memórias ou capacidades.

### Testes realizados

- Mensagem testada diretamente pelo terminal com `curl`.
- Última conversa conferida no SQLite.
- API testada pelo endereço local do PC.
- Envio real testado pelo aplicativo Android.
- Histórico recente testado com `estrela azul 42`.
- Preferência neutra testada com o nome `Lumina`.

### Problemas encontrados e decisões

- React Native DevTools não abriu devido ao sandbox do VS Code Flatpak; isso não
  impediu o funcionamento.
- O histórico simples repetia informações, respostas ruins e recusas
  desnecessárias.
- Decidido separar memória essencial e histórico na versão seguinte.
- Avisos do npm foram registrados; `npm audit fix --force` não foi usado para
  evitar alterações incompatíveis.

### Marco

- 📱 Primeira conversa real no celular com o modelo executando no PC — protótipo
  mobile conectado concluído.

---

## [0.3.0] - 2026-07-24 - Primeira mente local da Sky

### Adicionado

- Pasta `sky-companion` criada no Linux Mint.
- Ambiente virtual Python configurado em `venv`.
- Ollama instalado em modo CPU-only.
- Modelo `llama3.2:1b` baixado e testado com `ollama run`.

### Marco

- 🎉 Primeira resposta da mente da Sky recebida no terminal — Fase 1 do
  roadmap concluída.

---

## [0.2.0] - 2026-07-24 - Organização do planejamento

### Adicionado

- `CURRENT_STATE.md` criado como ponto único de acompanhamento do estado atual.

### Alterado

- `CRONOGRAMA_ESTUDOS.md` reorganizado em fases sequenciais, evitando cinco
  assuntos densos na mesma semana.
- Manifesto de aprendizado dividido por fases, substituindo uma lista única de
  19 áreas.
- `IDEIA_SKY_COMPANION.md` consolidado em uma única visão.
- Experiência completa com animações e skins registrada como destino final, não
  como requisito do primeiro protótipo.
- Indicador de fase atual do `ROADMAP.md` transferido para `CURRENT_STATE.md`.

---

## [0.1.0] - 2026-07-23 - Fundação do Projeto Sky

### Adicionado

- Definição da filosofia do projeto e do manifesto de aprendizado.
- Ajuste do foco estratégico para desenvolvimento **mobile**.
- Estruturação do sistema de gerenciamento de foco com documentos Markdown.
- Planejamento da arquitetura inicial:

  ```text
  PC como servidor de testes → migração para execução mobile nativa
  ```

### Marco

- 🌌 Criada a fundação técnica, narrativa e educacional do Projeto Sky.
