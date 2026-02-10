<melhorias>

**Melhoria 01**

Atualmente para responder sobre o conteúdo dos documentos lidos, através do monitoramento, estamos usando uma LLM local. Porém a baixa capacidade de processamento local torna esse método inviável, assim iremos mudar para que tenhamos essa consulta sendo realizada através da LLM da openai. Iremos usar a própria IA openai para responder sobre determinados tipos de documentos, ou colaboradores. 



E para isso iremos possibilitar que o usuário faça o filtro por tipo, data (intervalo inicio e fim), ou colaboradores, ou nome do arquivos, e assim após filtrar os metadados conforme o filtro enviar junto com o prompt a openai. Em resumo a aplicação vai usar o filtro para selecionar os metadados. Iremos manter as mesmas informações que são indexadas no LLM Local, ou seja, as mesmas informações gravadas após leitura do documento pelo 1° agente openai (identificação dos documentos). 



**Melhoria 02**

Criar uma tela (menu no streamlit) para que o usuário possa filtrar os registros (informações dos documentos lidos) e assim mostrar na tela. A ideia aqui é possibilitar ao usuário chegar até os documentos lidos, independente da pasta, e assim ter todas as informações que a aplicação atualmente grava, incluindo o local onde o arquivo se encontra. Assim, facilitará o usuário descobrir determinada informação.



**Melhoria 03**

No botão indexação inicial mostrar algo na tela, o resultado está somente no prompt comando.

Outro ponto é que a execução da indexação está acontecendo em vários momentos da aplicação. porém precisamos de ajustar para que seja somente em dois momentos: 

* No botão de indexação inicial (manualmente)
* Ao ativar o botão monitoramento, ao identificar cada arquivo e assim já verificar se a indexação aconteceu e caso não proceder a indexação.



**Melhoria 04**

Ao iniciar o monitoramento ajustar para detectar os arquivos que já estão na pasta e iniciar extração e monitoramento. Atualmente a aplicação não reconhece no monitoramento arquivos que já estão na pasta mas ainda não tiveram extração, assim será necessário: Subir monitoramento, detecta arquivos pdf, verifica na pasta saída se eles já foram extraídos, se não inicia a extração.

</melhorias>

<passo>

Para gerar uma nova versão da aplicação precisaremos seguir o passo a passo:

1° - analisar todos os arquivos anexos, e assim identificar a pipeline atual, além das suas funções, fluxo de execução e integração

2° - avaliar no detalhe os pontos de melhoria <melhorias>, e criticar as adequações com o propósito de enviar pontos técnicos/detalhes para aperfeiçoar as melhorias. O usuário após o envio dará ok ou não quanto as ponderações.

3° - Com base na lista de melhorias aprovadas pelo usuário estruturar a sequencia de desenvolvimento dos códigos, tendo como foco evitar:

* retrabalho com correções de erros por falta de integração
* envio de códigos parciais, ou seja, que são de difícil localização nos scripts, haja visto, que o usuário é um desenvolvedor junior

4° - Iniciar o desenvolvimentos dos códigos conforme sequencia de desenvolvimento

</passo>





