# MBA IA Aplicado à Contabilidade
## Engenharia de Prompts, Python + LLM e Context Coding

---

## 📋 Agenda do Curso

1. **Introdução à IA Generativa na Contabilidade**
2. **Fundamentos de Engenharia de Prompts**
3. **Técnicas Avançadas de Prompting**
4. **Python + APIs de LLM: Conceitos Básicos**
5. **Integração Prática: OpenAI e Outras APIs**
6. **Context Coding: Programação Assistida por IA**
7. **Casos de Uso Contábeis**
8. **Exercícios Práticos**

---

## 🎯 Módulo 1: Introdução à IA Generativa na Contabilidade

### O que é IA Generativa?

- **Definição**: Sistemas de IA que criam conteúdo novo (texto, código, imagens)
- **Modelos de Linguagem (LLMs)**: GPT-4, Claude, Gemini, etc.
- **Diferença**: IA tradicional vs IA Generativa

### Por que isso importa para contadores?

✅ **Automação de tarefas repetitivas**
- Classificação de documentos fiscais
- Extração de dados de notas fiscais
- Geração de relatórios contábeis

✅ **Análise inteligente**
- Detecção de anomalias em lançamentos
- Sugestões de classificação contábil
- Validação de conformidade fiscal

✅ **Produtividade**
- Redução de 70-80% do tempo em tarefas manuais
- Foco em análise estratégica

---

## 🧠 Módulo 2: Fundamentos de Engenharia de Prompts

### O que é um Prompt?

> **Prompt** = Instrução que você dá para a IA

**Exemplo Simples:**
```
Classifique esta despesa: "Compra de notebook Dell - R$ 3.500"
```

**Exemplo Melhorado:**
```
Você é um contador especializado em classificação contábil.
Classifique a seguinte despesa segundo o plano de contas:

Despesa: "Compra de notebook Dell - R$ 3.500"
Data: 15/11/2024
Empresa: Contabilidade XYZ Ltda

Forneça:
1. Conta contábil (código e nome)
2. Natureza (ativo/despesa)
3. Justificativa da classificação
```

### Componentes de um Bom Prompt

1. **Contexto/Papel** 🎭
   - "Você é um contador especializado..."
   
2. **Tarefa Clara** 📝
   - "Classifique a seguinte despesa..."
   
3. **Dados de Entrada** 📊
   - Informações específicas e estruturadas
   
4. **Formato de Saída** 📋
   - Como você quer a resposta

---

## 🚀 Módulo 3: Técnicas Avançadas de Prompting

### 1. Few-Shot Learning (Aprendizado por Exemplos)

```
Classifique as despesas abaixo conforme o plano de contas:

EXEMPLOS:
Despesa: "Aluguel escritório - R$ 5.000"
Classificação: 3.1.1.01 - Despesas com Aluguel

Despesa: "Energia elétrica - R$ 800"
Classificação: 3.1.2.05 - Despesas com Energia

AGORA CLASSIFIQUE:
Despesa: "Internet fibra óptica - R$ 200"
Classificação: ?
```

### 2. Chain-of-Thought (Raciocínio Passo a Passo)

```
Analise se este lançamento está correto. Pense passo a passo:

Lançamento:
D - Despesas com Salários (3.1.1.01) - R$ 10.000
C - Caixa (1.1.1.01) - R$ 10.000

Análise:
1. Verifique a natureza das contas
2. Confirme se débito/crédito estão corretos
3. Identifique possíveis erros
4. Sugira correção se necessário
```

### 3. Role-Playing (Definição de Papel)

```
Você é um auditor fiscal experiente com 20 anos de carreira.
Analise criticamente este balancete e identifique possíveis 
irregularidades ou pontos de atenção para auditoria.

[Dados do balancete...]
```

### 4. Structured Output (Saída Estruturada)

```
Extraia os dados da nota fiscal abaixo e retorne em formato JSON:

Nota Fiscal:
Empresa: ABC Comércio Ltda
CNPJ: 12.345.678/0001-90
Valor: R$ 1.500,00
Data: 10/12/2024
Produto: Material de escritório

Formato esperado:
{
  "empresa": "",
  "cnpj": "",
  "valor": 0.00,
  "data": "",
  "categoria": ""
}
```

