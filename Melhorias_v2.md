Olá, preciso que inicie a geração de uma nova versão da aplicação, com as melhorias destacadas <melhorias>. E para construir a nova versão siga o passo a passo <passo>.





<melhoria>

**Melhoria 01**

Atualmente a atualização do status da tarefa (PLANILHA CONTROLE ENTREGÁVEIS) acontece somente quando a aplicação se inicia.

Porém precisamos que essa atualização aconteça em 3 momentos:

\- Ao iniciar a aplicação

\- toda vez que for detectado um novo arquivo nas pastas listadas na planilha CONTROLE ENTREGÁVEIS

\- todo dia as 09:00 horas, pois temos tarefas diárias e assim o status ficará atualizado

E o ponto importante é que essa atualização se dará SEMPRE após ter a informação de cada documento 'data\_documento' oriundo dos arquivos evidencias (que estão em cada pasta dos arquivos lidos). Assim, o status ficará atualizado conforme a data real do documento, exemplo: Pagamento vale transporte referente mês 02/2025 terá 'data\_documento' igual a "XX/02/2025", assim podemos alterar a status para "em dia"



**Melhoria 02**

* No menu Tarefas Monitoradas, ao carregar as tarefas temos os seguinte campos (colunas): evidencia encontrada, arquivo\_evidencia, porém mesmo tarefas que estão em dia esses campos não estão sendo preenchidos



* No mesmo menu as colunas janela\_inicio e janela fim estão com a formatação "2025-08-01T00:00:00-03:00", porém o ideal é ficar como "01-08-2025 00:00:00-03:00"



**Melhoria 03**

No menu " Upload e Classificação de Documentos" precisamos confirmar que quando ler um documento seja feito a atualização da planilha CONTROLE ENTREGAVEIS, principalmente da coluna status pois o arquivo lido pode ter comprovante de alguma tarefa



**Melhoria 04**

Ao criar uma nova tarefa na planilha CONTROLE ENTREGÁVEIS, e a aplicação ler ao inicar está "setando" configurações padrões de forma errada, por exemplo, criei uma tarefa sem preenchimento frequência e a aplicação inserir que a frequência é mensal\_sem\_dia de forma incorreta, pois o correto é manter conforme a planilha



**Melhoria 05**

Par atualizar a coluna status, deve-se verificar quantos dias faltam para chegar no dia final conforme a frequência, ou seja:

Revise esse calculo pois atualmente mesmo a data fixa sendo dia 20, e hoje sendo dia 25, está marcadndo falta 5 dias para execução.

Frequencia mensal dia fixo 20 - então se for dia 15 então falta 5 dias

Frequencia mensal dia fixo 12 - então se for dia 15 então está atrasado (atrasado 3 dias)



**Melhoria 06**

No menu chat documento, o filtro período está mostrando somente uma data e não data inicio e data fim. Precisamos que a seleção seja feita a partir do range de datas (inicial e final)



<passo> Para gerar uma nova versão da aplicação precisaremos seguir o passo a passo: 

1° - analisar todos os arquivos anexos, e assim identificar a pipeline atual, além das suas funções, fluxo de execução e integração 

2° - avaliar no detalhe os pontos de melhoria <melhorias>, e criticar as adequações com o propósito de enviar pontos técnicos/detalhes para aperfeiçoar as melhorias. O usuário após o envio dará ok ou não quanto as ponderações. 

3° - Com base na lista de melhorias aprovadas pelo usuário estruturar a sequencia de desenvolvimento dos códigos, tendo como foco evitar: ⦁ retrabalho com correções de erros por falta de integração ⦁ envio de códigos parciais, ou seja, que são de difícil localização nos scripts, haja visto, que o usuário é um desenvolvedor junior 

4° - Iniciar o desenvolvimentos dos códigos conforme sequencia de desenvolvimento </passo>









