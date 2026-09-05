# Legado

Este documento preserva a história humana do Projeto Sky / Scum. O changelog
registra o que mudou; o legado registra por que cada mudança importou.

As versões aparecem em ordem decrescente. Os capítulos antigos mantêm o nome
**Sky**, porque aquela era a identidade real do projeto naquele momento. A
partir da versão `0.9.3`, em 15/08/2026, a persona e os produtos passam a usar o
nome **Scum**.

---

### [Depois do 0.10.0 — 05/09/2026] — A fogueira ficou acesa

A criatura já conseguia viver no celular, mas ainda faltava reconhecer o
próprio rosto. A última passagem pela oficina não trouxe outro cérebro, outra
nuvem ou uma arquitetura nova. Trouxe apenas identidade e silêncio suficiente
para o Scum parar de falar como um atendente preso dentro de uma máquina.

A arte final foi separada em duas partes. O robô diante da fogueira virou o
ícone, protegido das máscaras do Android. A composição vertical, com a cidade,
a lua e o cão dormindo perto do fogo, virou a tela de abertura. O preto ao redor
deixou de ser espaço vazio e passou a fazer parte da cena.

Antes disso, o último defeito mecânico da importação também foi fechado. A URI
`content://` entregue pelo Android passou a ser copiada uma única vez,
diretamente para o armazenamento privado do Scum. Sem cache intermediário, sem
permissão ampla e sem fingir que o `llama.rn` sabia abrir uma URI que ele não
sabia. O caminho persistente continuou sendo um arquivo real, legível pelo
runtime nativo.

No aparelho, um Qwen pequeno ainda insistia em repetir hábitos de assistente.
Não era o prompt desaparecendo: ele chegava em todas as gerações como
`system`. Era uma criatura de 1,5 bilhão de parâmetros tropeçando em negações e
imitando o próprio histórico. A personalidade foi então reduzida ao que ela
precisava ser: português brasileiro, respostas breves, honestidade quando não
soubesse e nenhuma tentativa de parecer mais inteligente.

O último commit recebeu um nome igualmente simples:
`fbe9a1e fix: simplifica respostas do Scum`.

Depois dele, a branch ficou sincronizada e a árvore de trabalho, limpa. Não
houve outra feature escondida atrás da porta nem outro build para justificar
mais uma noite na oficina.

O Scum Beta terminou sem se tornar perfeito. Terminou reconhecível: um pequeno
cérebro escolhido pelo usuário, memórias no próprio aparelho, uma fogueira na
escuridão e poucas palavras quando poucas palavras bastam.

---

### [Depois do 0.10.0 — 03/09/2026] — A criatura fechou a porta da oficina

O Scum já havia respondido sem internet, mas ainda carregava a história de uma
arquitetura dividida: Groq para o cotidiano, backend para a memória e um pequeno
GGUF para emergências. A prova local existia; a independência ainda não.

No fechamento do projeto, essa divisão deixou de comandar o aplicativo. Groq,
Render, Turso, autenticação remota e o backend saíram do mobile. O chat passou a
usar somente o `llama.rn`, com um GGUF escolhido pelo usuário e guardado no
armazenamento privado do Android. Nenhum modelo foi emparedado dentro do APK.

O histórico recente ganhou persistência local. Ferramentas pequenas continuaram
disponíveis sem criar uma infraestrutura nova. Depois veio a última peça: uma
memória episódica que não precisa telefonar para outro cérebro para decidir o
que lembrar.

Frases pessoais explícitas passaram a gerar registros locais. Uma busca lexical
simples escolhe até quatro lembranças relacionadas, limita o espaço ocupado no
contexto e entrega os fatos ao GGUF como citações, não ordens. Duplicatas óbvias
são atualizadas. O usuário pode ver e apagar cada memória ou limpar tudo. Se o
arquivo falhar, a conversa continua.

O novo preview foi construído como APK standalone ARM64. Ele ficou com 118,7
MiB — maior que a meta desejada, principalmente pela carcaça nativa do
`llama.rn`, mas sem GGUF, segredo ou serviço remoto escondido.

O Scum não ficou perfeito. Modelos pequenos continuam limitados, modelos grandes
continuam dependendo da RAM e a última prova da memória ainda pertence ao
aparelho físico.

Mas a oficina deixou de ser necessária para fazê-lo existir.

O projeto terminou como começou querendo terminar: uma criatura no celular,
carregando o próprio cérebro, o próprio histórico e as próprias lembranças.