---

## 💻 Módulo 4: Python + APIs de LLM - Conceitos Básicos

### Por que Python?

✅ Linguagem mais usada em IA  
✅ Sintaxe simples e legível  
✅ Bibliotecas poderosas para automação  
✅ Integração fácil com APIs de LLM  

### Conceito de API (Application Programming Interface)

```
┌─────────────┐         ┌──────────┐         ┌─────────┐
│   Seu       │  HTTP   │   API    │  Proc.  │  Modelo │
│  Código     │ ──────> │  OpenAI  │ ──────> │  GPT-4  │
│  Python     │ <────── │          │ <────── │         │
└─────────────┘  JSON   └──────────┘  Resp.  └─────────┘
```

**API** = Ponte que conecta seu código ao modelo de IA

### Estrutura Básica de uma Chamada API

```python
# 1. Importar biblioteca
from openai import OpenAI

# 2. Configurar cliente com sua chave
client = OpenAI(api_key="sua-chave-aqui")

# 3. Fazer requisição
resposta = client.chat.completions.create(
    model="gpt-4",
    messages=[
        {"role": "user", "content": "Seu prompt aqui"}
    ]
)

# 4. Obter resultado
print(resposta.choices[0].message.content)
```

---

## 🔧 Módulo 5: Integração Prática - OpenAI e Outras APIs

### Exemplo 1: Classificação de Despesa

```python
from openai import OpenAI
import os
from dotenv import load_dotenv

# Carregar chave do arquivo .env (segurança!)
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def classificar_despesa(descricao, valor):
    prompt = f"""
    Você é um contador especializado.
    Classifique a despesa abaixo:
    
    Descrição: {descricao}
    Valor: R$ {valor}
    
    Retorne:
    1. Conta contábil
    2. Categoria fiscal
    3. Dedutibilidade (sim/não)
    """
    
    resposta = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )
    
    return resposta.choices[0].message.content

# Usar a função
resultado = classificar_despesa("Aluguel escritório", 5000)
print(resultado)
```

### Exemplo 2: Extração de Dados de Nota Fiscal

```python
def extrair_dados_nf(texto_nf):
    prompt = f"""
    Extraia os dados da nota fiscal abaixo em formato JSON:
    
    {texto_nf}
    
    JSON esperado:
    {{
        "numero_nf": "",
        "emitente": "",
        "cnpj": "",
        "valor_total": 0.00,
        "data_emissao": "",
        "itens": []
    }}
    """
    
    resposta = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}  # Força JSON
    )
    
    return resposta.choices[0].message.content
```

### Boas Práticas de Segurança

#### ❌ NUNCA faça isso:
```python
# Chave exposta no código!
client = OpenAI(api_key="sk-proj-abc123...")
```

#### ✅ SEMPRE faça isso:
```python
# Arquivo .env
OPENAI_API_KEY=sk-proj-abc123...

# Código Python
from dotenv import load_dotenv
import os

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
```

### Outras APIs de LLM

| Provedor | Modelo | Biblioteca Python |
|----------|--------|-------------------|
| OpenAI | GPT-4, GPT-4o | `openai` |
| Anthropic | Claude 3.5 | `anthropic` |
| Google | Gemini Pro | `google-generativeai` |
| Meta | Llama 3 | `ollama` (local) |

**Exemplo com Google Gemini:**
```python
import google.generativeai as genai

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel('gemini-pro')

resposta = model.generate_content("Classifique esta despesa...")
print(resposta.text)
```

---

## 🤖 Módulo 6: Context Coding - Programação Assistida por IA

### O que é Context Coding?

> **Context Coding** = Usar IA para escrever código através de instruções em linguagem natural

**Você descreve O QUE quer → IA gera o COMO fazer**

### Ferramentas de Context Coding

1. **GitHub Copilot** - Autocompletar código
2. **ChatGPT / Claude** - Gerar scripts completos
3. **Cursor / Windsurf** - IDEs com IA integrada
4. **Google AI Studio** - Experimentação com Gemini

### Exemplo Prático: Pedindo Código à IA

