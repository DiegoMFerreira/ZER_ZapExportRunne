#Author: Enzo Krzmienszki Neves
#Resumo: Esse script é responsável por controlar as funções relacionadas a API da Microsoft Graph para coleta e posts de arquivos no Onedrive
import requests
import os
import sys
import logging
from datetime import datetime

def get_env_or_exit(var_name):
    value = os.getenv(var_name)
    if not value:
        print(f"ERROR: Required environment variable '{var_name}' is not set.")
        sys.exit(1)
    return value

TENANT_ID = get_env_or_exit("TENANT_ID")
CLIENT_ID = get_env_or_exit("CLIENT_ID")
CLIENT_SECRET = get_env_or_exit("CLIENT_SECRET")

print("Tenant:", TENANT_ID)

#Função para coletar a data em formato mmYYYY para separar os inventários por subpastas
def obter_mes_ano():
    # Pega a data atual
    data_atual = datetime.now()
    # Formata a data no formato ddmmyyyy
    data_formatada = data_atual.strftime("%m%Y")
    return data_formatada
#Função para compartilhar o arquivo de LOGS da execução
def obter_data_atual():
    # Pega a data atual
    data_atual = datetime.now()
    # Formata a data no formato ddmmyyyy
    data_formatada = data_atual.strftime("%m%d%Y")
    return data_formatada
#obtem a data atual para criação ou inserção do LOG de execução
date = obter_data_atual()
#Configuração do LOG
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename=f'logs/logday{date}.log',# Nome do arquivo de log
    level=logging.DEBUG,  # Nível de log (DEBUG para capturar todas as mensagens)
    format='%(asctime)s - %(levelname)s - %(message)s',  # Formato das mensagens
)
# Função para registrar mensagens
def log_message(message, level=logging.INFO):
    logging.log(level, message)

#coleta o token da API do Microsoft Graph para realizar as requisições
def get_token():
    #url para coleta do token seguindo documentação da Microsoft
    token_url = f"https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/token"
    #Define as informações obrigatórias para coleta do Token
    data = {
        "client_id": CLIENT_ID,
        "scope": "https://graph.microsoft.com/.default",
        "client_secret": CLIENT_SECRET,
        "grant_type": "client_credentials"
    }
    #realiza uma requisição POST para validação das informações 
    response = requests.post(token_url, data=data)
    #coleta o token recebido pela API
    access_token = response.json().get("access_token")
    return access_token
#Coleta a matriz de controle para análise de repositórios
def get_matriz_controle():
    #coleta o token para requisições
    log_message("Coletando o token de acesso para coleta da matriz de controle")
    access_token = get_token()
    #drive ID da pasta que desejamos coletar o arquivo
    drive_id = "b!aHtbcE4Tg0OBx-yOCoZLoSvxN1dQk5xLv1atrWzVs2WYNtAuJ38ORYMN5HDfSbBt"
    #Id do inventário centralizado
    item_id ="01ZEACPMRJVYPKD5XDCJD2WARARRH6MPJJ"
    #endpoint da API para coleta de arquivos
    download_url = f"https://graph.microsoft.com/v1.0/drives/{drive_id}/items/{item_id}/content"
    #headers de acesso
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    #envia a requisição de coleta da matriz
    log_message("Realizando o Download da matriz")
    response = requests.get(download_url, headers=headers)
     # monta o caminho completo
    output = os.path.join("Planilhas", "matrizdecontrole.xlsx")
    #valida se a matriz existe e caso verdade, baixa uma cópia do arquivo
    if response.ok:
        with open(output, "wb") as f:
            f.write(response.content)
        log_message("Arquivo Salvo com sucesso")
        print("Arquivo salvo!")
    else:
        #disponibiliza o erro pra troubleshooting
        log_message("Erro:", response.status_code, response.text)
        print("Erro:", response.status_code, response.text)

#Realiza o post do inventário de vulnerabilidades via Microsoft Graph utilizando da biblioteca de requests para montar a requisição da API      
def post_inventario():
    #coleta o token de acesso para realizar o PUT
    log_message("Coletando o token de acesso atual para realização do export do inventário único")
    access_token = get_token()
    #coleta a data no formato mmYYYY (ex 072025) para identificação de histórico de relatório
    mes = obter_mes_ano()
    #id do drive da segurança da informação
    drive_id = "b!aHtbcE4Tg0OBx-yOCoZLoSvxN1dQk5xLv1atrWzVs2WYNtAuJ38ORYMN5HDfSbBt"
    #caminho dentro do drive da segurança da informação em que o relatório será armazenado esse mês serve de base para o script de atualização do inventário unico
    upload_path = f"Processos/Gestão de Vulnerabilidades/Vulnerabilidades/Gitlab/ScanMensal/{mes}/inventariodevulns.csv"
    #url da API para realizar o post do arquivo
    url = f"https://graph.microsoft.com/v1.0/drives/{drive_id}/root:/{upload_path}:/content"
    #define os headers necessários
    headers = {"Authorization": f"Bearer {access_token}"}
    #Abre o inventário para realizar o upload
    with open("Planilhas/inventariodevulns.csv", "rb") as f:
        data = f.read()
    #Realiza o PUT para a API do Graph
    log_message("Realizando o upload do inventário")
    response = requests.put(url, headers=headers, data=data)
    #Coleta o resultado da requisição PUT
    response.raise_for_status()
    #Avisa via terminal o termino do UPLOAD
    log_message("Upload realizado com sucesso")
    print("Upload feito:", response.json()["webUrl"])