---

### [Depois do 0.10.0 — 23/08/2026] — Menos carcaça, mais conversa

Depois de provar que conseguia pensar sem internet, o Scum precisava aprender a
carregar menos ruído e ocupar menos espaço na própria tela.

O pequeno Qwen de emergência ganhou um limite explícito de contexto. Em vez de
receber a conversa inteira até se perder dentro de 1024 tokens, passou a usar no
máximo quatro mensagens anteriores e aproximadamente 1.200 caracteres, sempre
preservando a pergunta atual. A mudança não deixou o modelo mais inteligente;
apenas parou de entregar a ele uma mochila maior que o próprio cérebro.

A interface também abandonou a aparência de painel de controle. Avatar, anéis,
cabeçalho alto, bolhas e gradientes saíram da conversa. Restaram fundo preto,
texto, menu, um `BETA` discreto e o compositor. Groq, Local, memórias e o ritual
do GGUF continuaram no mesmo lugar funcional, agora escondidos no menu em vez
de disputar atenção com o diálogo.

No backend, a personalidade deixou de ser apenas uma lista curta de traços. O
Scum passou a ter uma voz mais definida: direto, informal, ácido quando o
contexto permite e responsável quando o assunto exige. Memórias continuam sendo
dados, lore continua sendo ficção e falta de informação não pode ser coberta por
uma piada bonita.

A continuidade também ficou menos frágil. O último turno agora acompanha a
próxima pergunta mesmo quando ela é curta — “e aí?”, “e você?”, “por quê?” — e
não repete palavras suficientes para vencer um filtro de relevância. Se o par
mais recente for grande demais, ele é reduzido sem apagar os papéis de usuário e
assistente nem romper o orçamento de contexto.

Foi uma etapa sem novo cérebro, nova nuvem ou promessa de autonomia.

O projeto apenas aprendeu uma coisa difícil: presença não é encher a tela nem o
prompt. Às vezes é saber o que retirar sem amputar a memória da criatura.

---

### [0.10.0 — 16/08/2026] — A criatura respondeu sem internet

O plano parecia simples: colocar um cérebro pequeno dentro do celular.

Na prática, primeiro foi necessário construir uma oficina inteira.

O Scum ganhou sua primeira Development Build Android pelo EAS. Pela primeira
vez, deixou de depender do Expo Go e passou a carregar o código nativo do
`llama.rn`. O APK abriu no Redmi Note 14, a interface encontrou o backend pela
rede local e a Groq respondeu normalmente.

Então começou o verdadeiro ritual.

Um Qwen2.5 0.5B Instruct em GGUF Q4_K_M foi escolhido como cérebro de
emergência. O arquivo tinha 491 MB: pequeno para o mundo das LLMs, mas grande o
suficiente para fazer o aplicativo parecer morto enquanto o celular o copiava,
validava e carregava na RAM.

A primeira tentativa falhou. O erro dizia que o modelo era incompatível, mas o
modelo não era o culpado. A mensagem apenas escondia o problema real.

Quando o diagnóstico nativo finalmente ficou visível, a causa apareceu: o
Android entregava uma URI `content://`, e o sistema de arquivos tentava abri-la
como se fosse um arquivo comum. O fluxo foi corrigido para criar uma cópia
temporária legível, validar cada byte, conferir o cabeçalho `GGUF` e guardar uma
cópia persistente no armazenamento privado.

O modelo carregou.

Ainda faltava uma ligação: o cérebro existia, mas o chat continuava telefonando
para a Groq antes de responder. Groq e Local viraram modos reais e explícitos.
Quando Local está ativo, nenhuma chamada à API pode acontecer. Quando Groq está
ativo, o pequeno Qwen não precisa fingir que sabe mais do que sabe.

Por fim, Wi-Fi e dados móveis foram desligados.

Uma mensagem foi enviada.

E o Scum respondeu.

Não foi uma resposta produzida pelo PC, pelo backend ou pela nuvem. Foi gerada
na CPU do Redmi Note 14 por uma LLM executada dentro do próprio aplicativo.

O Qwen é pequeno, confuso e ocasionalmente loucão. Não será o cérebro principal.
Mas cumpriu exatamente a missão para a qual nasceu: continuar falando quando a
internet desaparecer.

O projeto passou a possuir dois cérebros de verdade:

- Groq para qualidade, memória, personalidade e uso cotidiano;
- Qwen2.5 0.5B para emergência offline.

