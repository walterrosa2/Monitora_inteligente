# Instruções para Inicialização Automática (Windows)

Você possui opções para fazer o sistema **Alplastic (P6)** iniciar automaticamente.

---

## Dúvidas Comuns
**1. O navegador abre sozinho?**
Sim. O comando padrão do Streamlit já tenta abrir o navegador padrão automaticamente assim que o servidor inicia.

**2. É possível rodar "escondido" (sem a tela preta)?**
Sim. Para isso, use o arquivo **`iniciar_oculto.vbs`** (que criamos para você) em vez do `.bat`. Ele roda o sistema em segundo plano.

---

## Opção 1: Pasta "Inicializar" (Simples)
*O sistema inicia ao fazer login.*

1. Pressione **Windows + R**, digite `shell:startup` e dê **Enter**.
2. **Escolha como quer iniciar:**
   - **Com janela visível:** Crie um atalho do arquivo `iniciar_sistema.bat`.
   - **Escondido (Background):** Crie um atalho do arquivo `iniciar_oculto.vbs`.
3. Mova esse atalho para a pasta que abriu no passo 1.

---

## Opção 2: Agendador de Tarefas (Avançado)
*Para controle total ou rodar sem login.*

1. Abra o **Agendador de Tarefas** do Windows.
2. Crie uma **Tarefa Básica**, defina o disparador (ex: "Ao fazer logon").
3. Na ação "Iniciar um programa":
   - **Para rodar visível:** Selecione `iniciar_sistema.bat`.
   - **Para rodar escondido:** Selecione `wscript.exe` e no campo de argumentos coloque o caminho completo do `.vbs`:
     `"c:\Users\walte\OneDrive\Workspace\IA\ALPLASTIC\P6_Alplastic\iniciar_oculto.vbs"`
4. **Importante:** Em "Iniciar em", coloque sempre a pasta do projeto:
   `c:\Users\walte\OneDrive\Workspace\IA\ALPLASTIC\P6_Alplastic\`

---

### Encerrando o sistema oculto
Se rodar no modo oculto e quiser parar o sistema, você precisará:
1. Abrir o Gerenciador de Tarefas.
2. Procurar por processos `python.exe` ou `streamlit`.
3. Finalizar a tarefa.
