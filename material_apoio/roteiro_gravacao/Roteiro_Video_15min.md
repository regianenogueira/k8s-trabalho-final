# Roteiro de gravação: vídeo de 15 minutos

Acompanha `slides_video/index.html` (29 slides). 
Fale com as próprias palavras: o texto é um guia. `[ação]` não é lido.

São cerca de 1740 palavras, cerca de 116 por minuto. Só o ensaio cronometrado confirma a duração. Se passar, corte frases dos slides 2, 21, 22 e 23.

Para gravar em duas telas, use `roteiro_slides.html` e o botão **Abrir slides**: os dois avançam juntos.

## Abertura (0:00 a 2:00)

**1 · Capa · 0:00–0:30**
> Olá, sou Regiane Lopes, e vou apresentar o trabalho que fiz com Mateus Silva.  
> Vamos apresentar boas práticas de Kubernetes em três momentos: o Dia 0, que é o design; o Dia 1, a instalação; e o Dia 2, a manutenção.  
> Em cada um, falamos de seis temas e dizemos se a recomendação vale para on-premises, para cloud ou para ambos.  
> Nosso estudo de caso é o Guess Game.  
> Em cada ponto, partimos de uma pergunta e terminamos com uma recomendação.

**2 · Guess Game antes · 0:30–1:15**
`[aponte o desenho da esquerda para a direita]`
> Este é o Guess Game que montamos com Docker Compose.  
> É um único host, com um NGINX na entrada, três réplicas do backend e um Postgres com volume local.  
> E ele funciona. Só a porta 8080 fica exposta, e atualizamos o Postgres da versão 16 para a 16.4 sem perder dados.  
> Mas há limites.  
> Se o host cai, tudo cai. O NGINX e o banco são pontos únicos de falha.  
> Quando o banco é recriado, o backend não reconecta sozinho.  
> E a senha fica em texto puro no arquivo .env.

**3 · Guess Game depois · 1:15–2:00**
`[entrada, cluster, plataforma]`
> E é assim que ele ficaria na nossa proposta.  
> Atenção: é um desenho, ainda não implantamos.  
> A entrada passa a ser pela Gateway API.  
> O cluster tem três nós de control plane, e os workers ficam em três zonas.  
> O Guess Game ganha o próprio namespace, ao lado de outros produtos.  
> Em volta, fica a plataforma comum: GitOps, registry, métricas, backup e cofre de segredos.  
> As etiquetas mostram o que cada peça substitui.  
> Vamos voltar a essa imagem ao longo das três fases.

## Dia 0: design (2:00 a 5:20)

**4 · Abertura do Dia 0 · 2:00–2:20**
> Começamos pelo Dia 0.  
> É tudo o que se decide antes de o cluster existir, porque mudar depois custa caro.

**5 · Rede · 2:20–2:55**
> **Primeiro tema, rede: como o tráfego entra, e quem pode falar com quem?**  
> Hoje temos duas redes Docker e um único NGINX.  
> Primeiro, planejamos os endereços, sem sobrepor a rede da empresa.  
> Na rede do cluster, recomendamos o Calico, maduro e forte em NetworkPolicy. O Cilium exige mais aprendizado.  
> Na entrada, escolhemos a Gateway API em vez do Ingress: ela é portável e permite canary.  
> Em cloud, atenção ao tamanho da sub-rede.

**6 · Armazenamento · 2:55–3:30**
> **Armazenamento: quanto dado podemos perder, e onde o banco vai rodar?**  
> Hoje é um volume no próprio host, sem backup.  
> Antes de escolher a solução, definimos dois números.  
> O RPO, que é quanto dado aceitamos perder. E o RTO, que é quanto tempo aceitamos ficar parados.  
> Como exemplo, quinze minutos e uma hora.  
> On-premises, usamos um operador no cluster com Longhorn: mais controle, mas mais trabalho.  
> Em cloud, banco e disco gerenciados: mais simples, mas dependemos do provedor.

**7 · Manutenibilidade · 3:30–3:55**
> **Manutenibilidade: como trocar nós e versões sem improviso?**  
> A regra é ficar em versões suportadas, com calendário e responsável definidos.  
> On-premises, trocamos um nó por vez, com cordon e drain.  
> Em cloud, usamos node pools. É mais rápido, mas pagamos dois pools durante a troca.  
> Isso segue a política de version skew do Kubernetes.

**8 · Disponibilidade · 3:55–4:20**
> **Disponibilidade: o que continua no ar se cair um nó, ou uma zona inteira?**  
> Propomos 99,9%, cerca de 43 minutos fora do ar por mês.  
> Para isso: três nós de control plane, workers em várias zonas, folga de um nó e taints para isolar o banco.  
> O preço é ter mais máquinas.