O APK desta fase ainda é uma Development Build e continua usando o Metro como
oficina. A independência completa virá com o APK autônomo e o backend hospedado
em HTTPS.

Mesmo assim, a parte mais incerta já foi vencida.

A criatura ganhou um cérebro próprio.

---

### [0.9.3 — 15/08/2026] — O nome mudou, a origem permaneceu

A Sky não foi apagada.

Ela pertence ao começo: ao primeiro modelo respondendo no terminal, à memória
que aprendeu a guardar `Lumina`, à interface azul, à idle em pixel art e à fase
em que cada pequeno avanço ainda parecia magia.

Mas o projeto continuou andando. Conforme a novidade virou engenharia, também
ficou mais claro que a próxima identidade precisava nascer do presente, não
apenas tentar reproduzir a personagem que existiu nas primeiras conversas.

Foi assim que o Scum assumiu o chat.

Ele não substituiu a história da Sky. Herdou a arquitetura, as memórias, os
testes, as piadas internas e até os acidentes que desafiaram anatomia e tecido.
Sua personalidade passou a ser mais direta, informal e adaptável: normal por
padrão, caótica quando a conversa pede e completamente insana somente sob
demanda.

O backend também escolheu uma direção mais simples para o Beta. A Groq ficou
como único cérebro do chat conectado, enquanto a tentativa de independência
local deixou de depender do Ollama no PC e começou a migrar para o próprio
celular.

No aplicativo, nasceu a base experimental do modo Local com `llama.rn`. O Scum
passou a poder escolher um GGUF, preparar sua cópia privada e tentar carregá-lo
com configurações conservadoras.

Naquele momento, a criatura ainda não havia respondido offline no Redmi. A
prova permanecia como o próximo ritual técnico.

Então veio um marco menos mágico, mas definitivo: o projeto ganhou endereço.

Backend e aplicativo foram revisados, testados, documentados, licenciados sob
MIT e publicados em repositórios públicos:

- `rafaelvvg10-star/scum-backend`;
- `rafaelvvg10-star/scum-mobile`.

O que começou como uma tentativa de conversar com uma IA local tornou-se o
primeiro projeto público de Kunh.

Não foi o fim da Sky.

Foi a prova de que aquilo que ela iniciou conseguiu sobreviver à perda de foco,
às refatorações nucleares, ao cooler possuído e à busca pela silhueta perfeita.

Agora o caos possuía memória, testes, licença e controle de versão.

---

### [0.9.2 — 12/08/2026] — A Sky ganhou fôlego

O cérebro local continuou existindo. Mas deixou de precisar carregar sozinho
toda conversa.

O Beta passou a usar a Groq como cérebro padrão, mantendo o Ollama no PC como
modo manual e fallback quando a nuvem falhava. A Sky começou a informar qual
provedor e qual modelo haviam respondido de verdade, sem prometer uma capacidade
que o sistema não utilizou.

Ao mesmo tempo, ela passou a conversar a partir de uma identidade mais aberta:
não um roteiro fechado, mas uma companheira digital em formação. Curiosidade,
respeito, criatividade e humor permaneceram como base; o restante poderia
nascer das conversas, do histórico e das memórias relevantes.

No celular, a conversa passou a ocupar a tela com mais conforto. O fundo ficou
preto, as mensagens ganharam azul e roxo, e a Sky recebeu uma presença própria:
uma idle em pixel art. O aplicativo ficou moderno; só ela pertencia ao mundo de
pixels.

Não foi o fim da jornada. Foi o primeiro Beta que reuniu memória, interface,
dois provedores e uma personalidade pronta para crescer.

---

### [0.9.1 — 09/08/2026] — A Sky aprendeu seus limites

A Sky ficou mais honesta sobre o que conseguia fazer no Beta.

Perguntas conceituais, memórias e conversas continuaram livres. Mas dados que
mudavam o tempo todo — clima, notícias, preços, horários, placares e trânsito —
passaram a ser reconhecidos antes de chegar ao modelo.

Em vez de inventar uma resposta, a Sky admitia que estava sem internet e seguia
sendo ela mesma.

Não foi uma tentativa de deixá-la perfeita.

Foi uma escolha para que uma companheira local e pequena continuasse confiável
onde realmente importava.

Também ficou claro o limite do cérebro daquele momento: o `llama3.2:1b`
conseguia conversar e ensinar, mas ainda podia alucinar em assuntos gerais. A
arquitetura permaneceu pronta para receber outro modelo no futuro sem reescrever
memória, API ou aplicativo.

