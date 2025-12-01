# example-red-flag
<img align="right" src="img/inovocto.png"  width="433" height="300">

Sinal de Alerta exemplo para ilustrar o uso da biblioteca BatchHelper.

Este Sinal de Alerta é uma verificação simplificada do pagamento de Beneficio de Amparo Assistencial ao Idoso a pessoa falecida.

Bases utilizadas:
- Macica
- Sirc

Exemplifica a geração e manutenção automática da tabela de controle, funções de precondição e clean-up.

A versão 1.02 já contempla integração automática com a Plataforma de Alertas, Riscos e Tipologias (Parts).

Depende das seguintes bibliotecas:
- [Data Helper](https://srv-scm/audinovacao/datahelper);
- [BatchHelper](https://srv-scm/audinovacao/datahelper).

## Pré-configurações

Todos os exemplos e projetos tem uma pré-configuração de ambiente padrão. Caso já as tenha realizado em outro projeto, pode pular esta etapa e ir para a configuração do seu ambiente virtual.

1) Instalação do <span style="color: green;"><strong>Anaconda</strong></span> ou <span style="color: green;"><strong>miniconda</strong></span>, basta ser realizada apenas uma vez. Se já a fez para outro projeto, pode pular esta etapa.

2) Pré-configuração do <span style="color: blue;"><strong>Git</strong></span>. 

3) Pré-configuração do seu <span style="color: gold;"><strong>ambiente virtual</strong></span>.

4) Pré-configuração do <span style="color: red;"><strong>Pip</strong></span>.

5) Pré-configuração do cliente **Oracle** (no momento, apenas necessários para ambientes **Linux**).


### 1) Instalação Anaconda ou Miniconda (Miniconda recomendado)

Caso você ainda não tenha alguma versão do <span style="color: green;">conda</span> instalado. Baixe e instale o miniconda em sua máquina com a opção user only.

Para baixar a última versão do miniconda no Windows, copie e cole esse comando no *Windows Powershell* ou no *Prompt de Comando*.
```bash
curl https://repo.anaconda.com/miniconda/Miniconda3-latest-Windows-x86_64.exe -o miniconda.exe
```

Instale o miniconda:
- No command prompt do Windows:
```bash
start /wait "" miniconda.exe /S
```
- No terminal do vs code ou no powershell do Windows:
```bash
Start-Process -FilePath ".\miniconda.exe" -ArgumentList "/S" -Wait
```


Apague o instalador do miniconda da sua máquina.
```bash
del miniconda.exe
```


Para ativar o conda no PowerShell e melhorar a integração com o VSCODE, abra **Anaconda PowerShell** prompt e o digite:
```bash
conda init powershell
```


### 2) Pré configuração do Git

Para possibilitar a autenticação git com chaves armazenadas no Windows digite:
```bash
git config --global http.sslbackend schannel
```

### 3) Pré configuração do seu ambiente virtual

Embora seja possível utilizar tanto o venv do Python quanto o conda para a criação de ambientes virtuais, é recomendável optar pelo uso do conda. A razão para isso é que o conda permite especificar a versão do Python a ser utilizada no ambiente virtual, seja por meio do arquivo environment.yml ou diretamente no comando de criação do ambiente. Por outro lado, o venv utiliza a versão do Python que está instalada no sistema. É verdade que o pyenv oferece a capacidade de gerenciar múltiplas versões do Python, todavia, o processo é simplificado ao utilizar o miniconda, tornando-o uma opção mais conveniente para a gestão de ambientes virtuais e versões do Python.

No entanto, para a distribuição de bibliotecas no TCU, foi criado um repositório PyPI (Python Package Index). Por isso, para instalar pacotes python dentro do seu ambiente, será necessário a utilização do 'pip'.

Dessa forma, recomenda-se o *conda* para o gerenciamento do ambiente, e o *pip* para o gerenciamento dos pacotes python.

