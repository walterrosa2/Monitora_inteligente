# Monitora Inteligente - Departamento Pessoal

Este projeto é uma ferramenta de automação para o monitoramento de obrigações e tarefas do Departamento Pessoal (DP), utilizando Inteligência Artificial (OpenAI e Local LLM), OCR para leitura de documentos e notificações automáticas via e-mail.

## 🚀 Funcionalidades Principais

- **Monitoramento de Tarefas**: Acompanhamento automático de prazos baseados em uma planilha Excel (`CONTROLE ENTREGAVEIS.xlsx`).
- **Processamento de Evidências (Watchdog)**: Monitoramento em tempo real de pastas. Ao detectar um novo arquivo (PDF/Excel), o sistema realiza a leitura (OCR se necessário) e tenta classificar automaticamente para qual tarefa o documento pertence.
- **Integração com IA**:
  - **Chat Controle**: Tire dúvidas sobre o status das tarefas atuais.
  - **Chat Documentos**: Pesquise informações dentro dos arquivos processados utilizando busca vetorial (RAG).
  - **IA Local**: Suporte opcional ao modelo Phi-2 para privacidade e custo zero.
- **Alertas Automáticos**: Envio de e-mails de alerta para tarefas próximas ao vencimento ou atrasadas.

## 🛠️ Pré-requisitos (Windows)

Para o pleno funcionamento do OCR e processamento de PDFs, é necessário instalar:

1.  **Python 3.10+**
2.  **Tesseract OCR**: [Download](https://github.com/UB-Mannheim/tesseract/wiki). Após instalar, adicione o caminho ao seu PATH do Windows ou configure no script `scripts/utils.py`.
3.  **Poppler**: Necessário para a biblioteca `pdf2image`. [Download](https://github.com/oschwartz10612/poppler-windows/releases). Extraia e adicione a pasta `bin` ao seu PATH do Windows.

## 📦 Instalação e Setup

1.  **Clone o repositório**:
    ```bash
    git clone https://github.com/walterrosa2/Monitora_inteligente.git
    cd Monitora_inteligente
    ```

2.  **Crie um ambiente virtual**:
    ```bash
    python -m venv .venv
    .venv\Scripts\activate
    ```

3.  **Instale as dependências**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configuração de Ambiente**:
    - Renomeie o arquivo `.env.example` para `.env`.
    - Insira sua `OPENAI_API_KEY`.

5.  **Configuração de E-mail**:
    - Configure os dados do servidor SMTP no arquivo `config/email_config.json`.
    - Configure os destinatários em `config/destinatarios.json`.

## 🖥️ Como Executar

Você pode iniciar a aplicação de três formas:

- **Via PowerShell**: Execute `./start.ps1`
- **Via Prompt de Comando (BAT)**: Execute `run_app.bat`
- **Via Terminal**: 
  ```bash
  streamlit run app.py
  ```

## 📂 Estrutura de Pastas

- `app.py`: Ponto de entrada da interface Streamlit.
- `scripts/`: Contém a lógica de monitoramento, IA, comunicação e processamento de arquivos.
- `config/`: Arquivos de configuração JSON (E-mail, Destinatários).
- `entrada/`: Pasta padrão para upload manual de arquivos.
- `logs/`: Registros de atividades do sistema.
- `vectordb/`: Armazenamento da base vetorial para o Chat de Documentos.

## 🤝 Handoff Técnico

- **Lógica de Status**: As tarefas são lidas do `CONTROLE ENTREGAVEIS.xlsx`. O status é calculado em tempo real comparando a data atual com a frequência e data de última execução.
- **OCR**: Caso o PDF seja uma imagem, o `pytesseract` entra em ação. Certifique-se de que o Tesseract está configurado corretamente.
- **Database Vetorial**: O sistema utiliza `FAISS` para indexar os textos extraídos. Se novos arquivos forem adicionados, utilize a opção "Gerar Indexação Inicial" na aba de Chat.

---
Desenvolvido para **Alplastic - Monitoramento Inteligente**.