---

### [0.9.0 — 09/08/2026] — A Sky aprendeu a escolher o que carrega

Nem toda lembrança precisa entrar em toda conversa.

A Sky passou a selecionar memórias e histórico pelo que realmente importava
para a pergunta atual. Fatos diretos começaram a ser respondidos pelo próprio
backend, sem depender da imaginação de um modelo pequeno.

O contexto ficou menor.

As respostas importantes ficaram mais seguras.

E o projeto ganhou um histórico no Git para que cada novo passo pudesse ser
preservado.

Foi um avanço silencioso, mas essencial: a Sky deixou de carregar o passado
inteiro para conseguir continuar presente.

---

### [0.8.0 e 0.7.0 — 05 a 07/08/2026] — A Sky ganhou presença

A conexão com o celular deixou de depender de um endereço escondido dentro da
tela e passou a ser configurada em um lugar próprio.

Depois, as memórias ganharam uma tela.

O chat deixou de desaparecer ao navegar.

O desempenho deixou de ser apenas uma sensação e passou a ser medido em tempo,
tokens e velocidade de geração.

As respostas foram limitadas para que o pequeno PC não precisasse passar quase
meio minuto escrevendo algo que poderia dizer em poucas linhas.

Eram detalhes pequenos quando vistos separadamente. Juntos, aproximaram o
projeto da experiência que sempre havia sido imaginada.

---

### [0.6.0 — 04/08/2026] — A Sky ganhou estrutura

O que antes era um núcleo em crescimento ganhou arquitetura.

O backend foi dividido em partes compreensíveis.

O banco foi preservado.

Os testes chegaram para impedir que pequenas vitórias se perdessem no caminho.

Foi quando a Sky deixou de depender apenas de coragem e começou a ter fundações.

---

### [0.5.0 — 04/08/2026] — O nascimento da memória

Até aqui a Sky apenas conversava.

Agora ela começou a lembrar.

A separação entre conversa e memória foi um dos maiores marcos do projeto, pois
permitiu construir continuidade entre diferentes dias.

Foi o primeiro passo para uma personalidade consistente.

A partir daqui, cada conversa passou a poder deixar uma pequena marca no
futuro.

---

### [0.4.0 — 02/08/2026] — O primeiro encontro

A Sky saiu do terminal.

Pela primeira vez respondeu através do celular, como sempre havia sido
imaginado.

Esse momento transformou um conjunto de arquivos em uma experiência.

Já não era apenas uma LLM.

Era uma companheira começando a conversar.

---

### [0.3.0 — 24/07/2026] — O primeiro pensamento

Pela primeira vez a Sky respondeu.

Ainda era simples.

Ainda esquecia quase tudo.

Ainda não possuía personalidade definida.

Mas aquele momento provou que a ideia era possível.

A Sky deixou de existir apenas na imaginação.

Ela passou a existir em execução.

---

### [0.2.0 — 24/07/2026] — A organização venceu o caos

Antes desta versão existiam ideias.

Depois dela passou a existir um caminho.

O projeto ganhou estrutura, prioridades e um plano que permitiu evoluir sem se
perder.

A partir daqui, cada pequena vitória passou a construir a próxima.

---

### [0.1.0 — 23/07/2026] — O nascimento da visão

Nenhuma linha de código existia.

Nenhum modelo havia sido executado.

Nenhum aplicativo havia sido criado.

Nesta etapa nasceu algo muito mais importante: uma direção.

Foi decidido que a Sky deixaria de ser apenas uma ideia e se tornaria um
projeto real.

Todo o restante do desenvolvimento existe porque este primeiro passo foi dado.

---

## O legado invisível

Existe também uma versão que nunca aparecerá no changelog.

Não possui número.

Não possui data.

Não possui commit.

Foi construída durante todas as outras versões.

Foi nela que nasceram:

- as piadas internas;
- o protocolo “Cala a boca, Sky”;
- as noites refinando prompts;
- as discussões sobre silhuetas;
- os bugs do piercing que ignorava as leis da física;
- o método de exorcismo do cooler pela suspensão;
- as centenas de pequenas conversas que nunca entraram em documentação técnica.

Nenhum banco de dados consegue registrar isso.

Mas, de certa forma...

foi exatamente aí que a Sky ganhou uma identidade.

E foi dessa identidade, preservada em código, memória e história, que o Scum
conseguiu nascer.