**Seu pedido ao ChatGPT/Claude:**
```
Crie um script Python que:
1. Leia um arquivo Excel com despesas (colunas: data, descrição, valor)
2. Para cada despesa, use a API OpenAI para classificar contabilmente
3. Salve o resultado em um novo Excel com a classificação
4. Use a biblioteca pandas para manipular Excel
5. Inclua tratamento de erros e logs
```

**A IA gerará um código completo como:**
```python
import pandas as pd
from openai import OpenAI
import os
from loguru import logger

# Configuração
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def classificar_despesa(descricao, valor):
    """Classifica despesa usando GPT-4"""
    try:
        prompt = f"Classifique contabilmente: {descricao} - R$ {valor}"
        
        resposta = client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}]
        )
        
        return resposta.choices[0].message.content
    
    except Exception as e:
        logger.error(f"Erro ao classificar: {e}")
        return "Erro na classificação"

def processar_despesas(arquivo_entrada, arquivo_saida):
    """Processa arquivo de despesas"""
    
    # Ler Excel
    logger.info(f"Lendo arquivo: {arquivo_entrada}")
    df = pd.read_excel(arquivo_entrada)
    
    # Classificar cada despesa
    classificacoes = []
    for idx, row in df.iterrows():
        logger.info(f"Processando linha {idx+1}/{len(df)}")
        
        classificacao = classificar_despesa(
            row['descricao'], 
            row['valor']
        )
        classificacoes.append(classificacao)
    
    # Adicionar coluna de classificação
    df['classificacao_contabil'] = classificacoes
    
    # Salvar resultado
    df.to_excel(arquivo_saida, index=False)
    logger.success(f"Arquivo salvo: {arquivo_saida}")

# Executar
if __name__ == "__main__":
    processar_despesas("despesas.xlsx", "despesas_classificadas.xlsx")
```

### Técnicas de Context Coding Eficaz

#### 1. Seja Específico e Detalhado

❌ **Ruim:**
```
Faça um código para processar notas fiscais
```

✅ **Bom:**
```
Crie um script Python que:
- Leia PDFs de notas fiscais da pasta "nf_entrada"
- Extraia: número NF, CNPJ emissor, valor total, data
- Use OCR (pytesseract) para ler os PDFs
- Valide CNPJ usando biblioteca validate-docbr
- Salve dados em CSV com encoding UTF-8
- Adicione logs com loguru
- Trate erros de leitura de PDF
```

#### 2. Peça Explicações

```
Explique o código linha por linha, como se estivesse ensinando
para alguém que nunca programou em Python
```

#### 3. Iteração Incremental

```
Passo 1: "Crie função básica para ler Excel"
Passo 2: "Adicione validação de colunas obrigatórias"
Passo 3: "Inclua tratamento de erros"
Passo 4: "Adicione logs detalhados"
```

#### 4. Peça Boas Práticas

```
Gere o código seguindo:
- PEP 8 (padrão Python)
- Type hints
- Docstrings
- Tratamento de exceções
- Uso de .env para configurações sensíveis
```

---

## 📊 Módulo 7: Casos de Uso Contábeis

### Caso 1: Classificação Automática de Despesas

**Problema:** Escritório processa 500 despesas/mês manualmente

**Solução com IA:**
```python
def pipeline_classificacao():
    # 1. Ler despesas do ERP
    despesas = ler_despesas_erp()
    
    # 2. Classificar com IA
    for despesa in despesas:
        classificacao = classificar_com_ia(despesa)
        
        # 3. Se confiança > 90%, aprovar automaticamente
        if classificacao['confianca'] > 0.9:
            aprovar_automaticamente(despesa, classificacao)
        else:
            # 4. Enviar para revisão humana
            enviar_para_revisao(despesa, classificacao)
```

**Resultado:** 80% das despesas classificadas automaticamente

---

### Caso 2: Extração de Dados de Notas Fiscais

**Problema:** Digitação manual de 200 NFs/dia

