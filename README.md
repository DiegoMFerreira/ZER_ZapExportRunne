# VulnPipeline Exporter DAST

Este projeto automatiza a coleta de relatórios de segurança (DAST) do GitLab, centraliza os dados em um inventário único CSV e exporta o resultado para o OneDrive via Microsoft Graph API. Foi pensado para apoiar o processo de gestão de vulnerabilidades de forma recorrente e padronizada.

---

## 📜 Visão geral

Fluxo principal:

1. **Coleta** a matriz de controle (planilha no OneDrive) para saber quais repositórios possuem DAST ativo.
2. **Baixa** os artefatos dos pipelines do GitLab com relatórios ZAP.
3. **Centraliza** os achados de todos os relatórios em um único CSV.
4. **Exporta** o inventário gerado para uma pasta estruturada no OneDrive.
5. **Limpa** os artefatos locais para manter o ambiente organizado.

---

## 📂 Estrutura do repositório

├── main.py # Script principal que orquestra todo o fluxo
├── microsoftGraph.py # Interação com a API Microsoft Graph (download/upload)
├── reportsDast.py # Coleta de artefatos do GitLab via API
├── inventariodevulns.py # Centralização dos relatórios em um inventário único
├── listadeativos.py # Processamento da matriz de controle
├── lixeira.py # Rotinas de limpeza de artefatos
├── requirements.txt # Dependências Python
└── logs/ # Pasta gerada para armazenar logs de execução

Os logs serão gerados automaticamente na pasta logs/. e podem ser baixados nos artefados gerados pela Pipeline

## Como executar?

Existem 3 maneiras de executar o código sendo elas:
1- Realizar um commit para a branch da main
2- Criar uma nova pipeline para execução
3- Todo dia 1 as 3AM uma pipeline será executada para coleta de dados


🛠️ Dependências
requests

pandas

openpyxl

👨‍💻 Autor
Enzo Krzmienszki Neves