# === IMPORTAÇÕES DE BIBLIOTECAS ===
import requests  # Para fazer chamadas HTTP à API do GitLab
import os        # Para manipulação de caminhos e arquivos
import time      # Para pausar entre requisições e evitar limites de rate
import zipfile   # Para descompactar os artefatos ZIP
import logging
import sys
from datetime import datetime

def get_env_or_exit(var_name):
    value = os.getenv(var_name)
    if not value:
        print(f"ERROR: Required environment variable '{var_name}' is not set.")
        sys.exit(1)
    return value
# === CONFIGURAÇÕES GERAIS ===
# URL base do servidor GitLab
GITLAB_URL = 'https://gitlab.meta.com.br'
# Token privado de acesso (variável de ambiente ou literal aqui)
PRIVATE_TOKEN =  get_env_or_exit("GITLAB_ENZO_TOKEN_TEST")
print(f"teste: {PRIVATE_TOKEN}")
# Palavra-chave que identifica o artefato desejado
ARTIFACT_KEYWORD = "zap_dast"
# Diretório local onde os artefatos baixados serão salvos
OUTPUT_DIR = "artefatos_baixados"
# Branch padrão a ser consultada
BRANCH = "develop"
# Headers da requisição para autenticação com o GitLab
HEADERS = {"PRIVATE-TOKEN": PRIVATE_TOKEN}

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

# Coleta o ID numérico do projeto no GitLab dado o caminho do repositório
def get_project_id(repo_path):
    # Monta a URL de consulta à API de projetos
    url = f"{GITLAB_URL}/api/v4/projects/{requests.utils.quote(repo_path, safe='')}"
    # Faz a requisição GET
    resp = requests.get(url, headers=HEADERS)
    # Se a resposta for OK (200), extrai e retorna o ID
    if resp.ok:
        return resp.json()["id"]
    else:
        log_message(f"[!] Projeto não encontrado: {repo_path}")
        print(f"[!] Projeto não encontrado: {repo_path}")
        return None

# Busca os pipelines mais recentes de um projeto (limitados a 10)
def get_pipelines(project_id, branch=None):
    # Monta a URL da API para listar pipelines
    url = f"{GITLAB_URL}/api/v4/projects/{project_id}/pipelines"
    # Parâmetros de ordenação e filtro
    params = {
        "order_by": "updated_at",
        "sort": "desc",
        "per_page": 10
    }
    if branch:
        params["ref"] = branch
    # Envia requisição
    resp = requests.get(url, headers=HEADERS, params=params)
    # Retorna a lista de pipelines se sucesso
    return resp.json() if resp.ok else []

# Busca todos os jobs de um pipeline específico
def get_jobs(project_id, pipeline_id):
    # Monta a URL de consulta
    url = f"{GITLAB_URL}/api/v4/projects/{project_id}/pipelines/{pipeline_id}/jobs"
    # Faz requisição
    resp = requests.get(url, headers=HEADERS)
    # Retorna lista de jobs se sucesso
    return resp.json() if resp.ok else []

# Faz download e extração do artefato de um job específico
def download_artifact(project_id, job, repo_path, pipeline_id):
    # Extrai nome do job e ID
    job_name = job["name"]
    job_id = job["id"]
    # Limpa caracteres problemáticos do nome do repositório para nome do arquivo
    repo_clean = repo_path.replace("/", "_")
    # Define nome do arquivo .zip
    file_name = f"{repo_clean}_pipeline{pipeline_id}_job{job_id}_{job_name}.zip"
    # Caminho de destino para o .zip
    output_path = os.path.join(OUTPUT_DIR, file_name)
    # Caminho para descompactação
    unzip_dir = os.path.join(OUTPUT_DIR, file_name.replace(".zip", ""))

    # Monta URL para baixar o artefato
    url = f"{GITLAB_URL}/api/v4/projects/{project_id}/jobs/{job_id}/artifacts"
    log_message("Baixando o relatório")
    print(f"[+] Baixando artefato: {file_name}")
    # Faz requisição para baixar o artefato
    resp = requests.get(url, headers=HEADERS)
    if resp.ok:
        # Salva arquivo zip localmente
        with open(output_path, "wb") as f:
            f.write(resp.content)
        print(f"Salvo em: {output_path}")

        # Tenta descompactar o artefato
        try:
            with zipfile.ZipFile(output_path, 'r') as zip_ref:
                zip_ref.extractall(unzip_dir)
            log_message("Descompactando o zip do artefato")
            print(f"Descompactado em: {unzip_dir}\n")
        except zipfile.BadZipFile:
            log_message(f"[x] Arquivo ZIP inválido: {output_path}\n")
            print(f"[x] Arquivo ZIP inválido: {output_path}\n")
        return True
    else:
        log_message(f"[x] Falha ao baixar artefato do job {job_id}: {resp.status_code}")
        print(f"[x] Falha ao baixar artefato do job {job_id}: {resp.status_code}")
        return False

# === LÓGICA PRINCIPAL ===
# Função que processa uma lista de repositórios para baixar seus artefatos
def coleta_artefatos_gitlab(repository_list):
    for repo in repository_list:
        log_message("Coletando os artefatos Do Gitlab")
        print(f"\nRepositório: {repo}")
        # Coleta ID do projeto
        project_id = get_project_id(repo)
        if not project_id:
            continue

        # Busca pipelines recentes do branch configurado
        pipelines = get_pipelines(project_id, branch=BRANCH)
        if not pipelines:
            print(f"[x] Nenhum pipeline encontrado para {repo}")
            continue

        artifact_baixado = False

        # Percorre pipelines e jobs para achar artefatos
        for pipeline in pipelines:
            pipeline_id = pipeline["id"]
            jobs = get_jobs(project_id, pipeline_id)
            for job in jobs:
                # Verifica se o job tem artefato e contém a keyword desejada
                if job.get("artifacts_file") and ARTIFACT_KEYWORD in job["name"]:
                    sucesso = download_artifact(project_id, job, repo, pipeline_id)
                    if sucesso:
                        log_message("Artefato Baixado com sucesso")
                        artifact_baixado = True
                        break
            if artifact_baixado:
                break
            
        if not artifact_baixado:
            log_message(f"[x] Nenhum artefato com '{ARTIFACT_KEYWORD}' encontrado para {repo}")
            print(f"[x] Nenhum artefato com '{ARTIFACT_KEYWORD}' encontrado para {repo}")

        # Espera 1 segundo entre repositórios para respeitar limites da API
        time.sleep(1)