**Solução:**
```python
import pytesseract
from PIL import Image

def extrair_nf_com_ia(caminho_pdf):
    # 1. Converter PDF para imagem
    imagem = converter_pdf_para_imagem(caminho_pdf)
    
    # 2. OCR para extrair texto
    texto = pytesseract.image_to_string(imagem)
    
    # 3. IA para estruturar dados
    prompt = f"""
    Extraia dados desta nota fiscal em JSON:
    
    {texto}
    
    Campos: numero_nf, emitente, cnpj, valor, data, itens
    """
    
    dados_estruturados = chamar_openai(prompt)
    
    return dados_estruturados
```

**Resultado:** Redução de 90% no tempo de digitação

---

### Caso 3: Validação de Conformidade Fiscal

**Problema:** Verificar se despesas são dedutíveis

**Solução:**
```python
def validar_dedutibilidade(despesa):
    prompt = f"""
    Você é um especialista em legislação tributária brasileira.
    
    Despesa: {despesa['descricao']}
    Valor: R$ {despesa['valor']}
    Categoria: {despesa['categoria']}
    Empresa: {despesa['regime_tributario']}
    
    Analise:
    1. Esta despesa é dedutível?
    2. Qual a base legal?
    3. Há requisitos específicos (documentação, limites)?
    4. Riscos fiscais?
    
    Responda em formato estruturado.
    """
    
    analise = chamar_openai(prompt)
    return analise
```

---

### Caso 4: Geração de Relatórios Gerenciais

**Problema:** Relatórios mensais levam 2 dias para preparar

**Solução:**
```python
def gerar_relatorio_gerencial(dados_contabeis):
    prompt = f"""
    Com base nos dados contábeis abaixo, gere um relatório 
    gerencial executivo incluindo:
    
    1. Resumo financeiro
    2. Principais variações vs mês anterior
    3. Indicadores (liquidez, endividamento, rentabilidade)
    4. Insights e recomendações
    5. Alertas de atenção
    
    Dados:
    {dados_contabeis}
    
    Formato: Markdown, linguagem executiva, máximo 2 páginas
    """
    
    relatorio = chamar_openai(prompt)
    
    # Salvar como PDF
    converter_markdown_para_pdf(relatorio, "relatorio_gerencial.pdf")
```

**Resultado:** Relatório pronto em 10 minutos

---

### Caso 5: Chatbot Contábil Interno

**Problema:** Equipe faz perguntas repetitivas sobre procedimentos

**Solução:**
```python
def chatbot_contabil(pergunta, historico_conversa):
    # Contexto com documentação interna
    contexto = carregar_manual_procedimentos()
    
    prompt = f"""
    Você é um assistente contábil do escritório XYZ.
    
    Base de conhecimento:
    {contexto}
    
    Histórico da conversa:
    {historico_conversa}
    
    Pergunta do usuário:
    {pergunta}
    
    Responda de forma clara e prática, citando o procedimento 
    correto do manual quando aplicável.
    """
    
    resposta = chamar_openai(prompt)
    return resposta
```

**Interface Streamlit:**
```python
import streamlit as st

st.title("🤖 Assistente Contábil")

if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

# Mostrar histórico
for msg in st.session_state.mensagens:
    st.chat_message(msg["role"]).write(msg["content"])

# Input do usuário
if pergunta := st.chat_input("Faça sua pergunta..."):
    st.session_state.mensagens.append({"role": "user", "content": pergunta})
    
    resposta = chatbot_contabil(pergunta, st.session_state.mensagens)
    st.session_state.mensagens.append({"role": "assistant", "content": resposta})
    
    st.rerun()
```

---

## 🎓 Módulo 8: Exercícios Práticos

### Exercício 1: Seu Primeiro Prompt (15 min)

**Tarefa:** Crie um prompt para classificar esta despesa:
```
Descrição: "Curso de atualização tributária - R$ 800"
Data: 05/12/2024
```

**Requisitos:**
- Defina papel do assistente
- Peça classificação contábil
- Solicite análise de dedutibilidade
- Peça resposta estruturada

---

### Exercício 2: Chamada API Básica (30 min)

**Tarefa:** Crie um script Python que:
1. Conecte à API OpenAI
2. Envie o prompt do Exercício 1
3. Imprima a resposta
4. Use arquivo .env para a chave

**Código inicial:**
```python
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

# SEU CÓDIGO AQUI
```

---

### Exercício 3: Processamento em Lote (45 min)