Para criar um ambiente virtual para seu projeto:
```bash
conda create --name envname python=3.xx

# Ative seu ambiente
conda activate envname
```
**envname** pode ser o nome que vc quiser: data_red_flag_env, myenv, myproject, myunit...<br>**3.xx** é a versão de python do seu projeto, a biblioteca datahelper e batchhelper foram inicialmente desenvolvidas na versão 3.11 do python.


### 4) Pré configuração do Pip

Para a instalação das bibliotecas do TCU é necessário adicionar o repositório PyPI interno do Tribunal.

Como esses comandos alteram o **pip** global, elas só precisam ser realizadas um única vez no seu ambiente de desenvolvimento.

Para adicionar o repositório pip inteno do TCU:

```bash
python -m pip config set global.extra-index-url https://pip.cpic.tcu.gov.br/simple/
```

Para evitar problemas com certificados:

```bash
python -m pip config set global.trusted-host "pypi.org files.pythonhosted.org pypi.python.org pip.cpic.tcu.gov.br"
```

Atualize o pip dentro do seu ambiente:
```bash
python -m pip install --upgrade pip
```

### 5) Pré configuração do Oracle

É necessária a instalação de um cliente Oracle e a confiração do respectivo ORACLE_HOME no Path.

Essa pré-configuração não é necessária caso você apenas utilize o LabContas (SQL Server). Realize apenas no caso de utilização de um banco Oracle no ambiente de desenvolvimento.

#### **Windows**

Caso seja o Windows da estação de trabalho padrão do TCU, não é necessário nenhuma ação pois, sua estação de trabalho já vem com um cliente Oracle e o PATH ajustado.

#### **Linux**

Caso esteja utilizando alguma máquina Linux, verifique se há um cliente Oracle e se a variável de ambiente ORACLE_HOME está configurada.

O comando abaixo irá imprimir o valor da variável de ambiente ORACLE_HOME. Se ORACLE_HOME estiver configurado corretamente, você verá o caminho para o diretório base do Oracle. Se nada for retornado, então a variável ORACLE_HOME não está definida.  

```bash
echo $ORACLE_HOME
```

Se o cliente Oracle estiver instalado, este comando retornará o caminho para o binário sqlplus.
```bash
which sqlplus
```
Caso o cliente Oracle não esteja instalado, instale e configure a variável de ambiente **ORACLE_HOME**.

## Criação e configuração do seu ambiente virtual

Embora seja possível utilizar tanto o venv do Python quanto o conda para a criação de ambientes virtuais, é recomendável optar pelo uso do conda. A razão para isso é que o conda permite especificar a versão do Python a ser utilizada no ambiente virtual, seja por meio do arquivo environment.yml ou diretamente no comando de criação do ambiente. Por outro lado, o venv utiliza a versão do Python que está instalada no sistema. É verdade que o pyenv oferece a capacidade de gerenciar múltiplas versões do Python, todavia, o processo é simplificado ao utilizar o miniconda, tornando-o uma opção mais conveniente para a gestão de ambientes virtuais e versões do Python.

No entanto, para a distribuição de bibliotecas no TCU, foi criado um repositório PyPI (Python Package Index). Por isso, para instalar pacotes python dentro do seu ambiente, será necessário a utilização do 'pip'.

Dessa forma, recomenda-se o *conda* para o gerenciamento do ambiente, e o *pip* para o gerenciamento dos pacotes python.

Para criar um ambiente virtual para seu projeto:
```bash
conda create --name envname python=3.xx

# Ative seu ambiente
conda activate envname
```
**envname** pode ser o nome que vc quiser: data_red_flag_env, myenv, myproject, myunit...<br>**3.xx** é a versão de python do seu projeto, a biblioteca datahelper e batchhelper foram inicialmente desenvolvidas na versão 3.11 do python.

Atualize o pip:
```bash
python -m pip install --upgrade pip
```

## Baixando a aplicação exemplo

Faça o clone deste repositório para o seu diretório de trabalho:
```bash
cd <diretorio_raiz_dos_seus_projetos>
git clone https://<usuario_tcu>git.tcu.gov.br/audinovacao/example-red-flag.git
```
Substitua **<usuario_tcu>** por seu usuário, e.g. https://mirandasgit.tcu.gov.br/audinovacao/example-red-flag.git

