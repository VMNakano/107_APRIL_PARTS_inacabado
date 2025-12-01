# Dockerfile   
#
# Exemplo de arquivo de preparação do container
#
# Verifique o arquivo .dockerignore para assegurar que nenhum arquivo importante 
# para sua aplicação seja ignorado nas cópias


# Arquivo de deploy gerado automaticamente pelo make-deploy da BatchHelper
# Parâmetros:
# Namespace: nd-starters 
# Team: audinovacao 
# BATCH_NAME: example-red-flag 
# APP_NAME: example_red_flag 

# Imagem base
# python-cex:3.10-slim-buster (teoricamente já contem os drivers de banco Oracle e SQL Server)
FROM registry.rancher.tcu.gov.br/public-images/python-cex:3.10-slim-buster

# Instalação das dependências
# Certifique-se que o arquivo requirements.txt esteja comitado em seu repositório git
# Para gerar o arquivo requirements.txt, ative seu ambiente virtual de preferência e excute:
# python -m pip freeze> requirements.txt 
COPY requirements.txt requirements.txt
RUN pip3 install --upgrade pip
RUN pip3 config set global.trusted-host "pypi.org files.pythonhosted.org pypi.python.org pip.cpic.tcu.gov.br"
RUN pip3 config set global.extra-index-url https://pip.cpic.tcu.gov.br/simple/
RUN pip3 install -r requirements.txt


# Copiando os arquivos necessários para o container
# Arquivos de configuração (Obrigatório)
COPY . /app

# Queries (Obrigatório)
#COPY queries /app/queries/ 

# Mappings (Obrigatório)
#COPY mappings /app/mappings/ 

# Módulos python do alerta ou batch
# Adicione todos os módulos python do seu batch.
#COPY alerta /app/alerta/ 

# Scripts base de alertas
#COPY example-red-flag*.py /app/

# Outros scripts .py que estejam na raiz (não recomendado)
#COPY arquivo_python_na_raiz.py /app/

# Seta o ambiente de produção (Obrigatório para executar no Rancher)
ENV APP_ENV=prod

# Comado para execução do Alerta dentro do container usando o disparador da BatchHelper
CMD ["python3", "-m", "batchhelper", "execute-job"]