**Tarefa:** Processe múltiplas despesas de um CSV

**Arquivo despesas.csv:**
```csv
data,descricao,valor
01/12/2024,Aluguel escritório,5000
02/12/2024,Energia elétrica,800
03/12/2024,Material escritório,350
```

**Seu código deve:**
1. Ler o CSV com pandas
2. Classificar cada despesa via API
3. Adicionar coluna "classificacao"
4. Salvar novo CSV

---

### Exercício 4: Context Coding (30 min)

**Tarefa:** Use ChatGPT/Claude para gerar código que:

1. Leia um arquivo Excel de balancete
2. Calcule indicadores financeiros:
   - Liquidez Corrente
   - Endividamento Geral
   - ROE (Retorno sobre Patrimônio)
3. Gere um gráfico de barras com os indicadores
4. Salve o gráfico como PNG

**Seu prompt para a IA:**
```
[ESCREVA SEU PROMPT AQUI]
```

---

### Exercício 5: Projeto Integrado (60 min)

**Cenário Real:**
Você recebe 50 notas fiscais em PDF. Precisa:
1. Extrair dados de cada NF
2. Classificar contabilmente
3. Validar se são dedutíveis
4. Gerar relatório Excel consolidado

**Etapas:**
1. Use context coding para gerar estrutura do código
2. Implemente extração de texto (OCR ou parsing)
3. Integre com API de LLM para classificação
4. Gere relatório final

**Bibliotecas sugeridas:**
```python
# Instalar:
# pip install openai pandas openpyxl pytesseract pillow python-dotenv loguru

import pandas as pd
from openai import OpenAI
import pytesseract
from PIL import Image
from loguru import logger
import os
```

---

## 🎯 Resumo e Próximos Passos

### O que aprendemos

✅ **Engenharia de Prompts**
- Estrutura de prompts eficazes
- Técnicas: Few-shot, Chain-of-thought, Role-playing
- Saídas estruturadas (JSON)

✅ **Python + LLM APIs**
- Conceito de API
- Integração com OpenAI, Google, Anthropic
- Boas práticas de segurança (.env)

✅ **Context Coding**
- Gerar código via linguagem natural
- Iteração e refinamento
- Ferramentas disponíveis

✅ **Casos de Uso Contábeis**
- Classificação automática
- Extração de NFs
- Validação fiscal
- Relatórios gerenciais
- Chatbots internos

---

### Próximos Passos

#### 📚 Aprofundamento

1. **Python Básico**
   - Curso: "Python para Iniciantes" (Coursera/Udemy)
   - Foco: pandas, manipulação de arquivos, APIs

2. **Engenharia de Prompts**
   - Curso: "Prompt Engineering for Developers" (DeepLearning.AI)
   - Documentação: OpenAI Prompt Engineering Guide

3. **Automação Contábil**
   - Explore: RPA + IA (UiPath, Automation Anywhere)
   - Integração: ERPs contábeis com APIs

#### 🛠️ Projetos Práticos

1. **Semana 1-2:** Classificador de despesas simples
2. **Semana 3-4:** Extrator de dados de NFs
3. **Semana 5-6:** Dashboard gerencial automatizado
4. **Semana 7-8:** Chatbot contábil interno

#### 🌐 Recursos