Caso o seguinte erro apareça:
```bash
remote: HTTP Basic: Access denied. The provided password or token is incorrect or your account has 2FA enabled and you must
use a personal access token instead of a password. See https://git.tcu.gov.br/help/topics/git/troubleshooting_git#error-on-git-fetch-http-basic-access-denied
fatal: Authentication failed for 'https://git.tcu.gov.br/audinovacao/example-red-flag.git/'
```
Adicione seu usuário ao comando git como mostrado a seguir:
```bash
# substitua 'usuariotcu' pelo seu usuário.
git clone https://usuariotcu@git.tcu.gov.br/audinovacao/example-data-access.git
```

## Instalando a biblioteca BatchHelper e DataHelper

Para instalar a biblioteca há 2 opções: 1) Instalação direta via pip (recomendado) ou 2) Fazer o clone do repósitório e depois instalar localmente (usuário avançado que deseja alterar a batchhelper ou datahelper).

### Instalando direto do repositório do TCU (recomendado)

o comando abaixo instala a biblioteca com todas as dependências necessárias, incluindo outras bibliotecas da audinovação como a datahelper:

```bash
python -m pip install  batchhelper
```

Todas as dependencias necessárias serão atendidas. Outra forma de instalar as dependencias é:

```bash
python -m pip install -r requeriments.txt
```

Caso você tenha problema com certificados, volte para a sessão de pré-configuração do pip.

### Instalando por meio de clone (para usuários avançados)

Faça o clone deste repositório para o seu diretório de trabalho:

```bash
cd <diretorio_raiz_dos_seus_projetos>
git clone https://git.tcu.gov.br/audinovacao/datahelper.git
git clone https://git.tcu.gov.br/audinovacao/batchhelper.git
```

Instale a biblioteca<br>
**Atenção**: altere o diretório para a raiz da biblioteca datahelper e execute o comando a seguir, repita o processo para batchhelper.

```bash
cd <diretorio_raiz_da_biblioteca>
python -m pip install -e .
```

## Testando o alerta exemplo

### Testes automatizados (unitários)

O comando abaixo executa a bateria de testes 
```
cd <diretório raiz da aplicação>
python -m pytest
```

Se ocorrerem erros de acesso aos bancos de dados, verifique suas configurações no diretório *.conf*. São fornecidos exemplos de arquivos de configuração no diretório *example-conf*. Para começar, você pode copiá-los do diretório exemplo para o diretório *.conf*.

## Ambiente de Desenvolvimento

### Configuração do Banco de Dados

#### Criar Schemas

Primeiramente, crie os schemas necessários para a execução do seu alerta. 

Os *schemas* abaixo estão configurados no arguivo *./.conf/table_conf.yml. Caso você configure *schemas* diferentes, lembre-se de alterar o comando abaixo e criá-los na sua base.
```sql
USE BDU_XXXXX;
GO
CREATE SCHEMA controle_dese AUTHORIZATION [TCU\LOGIN];
GO
CREATE SCHEMA temp_dese AUTHORIZATION [TCU\LOGIN];
```
Substitua **BDU_XXXXX**, pelo banco que seu projeto irá utilizar. Normalmente, será o banco da sua unidade.<br>
Substitua **LOGIN** pelo seu usuário do Windows.

### Conceder Grant ao usuário da PARTS
```sql
USE BDU_XXXXX;

CREATE USER USR_EXP_APL_PLATAFOR FOR LOGIN USR_EXP_APL_PLATAFOR;
GRANT CONNECT TO USR_EXP_APL_PLATAFOR;
GRANT SELECT ON controle_dese.alerta_exemplo_01 TO USR_EXP_APL_PLATAFOR;
GRANT SELECT ON controle_dese.tb_controle TO USR_EXP_APL_PLATAFOR;
```
Substitua **alerta_exemplo_01** pela tabela que você coloca na tag <span style="color: aqua;"><strong>table</strong></span> do objeto <span style="color: blue;"><strong>tab_resultado</strong></span> dentro do arquivo <span style="color: purple;"><strong>table_conf.yml</strong></span>.

