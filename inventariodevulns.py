import os
import json
import csv
import logging
from datetime import datetime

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
    filename=f'logs/logday{date}.log', # Nome do arquivo de log
    level=logging.DEBUG,  # Nível de log (DEBUG para capturar todas as mensagens)
    format='%(asctime)s - %(levelname)s - %(message)s',  # Formato das mensagens
)
# Função para registrar mensagens
def log_message(message, level=logging.INFO):
    logging.log(level, message)



#Caminho onde os relatórios do ZAP foram baixados
caminho_base = 'artefatos_baixados'
#arquivo de referencia para upload futuro
saida_csv_unico = "Planilhas/inventariodevulns.csv"   # Nome do CSV único

#Coleta as pastas dos relatórios, pois cada repositório pode ter um nome diferente ou ser removido precisando ser utilizada uma lista dinâmica para o trabalho
def coleta_pasta_dos_relatorios_():
    
    subpastas = [] # define a lista vazia para servir de controle
    #Percorre a lista de diretórios criados no caminho base 
    for nome in os.listdir(caminho_base):
        #pra cada caminho no repositório base ele junta o repositório base com o nome do repositório para rastreamento dinâmico
        caminho_completo = os.path.join(caminho_base, nome)
        #verifica se o repositório realmente existe
        if os.path.isdir(caminho_completo):
            subpastas.append(nome) #adiciona o repositório a lista de download
    return subpastas

def get_inventario():
    log_message("Centralizando inventário")
    relatorios_list = coleta_pasta_dos_relatorios_() #coleta a lista de repositórios para Download
    # 🔥 inventario
    
    inventario_vuln = [] #cria a lista de vulnerabilidades
    #Percorre cada relatório dentro da lista de repositórios
    for relatorio in relatorios_list:
        #coleta o Json do ZAP
        json_input = os.path.join(caminho_base, relatorio, "zap-reports", "zap-report.json")
        #Valida se foi gerado o relatório no repositório e caso não encontre passe para proximo, burlando a condição de parada
        if not os.path.isfile(json_input):
            #informa via terminal qual repositório não gerou relatório
            log_message(f"Arquivo não encontrado: {json_input} - ignorando.")
            print(f"Arquivo não encontrado: {json_input} - ignorando.")
            continue
       #Abre o json usando enconding UTF-8 para compatibilidade com caracteres da lingua portuguesa como:(ç, ã, á, â etc...)
        with open(json_input, encoding='utf-8') as f:
            data = json.load(f)
        #pra cada achado do JSON coleta as informações necessárias
        #Coleta os dados dos sites afetados
        for site in data.get("site", []):
            site_name = site.get("@name", "")
            site_host = site.get("@host", "")
            site_port = site.get("@port", "")
            site_ssl = site.get("@ssl", "")
            #Coleta os dados dos alertas
            for alert in site.get("alerts", []):
                pluginid = alert.get("pluginid", "")
                alertRef = alert.get("alertRef", "")
                alert_name = alert.get("alert", "")
                riskcode = alert.get("riskcode", "")
                riskdesc = alert.get("riskdesc", "")
                confidence = alert.get("confidence", "")
                cweid = alert.get("cweid", "")
                wascid = alert.get("wascid", "")
                desc = alert.get("desc", "")
                solution = alert.get("solution", "")
                otherinfo = alert.get("otherinfo", "")
                reference = alert.get("reference", "")
                #Coleta os dados das instancias
                for instance in alert.get("instances", []):
                    instance_id = instance.get("id", "")
                    uri = instance.get("uri", "")
                    method = instance.get("method", "")
                    param = instance.get("param", "")
                    attack = instance.get("attack", "")
                    evidence = instance.get("evidence", "")
                    instance_otherinfo = instance.get("otherinfo", "")

                    # Adiciona a vulnerabilidade na lista geral
                    inventario_vuln.append({
                        "site_name": site_name,
                        "site_host": site_host,
                        "site_port": site_port,
                        "site_ssl": site_ssl,
                        "pluginid": pluginid,
                        "alertRef": alertRef,
                        "alert_name": alert_name,
                        "riskcode": riskcode,
                        "riskdesc": riskdesc,
                        "confidence": confidence,
                        "cweid": cweid,
                        "wascid": wascid,
                        "desc": desc,
                        "solution": solution,
                        "otherinfo": otherinfo,
                        "reference": reference,
                        "instance_id": instance_id,
                        "uri": uri,
                        "method": method,
                        "param": param,
                        "attack": attack,
                        "evidence": evidence,
                        "instance_otherinfo": instance_otherinfo,
                        "relatorio_origem": relatorio  # Adicional: marcar de qual repositório veio
                    })
    # salva inventário CSV único 
    if inventario_vuln:
        #coleta as colunas
        fieldnames = list(inventario_vuln[0].keys())
        #Cria / reescreve o arquivo de saída
        with open(saida_csv_unico, "w", newline='', encoding='utf-8') as f:
            #inicia o writer
            writer = csv.DictWriter(f, fieldnames=fieldnames) 
            #escreve as colunas
            writer.writeheader() 
            #insere as vulnerabilidades no arquivo
            writer.writerows(inventario_vuln)
        log_message(f"Inventário único gerado com sucesso em: {saida_csv_unico}")
        print(f"Inventário único gerado com sucesso em: {saida_csv_unico}")
    else:
        log_message("Nenhum dado encontrado para exportar.")
        print("Nenhum dado encontrado para exportar.")
        