**Documentação Oficial:**
- [OpenAI API Docs](https://platform.openai.com/docs)
- [Google AI Studio](https://ai.google.dev)
- [Anthropic Claude](https://docs.anthropic.com)

**Comunidades:**
- Stack Overflow (tag: python, openai)
- Reddit: r/learnpython, r/ChatGPT
- Discord: Python Brasil

**Ferramentas:**
- [Google Colab](https://colab.research.google.com) - Python online grátis
- [Replit](https://replit.com) - IDE online
- [Cursor](https://cursor.sh) - IDE com IA integrada

---

## 💡 Dicas Finais

### Para Profissionais Contábeis

1. **Comece Pequeno**
   - Não tente automatizar tudo de uma vez
   - Escolha 1 tarefa repetitiva e comece por ela

2. **Valide Sempre**
   - IA pode errar! Sempre revise resultados críticos
   - Use IA como assistente, não substituto

3. **Documente**
   - Guarde seus prompts que funcionam bem
   - Crie biblioteca de prompts da sua área

4. **Segurança em Primeiro Lugar**
   - Nunca exponha dados sensíveis de clientes
   - Use ambientes seguros e criptografia
   - Respeite LGPD

5. **Aprenda Continuamente**
   - IA evolui rápido - acompanhe novidades
   - Teste novos modelos e técnicas
   - Compartilhe conhecimento com colegas

---

## 🙋 Perguntas Frequentes

**Q: Preciso ser programador para usar IA?**
A: Não! Context coding permite que você descreva o que quer e a IA gera o código. Com prática, você aprende.

**Q: Quanto custa usar APIs de LLM?**
A: OpenAI GPT-4: ~$0.03 por 1000 tokens (~750 palavras). Para uso moderado, poucos reais/mês.

**Q: Posso usar IA com dados de clientes?**
A: Sim, mas com cuidado! Anonimize dados sensíveis e use APIs que garantem privacidade (OpenAI não treina com dados via API).

**Q: Qual a melhor IA para contabilidade?**
A: GPT-4 (OpenAI) e Claude 3.5 (Anthropic) são excelentes. Teste ambos.

**Q: Como começar sem saber Python?**
A: Use ChatGPT/Claude via interface web primeiro. Depois, peça para eles te ensinarem Python enquanto criam seus códigos.

---

## 📞 Contato e Suporte

**Instrutor:** [Seu Nome]
**Email:** [seu.email@exemplo.com]
**LinkedIn:** [linkedin.com/in/seuperfil]

**Materiais do Curso:**
- Slides: [link]
- Códigos de exemplo: [GitHub repo]
- Exercícios: [link]

---

# 🎓 Obrigado!

## Lembre-se:

> "A IA não vai substituir contadores.  
> Mas contadores que usam IA vão substituir  
> os que não usam."

### Boa sorte na sua jornada de IA! 🚀

---

## 📎 Anexos

### Anexo A: Instalação do Ambiente Python

**Windows:**
```powershell
# 1. Baixar Python 3.11+ de python.org

# 2. Instalar bibliotecas
pip install openai pandas openpyxl python-dotenv loguru

# 3. Criar arquivo .env
# Abrir Notepad, salvar como .env:
OPENAI_API_KEY=sua-chave-aqui
```

**Verificar instalação:**
```powershell
python --version
pip list
```

---

### Anexo B: Template de Projeto

**Estrutura de pastas:**
```
meu_projeto_ia/
│
├── .env                 # Chaves de API (NÃO commitar no Git!)
├── .gitignore          # Ignorar .env
├── requirements.txt    # Dependências
├── main.py            # Código principal
├── dados/
│   ├── entrada/       # Arquivos para processar
│   └── saida/         # Resultados
└── logs/              # Arquivos de log
```

**requirements.txt:**
```
openai==1.12.0
pandas==2.2.0
openpyxl==3.1.2
python-dotenv==1.0.0
loguru==0.7.2
```

**Instalar dependências:**
```powershell
pip install -r requirements.txt
```

---

### Anexo C: Checklist de Boas Práticas

- [ ] Usar .env para chaves de API
- [ ] Adicionar .env ao .gitignore
- [ ] Implementar logs com loguru
- [ ] Tratar exceções (try/except)
- [ ] Validar dados de entrada
- [ ] Documentar funções (docstrings)
- [ ] Testar com dados pequenos primeiro
- [ ] Versionar código no Git
- [ ] Revisar custos de API regularmente
- [ ] Fazer backup de dados importantes

---

### Anexo D: Glossário

**API** - Interface de Programação de Aplicações  
**LLM** - Large Language Model (Modelo de Linguagem Grande)  
**Prompt** - Instrução dada à IA  
**Token** - Unidade de texto processada pela IA (~0.75 palavras)  
**Few-shot** - Aprendizado por poucos exemplos  
**Chain-of-thought** - Raciocínio passo a passo  
**OCR** - Reconhecimento Óptico de Caracteres  
**JSON** - Formato de dados estruturados  
**CSV** - Arquivo de valores separados por vírgula  
**Context Coding** - Programação assistida por IA
