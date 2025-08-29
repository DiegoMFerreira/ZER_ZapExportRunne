import pandas as pd # type: ignore
from openpyxl import load_workbook # type: ignore
import logging
import os
from datetime import datetime
def obter_data_atual():
    # Pega a data atual
    data_atual = datetime.now()
    # Formata a data no formato ddmmyyyy
    data_formatada = data_atual.strftime("%m%d%Y")
    return data_formatada
#obtem a data atual para criação ou inserção do LOG de execução
date = obter_data_atual()
# Configuração do log
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename=f'logs/logday{date}.log',  # Nome do arquivo de log
    level=logging.DEBUG,  # Nível de log (DEBUG para capturar todas as mensagens)
    format='%(asctime)s - %(levelname)s - %(message)s',  # Formato das mensagens
)
# Função para registrar mensagens
def log_message(message, level=logging.INFO):
    logging.log(level, message)
#Função responsável por identificar os repositórios que tem o DAST ativo para coleta de relatórios 
def repositorios_de_coleta():       
    #Tenta realizar a leitura e fluxo de identificação:
    try:
            # Carregando o arquivo XLSM
            workbook = load_workbook(filename="Planilhas/matrizdecontrole.xlsx", data_only=True)
            # Verifica se a tabela "inventário" existe
            if "inventário" not in workbook.sheetnames:
                log_message("Aba de inventário não foi encontrada na planilha.")
                raise ValueError("Aba de inventário não foi encontrada na planilha.")     
            # Acessa a tabela "inventário"
            sheet = workbook["inventário"]
            # Carregando os dados da planilha
            data = sheet.values
            columns = next(data)  # Captura o cabeçalho
            #verifica se o inventário tem erros de cabeçalho ou se está vazio
            if not columns:
                log_message("O inventário parece estar vazia ou sem cabeçalhos.")
                raise ValueError("O inventário parece estar vazia ou sem cabeçalhos.")
            # Criando um DataFrame da tabela
            df_repository = pd.DataFrame(data, columns=columns)    
#===========================================================================================#  
            # INFO: Imprime as colunas das tabelas para troubleshooting junto ao DEBUG
            #log_message("Colunas encontradas:", df_repository.columns.tolist())
            #print("Colunas encontradas:", df_repository.columns.tolist())
#===========================================================================================#
            # Convertendo o DataFrame para um dicionário
            repositoriosdict = df_repository.to_dict(orient='records')
            #Cria uma lista vazia para armazenar os repositórios a serem coletados
            repository_list =[]
            #Percorre o dicionario para analise das linhas do CSV
            for repo in repositoriosdict:
                #Se a coluna ZAP estiver com o valor VERDADEIRO, TRUE, True, ele adiciona o repositório na lista de coleta
                if repo['ZAP'] == True:
                    projeto=repo['Projeto']+'/'+repo['Repositório']
                    repository_list.append(projeto)
            #retorna a lista após completar o for
            return repository_list 
    #Caso o Arquivo não seja encontrato avisa via terminal e registra no LOG
    except FileNotFoundError:
            print("Erro: O arquivo da planilha não foi encontrado.")
            log_message("Erro: O arquivo da planilha não foi encontrado.")
    #Caso não seja possivel validar avisa via terminal e registra no LOG
    except ValueError as e:
            print(f"Erro de validação: {e}")
            log_message(f"Erro de validação: {e}")
    #Erros não considerados acima aparecem abaixo e registra no LOG para troubleshooting futuro
    except Exception as e:
            print(f"Erro inesperado: {e}")
            log_message(f"Erro inesperado: {e}")