Exemplo parte do arquivo table_conf.yml:
```javascript
...
     tab_resultado:
          database: u_mirandas
          schema: controle_dese
          table: alerta_exemplo_01 
...          
```
### Execução

```
```


## Ambiente de Produção

### Jenkins

- Link pro [Jenkins](https://jenkins-cex.cpic.tcu.gov.br/);

### Rancher

O Rancher é uma plataforma open-source que serve para administrar uma infraestrutura de Docker e Kubernetes.

- Link pro [Rancher](https://producao.rancher.tcu.gov.br/).

# Novo Projeto (Alerta) a partir desse exemplo

## 1. Clone o projeto 

Clone o projeto base para a sua máquina local com um novo nome de diretório:
```bash
  git clone https://<usuario_tcu>git.tcu.gov.br/audinovacao/example-red-flag.git <novo-nome-do-diretorio>
```
Substitua **<usuario_tcu>** por seu usuário, e.g. https://mirandas@git.tcu.gov.br/audinovacao/example-red-flag.git
Substitua **<novo-nome-do-diretorio>** pelo nome do seu projeto.


## 2.Crie um novo projeto no GitLab.


2.1. Acesse https://git.tcu.gov.br/ no seu navegador e logue com seu usuário:


![Página inicial do GitLab](img/git_login.JPG "Página inicial do GitLab")


2.2. Clique no botão "New Project":


![Home do GitLab após logon](img/git_home.JPG "Home do GitLab após logon")


2.3. Clique no botão "Create Blank Project":


![Clique em criar projeto em branco](img/git_novo_projeto.JPG "Clique em criar projeto em branco")


2.4. Digite o nome do seu novo projeto:

Obs.: Igual ao diretório raiz do seu projeto.


![Digite o nome do seu novo projeto/alerta](img/git_novo_projeto-1.JPG "Digite o nome do seu novo projeto/alerta")


2.5. Escolha o grupo (namespace) do seu núcleo/projeto/unidade:


![Escolha o grupo da sua unidade](img/git_novo_projeto-2.JPG "Escolha o grupo da sua unidade")


2.6. Escolha a visibilidade do seu projeto:

     - Private:
          - Apenas membros do seu grupo, e os que você conceder, terão acesso ao projeto.
     - Internal:
          - Todos os membros do TCU que tiverem login no git poderão visualizar seu projeto.

![Escolha a visibilidade do seu projeto](img/git_novo_projeto-3.JPG "Escolha a visibilidade do seu projeto")


2.7. Desmarque as configurações do projeto (vide imagem) e clique em "Create Project":


![Desmarque 'Inicializar Repositório com README...'](img/git_novo_projeto-4.JPG "Desmarque 'Inicializar Repositório com README...'")


2.8. Copie a URL do seu projeto como mostrado na figura:


![Copie a URL do seu projeto](img/git_novo_alerta-1.JPG "Copie a URL do seu projeto")


## 3. Altere a URL remota do seu repositório local para a URL do novo projeto:

```bash
  cd <diretorio-seu-projeto>
  # exemplo de url de projeto: https://<seu_usuario>@git.tcu.gov.br/audinovacao/novo-alerta.git
  git remote set-url origin <url-do-novo-projeto>
```
Substitua **<usuario_tcu>** por seu usuário, e.g. https://mirandas@git.tcu.gov.br/audinovacao/novo-alerta.git

Por causa de configurações do git na sua máquina, a autenticação pode falhar, caso isso ocorra, lembre de colocar **seu_usuario@** no comando acima. Dessa forma, você obrigará a ativação da autenticação do Windows e após autenticar-se, o comando executará sem falha.


## 4.Envie o código para o novo projeto: 

```bash
  git push -u origin main
```

## 5. Altere os arquivos 

De acordo com as necessidades do seu projeto atualize e altere os arquivos.





