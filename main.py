import logging
from datetime import datetime
from microsoftGraph import get_matriz_controle, post_inventario
from listadeativos import *
import os
from reportsDast import coleta_artefatos_gitlab
from inventariodevulns import get_inventario
from lixeira import descarte_artefatos
def obter_data_atual():
    # Pega a data atual
    data_atual = datetime.now()
    # Formata a data no formato ddmmyyyy
    data_formatada = data_atual.strftime("%m%d%Y")
    return data_formatada
#obtem a data atual para criação ou inserção do LOG de execução
date = obter_data_atual()
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename=f'logs/logday{date}.log',  # Nome do arquivo de log
    level=logging.DEBUG,  # Nível de log (DEBUG para capturar todas as mensagens)
    format='%(asctime)s - %(levelname)s - %(message)s',  # Formato das mensagens
)
# Função para registrar mensagens
def log_message(message, level=logging.INFO):
    logging.log(level, message)

#Coleta a matriz onde tem todos os repositórios controlados do Gitlab
log_message("Coletando a matriz de controle")
print("Coletando a matriz de controle")
get_matriz_controle()
#Limpa a matriz para trabalharmos apenas com a lista dos repositórios necessários
log_message("Separando repositórios")
print("Separando repositórios")
repository_list = repositorios_de_coleta()
#Coleta os relatórios gerado pelo gitlab
print("Baixando artefatos do Gitlab")
log_message("Baixando artefatos do Gitlab")
coleta_artefatos_gitlab(repository_list)
#Centraliza os relatórios em um inventário uníco
log_message("Centralizando relatórios")
print("Centralizando relatórios")
get_inventario()
#Realiza o export do relatório para o Onedrive da Segurança 
log_message("Exportando os relatórios")
print("Exportando os relatórios")
post_inventario()
#Descarta os residuos tecnologicos criados pelo script
log_message("Descartando residuos tecnologicos")
print("Descartando residuos tecnologicos")
descarte_artefatos()