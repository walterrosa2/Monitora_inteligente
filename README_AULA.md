# 📚 Guia da Aula Prática: IA para Contabilidade

Este guia acompanha os slides do MBA e contém as instruções para configurar o ambiente e rodar os exercícios práticos.

## 🛠️ Pré-requisitos

1. **Python 3.10 ou superior** instalado.
   - Verifique com: `python --version` no terminal.
2. **Conta na OpenAI** (para gerar chaves de API).

## 🚀 Instalação (Passo a Passo)

### 1. Preparar o Ambiente

Recomendamos criar um ambiente virtual para não misturar com outros projetos:

```powershell
# Windows
python -m venv venv
.\venv\Scripts\activate
```

### 2. Instalar Dependências

Com o ambiente ativado, instale as bibliotecas necessárias listadas no `requirements_aula.txt`:

```powershell
pip install -r requirements_aula.txt
```

### 3. Configurar Chave de API

Para que os scripts funcionem, você precisa de uma chave da OpenAI.

1. Crie um arquivo chamado `.env` na mesma pasta do script.
2. Abra o arquivo com Bloco de Notas ou VS Code.
3. Adicione sua chave no seguinte formato:

```env
OPENAI_API_KEY=sk-proj-sua-chave-secreta-aqui...
```

> ⚠️ **Atenção:** Nunca compartilhe sua chave ou suba este arquivo para o GitHub público.

## 🧪 Exercícios Práticos

O arquivo `lab_aula_pratica.py` contém 3 exemplos interativos. Para rodar:

```powershell
python lab_aula_pratica.py
```

Você verá um menu interativo:

1. **Classificação Simples**: Você digita uma despesa e a IA classifica.
2. **Extração de JSON**: A IA lê um "recibo" em texto e transforma em dados estruturados.
3. **Lote com Pandas**: Processa uma lista de despesas automaticamente.

## 📝 Dicas para o Professor

- **Tempo estimado**: 1h30m de laboratório.
- **Erros comuns**:
  - *Module not found*: O aluno esqueceu de ativar o venv ou rodar o pip install.
  - *API Key error*: O arquivo .env não foi criado ou a chave está sem saldo.
- **Extensão**: Peça para os alunos alterarem os prompts no código para verem como a resposta muda (ex: pedir para a IA responder como um "auditor ranzinza").

---
**Bom estudo!** 🚀
