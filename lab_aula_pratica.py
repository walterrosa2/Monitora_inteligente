import os
import pandas as pd
from openai import OpenAI
from dotenv import load_dotenv
from loguru import logger

# ==============================================================================
# CONFIGURAÇÃO INICIAL
# ==============================================================================

# Carrega variáveis de ambiente do arquivo .env
# Certifique-se de ter um arquivo .env com: OPENAI_API_KEY=sua-chave-aqui
load_dotenv()

# Verifica se a chave foi carregada
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    logger.warning("Chave de API não encontrada! Configure o arquivo .env")
    # Para fins didáticos, se não houver .env, o aluno poderia colar a chave aqui (não recomendado em produção)
    # api_key = "sk-..." 

client = OpenAI(api_key=api_key)

# Configuração de Logs
logger.add("aula_pratica.log", rotation="10 MB")

# ==============================================================================
# EXEMPLO 1: CLASSIFICAÇÃO SIMPLES (HELLO WORLD DA CONTABILIDADE)
# ==============================================================================

def exemplo_01_classificacao_simples():
    print("\n--- EXEMPLO 1: Classificação Simples ---")
    
    descricao = input("Digite a descrição da despesa (ex: 'Uber para reunião'): ") or "Uber para reunião com cliente"
    valor = input("Digite o valor (ex: 45.00): ") or "45.00"
    
    prompt = f"""
    Você é um assistente contábil. Classifique a seguinte despesa:
    Descrição: {descricao}
    Valor: R$ {valor}
    
    Responda no formato:
    Conta: [Nome da Conta]
    Natureza: [Despesa/Ativo/Passivo]
    Justificativa: [Breve explicação]
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-4", # ou "gpt-3.5-turbo" para economizar
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        print("\nRESPOSTA DA IA:")
        print(response.choices[0].message.content)
    except Exception as e:
        logger.error(f"Erro na API: {e}")

# ==============================================================================
# EXEMPLO 2: EXTRAÇÃO DE DADOS (SAÍDA ESTRUTURADA JSON)
# ==============================================================================

def exemplo_02_extracao_dados():
    print("\n--- EXEMPLO 2: Extração de Dados de Texto Desestruturado ---")
    
    texto_nota = """
    RECIBO DE PAGAMENTO
    Recebi de Empresa XYZ Ltda (CNPJ 12.345.678/0001-90) a importância de 
    R$ 1.250,00 referente a serviços de manutenção de ar condicionado 
    realizados em 15/10/2023.
    Ass: João Silva Refrigeração - CPF 111.222.333-44
    """
    
    print(f"Texto Original:\n{texto_nota}\n")
    print("Processando...")
    
    prompt = f"""
    Extraia os dados do texto abaixo para formato JSON.
    Campos requeridos:
    - pagador_nome
    - pagador_doc
    - beneficiario_nome
    - beneficiario_doc
    - valor (float)
    - data (ISO 8601)
    - descricao_servico
    
    Texto:
    {texto_nota}
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-4-turbo", # Modelos turbo mais recentes suportam melhor JSON mode
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        print("\nDADOS ESTRUTURADOS (JSON):")
        print(response.choices[0].message.content)
    except Exception as e:
        logger.error(f"Erro: {e}")

# ==============================================================================
# EXEMPLO 3: PROCESSAMENTO EM LOTE (PANDAS + AI)
# ==============================================================================

def exemplo_03_processamento_lote():
    print("\n--- EXEMPLO 3: Processamento em Lote com Pandas ---")
    
    # Criando um DataFrame de exemplo
    dados = {
        'data': ['2023-11-01', '2023-11-02', '2023-11-03'],
        'descricao': ['Pagamento AWS', 'Compra Café e Açúcar', 'Hospedagem Site'],
        'valor': [150.00, 45.20, 89.90]
    }
    df = pd.DataFrame(dados)
    
    print("DataFrame Original:")
    print(df)
    
    def classificar(linha):
        prompt = f"Classifique contabilmente em 1 palavra (ex: Software, Copa, Infra): {linha['descricao']}"
        try:
            resp = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=10 # Economizar tokens
            )
            return resp.choices[0].message.content.strip()
        except:
            return "Erro"

    print("\nClassificando itens (pode demorar um pouco)...")
    # Apply aplica a função linha a linha
    df['categoria_ia'] = df.apply(classificar, axis=1)
    
    print("\nDataFrame Classificado:")
    print(df)
    
    # Opcional: Salvar
    # df.to_excel("despesas_classificadas.xlsx", index=False)

# ==============================================================================
# MENU PRINCIPAL
# ==============================================================================

if __name__ == "__main__":
    while True:
        print("\n=== LAB DE IA APLICADA À CONTABILIDADE ===")
        print("1. Classificar Despesa Individual")
        print("2. Extrair Dados de Recibo (JSON)")
        print("3. Processamento em Lote (Pandas)")
        print("0. Sair")
        
        opcao = input("Escolha uma opção: ")
        
        if opcao == "1":
            exemplo_01_classificacao_simples()
        elif opcao == "2":
            exemplo_02_extracao_dados()
        elif opcao == "3":
            exemplo_03_processamento_lote()
        elif opcao == "0":
            break
        else:
            print("Opção inválida!")