**9 · Permissões · 4:20–4:50**
> **Permissões: quem acessa o cluster, e onde ficam os segredos?**  
> Hoje, quem acessa o host controla tudo.  
> Recomendamos login corporativo e um namespace para cada produto.  
> Para os segredos, o External Secrets, que lê de um cofre.  
> O Secret nativo é mais simples, mas, sem criptografia em repouso, fica apenas codificado em base64.  
> E um detalhe importante: namespace não isola a rede. Quem faz isso é a NetworkPolicy.

**10 · Implantação · 4:50–5:20**
> **Implantação: como criar o cluster e empacotar todos os produtos do mesmo jeito?**  
> Para empacotar, escolhemos o Helm, pelos templates e pelo ecossistema. O Kustomize é mais simples, porém menos flexível.  
> O cluster é criado como código: kubeadm on-premises, e Terraform com serviço gerenciado em cloud.  
> Assim, o ambiente pode ser recriado e revisado.  
> E separamos desenvolvimento, homologação e produção.

## Dia 1: instalação (5:20 a 8:15)

**11 · Abertura do Dia 1 · 5:20–5:35**
> No Dia 1, o cluster nasce.  
> É o que precisa estar pronto para a primeira aplicação subir.

**12 · Rede · 5:35–6:00**
> **Na rede: como expor a aplicação com segurança?**  
> Instalamos o Gateway, com certificados automáticos pelo cert-manager.  
> Depois, aplicamos o default-deny, que bloqueia tudo, e liberamos só o caminho necessário, além do DNS.  
> Só o frontend fica exposto. Backend e banco ficam internos.

**13 · Armazenamento · 6:00–6:25**
> No armazenamento, o Postgres vira um StatefulSet com volume persistente.  
> O volume é criado na mesma zona do Pod, e só um Pod pode usá-lo.  
> A política Retain evita apagar o disco por engano.  
> E o Velero leva o backup para fora do cluster, porque snapshot no mesmo lugar não é backup.

**14 · Manutenibilidade · 6:25–6:45**
> Sobre manutenibilidade: métricas, logs e alertas entram desde o primeiro deploy.  
> As quotas por namespace impedem que um produto consuma os recursos dos outros.  
> Sem métricas, não dá para saber se uma atualização deu certo.

**15 · Disponibilidade · 6:45–7:15**
> **Disponibilidade: como o cluster sabe se a aplicação está saudável?**  
> Usamos três probes. A startup protege a inicialização, a readiness controla o tráfego, e a liveness reinicia o container.  
> Liveness e readiness usam endpoints diferentes.  
> Para escalar, o HPA vai de duas a seis réplicas. O VPA fica apenas recomendando valores.  
> E o PDB, junto com a distribuição entre zonas, protege a aplicação durante a manutenção.

**16 · Permissões · 7:15–7:45**
> Permissões: cada pessoa e cada Pod faz somente o necessário.  
> RBAC sem cluster-admin, ServiceAccount própria e os Pod Security Standards.  
> Para admissão, recomendamos as políticas nativas com CEL, que dispensam o webhook do Kyverno ou do Gatekeeper.  
> Também protegemos o API Server, o etcd e o kubelet, e validamos tudo com o CIS Benchmark.

**17 · Implantação · 7:45–8:15**
> **Implantação: como uma versão chega ao cluster?**  
> Pelo Git.  
> A esteira publica a imagem com uma tag fixa, e o Argo CD sincroniza o cluster.  
> Escolhemos o Argo pela interface, que ajuda várias equipes. O Flux é mais leve, mas não tem interface nativa.  
> A instalação segue uma ordem: cluster, rede, armazenamento, gateway, observabilidade, Argo CD e, por fim, as aplicações.

## Dia 2: manutenção (8:15 a 13:40)

**18 · Abertura do Dia 2 · 8:15–8:30**
> Chegamos ao Dia 2: manter tudo funcionando.  
> É o bloco em que vamos nos demorar mais, principalmente na atualização.

**19 · Rede · 8:30–8:50**
> **Na rede, a pergunta é: como perceber uma falha antes do usuário?**  
> Criamos alertas para o CoreDNS e para certificados perto de vencer.  
> Revisamos as NetworkPolicies a cada novo fluxo.  
> E o CNI é atualizado primeiro em homologação, porque um erro ali afeta todos os produtos.

**20 · Armazenamento · 8:50–9:15**
> **No armazenamento: o backup realmente restaura?**  
> Backup só vale se o restore for testado, então ensaiamos periodicamente.  
> Isso inclui os volumes e também o etcd, quando o control plane é nosso.  
> Acompanhamos o espaço em disco.  
> E o upgrade major do Postgres é feito com dump e restore, ou pelo operador.

**21 · Camadas de atualização · 9:15–10:00**
`[percorra a tabela linha a linha]`
> **Agora, a parte mais importante: o que se atualiza, e qual é o risco?**  
> Atualizar não é uma coisa só. São quatro camadas.  
> Primeira, o cluster: o risco é uma API removida.  
> Segunda, os addons, como CNI e CSI: se quebram, afetam todos os produtos.  
> Terceira, as aplicações: o risco é uma regressão.  
> E quarta, os dados: aqui a perda pode ser irreversível.  
> No Guess Game, cluster e addons são camadas novas. Aplicação e dados são as que já atualizávamos pelo arquivo .env.  
> Separando assim, sabemos o que testar e como voltar em cada caso.

**22 · Sequência do upgrade · 10:00–10:50**
`[aponte os oito passos]`
> **E em que ordem atualizar?** São oito passos.  
> Um: preparar, lendo as notas de versão.  
> Dois: proteger, com backup.  
> Três: testar em desenvolvimento e homologação.  
> Quatro: atualizar o control plane antes dos workers.  
> Cinco: atualizar os workers, um nó por vez, com cordon e drain.  
> Seis: atualizar os addons.  
> Sete: validar com métricas.  
> E oito: registrar o que aprendemos.  
> A regra é avançar uma versão menor por vez.  
> No Compose, sentimos isso na prática: ao recriar o banco, o backend passou a dar erro até ser reiniciado.  
> No Kubernetes, a readiness e o PDB ajudam a manter o serviço no ar durante a troca.  
> E, se a validação falhar, paramos ali.

**23 · Estratégia de deploy · 10:50–11:50**
`[esta é a principal decisão: falem com calma]`
> **Essa é a nossa principal decisão: como atualizar sem derrubar o serviço?**  
> Comparamos quatro estratégias.  
> No Recreate, para tudo e sobe a versão nova. É simples, mas há indisponibilidade. É o que acontece hoje no Compose.  
> No Rolling update, os Pods são trocados aos poucos. Os antigos só saem quando os novos ficam prontos.  
> No Blue/Green, a versão nova sobe ao lado da antiga. A volta é imediata, mas os recursos dobram.  
> E no Canary, só uma parte do tráfego, por exemplo dez por cento, vai para a versão nova.  
> Recomendamos o Rolling como padrão, e o Canary nos produtos críticos.  
> No Rolling, as duas versões convivem por um tempo, então precisam ser compatíveis. Para voltar, usamos o rollout undo.  
> No Canary, a Gateway API divide o tráfego. Começamos com pouco, observamos erros e latência, e só então aumentamos.  
> Por isso a observabilidade foi instalada no Dia 1.

**24 · Rollback e padronização · 11:50–12:25**
> **E se der errado, como voltar?**  
> Na aplicação, usamos o rollout undo ou o git revert.  
> Nos addons, voltamos para a versão anterior do chart, já testada.  
> Já o cluster normalmente não volta, e os dados também não. Por isso, o restore precisa ter sido testado antes.  
> Para padronizar, todos os produtos usam um chart-modelo, um calendário de upgrade e um responsável por componente.

**25 · Disponibilidade · 12:25–12:50**
> Disponibilidade se prova testando.  
> Derrubamos Pod, nó e zona, primeiro em homologação.  
> Por exemplo: ao matar um Pod do backend, o ReplicaSet deve criar outro sozinho.  
> Também revisamos o SLO e criamos alertas por erro e latência.  
> No Compose, testamos cinco falhas à mão. Aqui, isso vira rotina.

**26 · Permissões · 12:50–13:15**
> Em permissões, o problema é que os acessos se acumulam.  
> Por isso, auditamos o RBAC e tiramos o acesso de quem saiu.  
> Rotacionamos senhas e certificados pelo cofre.  
> E escaneamos as imagens, fixando a versão pelo digest.  
> No Compose, trocar a senha significava editar o arquivo e recriar os containers.

**27 · Implantação · 13:15–13:40**
> Na implantação, cada mudança é um pull request.  
> Ela passa por desenvolvimento, homologação e produção.  
> Para voltar, basta um git revert.  
> E um catálogo mostra qual versão está rodando em cada produto, e quem é o responsável.

## Fechamento (13:40 a 15:00)

**28 · Três prioridades · 13:40–14:30**
> Para concluir: se pudéssemos fazer só três coisas, seriam estas.  
> Primeiro, backup com restore testado. Sem ele, nenhum upgrade é seguro.  
> Segundo, atualizar em camadas, uma versão por vez.  
> Terceiro, padronizar e automatizar, com chart-modelo, GitOps, políticas de admissão e default-deny.  
> No Guess Game, isso transforma um processo manual, em um único host, em um processo repetível e reversível.

**29 · Fontes · 14:30–15:00**
> Nossas principais fontes são a documentação oficial do Kubernetes, da Gateway API, do Helm e do Argo CD.  
> A lista completa está na tela e no PDF.  
> Obrigada por acompanharem a nossa proposta!
