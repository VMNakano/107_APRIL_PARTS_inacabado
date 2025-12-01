#%%
# ----------------------------------------------------------------------------------------------
# SISTEMA APRIL VERSÃO 2024 - DESENVOLVIDO POR VALÉRIA NAKANO

#- INCLUSÃO DE UTILIZAÇÃO DE FOR PARA LISTA DE CLASSES

#- OTIMIZAÇÃO DO PRÉ-TRATAMENTO DE TEXTO DE DESCRIÇÕES DE ITENS

#- OTIMIZAÇÃO DO PRÉ-TRATAMENTO DE TEXTO DE UNIDADES DE FORNECIMENTO DE CLASSE 6505 PARA TODAS AS CLASSES DO GRUPO 65

#- OTIMIZAÇÃO DA ANÁLISE DE TEXTO UTILIZANDO PLN COM DISTÂNCIA DE LEVENSTEIN

# ----------------------------------------------------------------------------------------------

#%%
# 00 - DEFINIR INPUTS --------------------------------------------------------------------------

data_inicial = '2024-10-01'
data_final = '2024-11-01'
lista_classe = [
                6505, 
#                6508,
#                6509,
#                6510,
#                6515,
#                6520,
#                6525,
#                6530,
#                6532,
#                6540,
#                6545,
#                6550
                 ]

# 0 - INSTALAR BIBLIOTECAS ---------------------------------------------------------------------

#pip install pandas==2.2.3
#pip install numpy==1.23.5
##pip install sqlalchemy==2.0.23 # NÃO INSTALEI ESTE NO AMBIENTE DO TCU, PORQUE JÁ USA SQLALCHEMY NA DATAHELPER
#python -m pip install statsmodels==0.14.3 

#pip install python-Levenshtein==0.21.0
#pip install nltk==3.7
#pip install requests==2.28.1

#pip install unidecode
#pip install datetime

# 1 - LIGAR BIBLIOTECAS ------------------------------------------------------------------------

# Ignorar warnings

import warnings                   # módulo para controlar como as mensagens de aviso são exibidas
warnings.filterwarnings('ignore') # comando para para ignorar os avisos durante a execução do código 

# Importar Bibliotecas

import pandas as pd               # biblioteca para manipulação de dados em formato de dataframe
import numpy as np                # biblioteca para operações matemáticas multidimensionais
import sqlalchemy as sa           # biblioteca para usar SQL server ou oracle 
##import statsmodels                # biblioteca para fazer cálculos estatísticos

import Levenshtein                # biblioteca para calcular distância de Levenshtein
import nltk                       # biblioteca para processamento de linguagem natural (NLP)
from nltk import word_tokenize    # função para dividir um texto em palavras individuais (tokens)
nltk.download('punkt')            # download dos dados necessários para a tokenização de palavras usando o NLTK 
##import requests                   # biblioteca para interagir com APIs e fazer requisições HTTP

import unidecode                  # biblioteca para transformar caracteres especiais
##import datetime                   # biblioteca para formatar datas e horários
##from datetime import timedelta, datetime, date
import re                         # biblioteca para espressões regulares (regex)

##from calendar import monthrange   # biblioteca para obter o dia da semana do primeiro dia do mês e o número de dias no mês
##import sys                        # biblioteca para funcionalidades relacionadas ao sistema
##import unicodedata                # biblioteca para manipular strings (ex: ç para "c" + "cedilha")
##import math                       # biblioteca para operações matemáticas

#%%

# 2 - LIGAR FUNÇÕES ----------------------------------------------------------------------------

################################################################################################
# 2.1 - FUNÇÃO PARA OBTER DADOS CATMAT

def obter_catmat_excel():

    # Obter tabela catmat do arquivo excel
    io = "DADOS/CATMAT.xlsx"                                # ESTÁ SALVO ASSIM NO MEU COMPUTADOR 
    # Obter tabela catmat da internet www.gov.br
    #io = r'https://www.gov.br/compras/pt-br/acesso-a-informacao/consulta-detalhada/planilha-catmat-catser/catmat.xlsx/@@download/file/catmat.xlsx'

    nome_planilha = 'Lista CATMAT'
    header=5
    usecols=("A:K")

    catmat = pd.read_excel(io, sheet_name=nome_planilha, skiprows=header, usecols=usecols)
    catmat.columns= ['Tipo', 'CodGrupo', 'NomeGrupo','CodClasse', 'NomeClasse', 'CodPDM', 'NomePDM',
                     'CodBRitem','NomeBRitem', 'Sit_Atual', 'Item_Sustentavel'] 
    
    return catmat

################################################################################################
# 2.2 - FUNÇÕES PARA OBTER DADOS DE AQUISIÇÃO

def obter_df_excel():

    # Obter tabela catmat do arquivo excel
    io = "DADOS/APRIL_dados_1k.xlsx"                                # ESTÁ SALVO ASSIM NO MEU COMPUTADOR 
    #io = "DADOS/APRIL_6508_2020_a_2024_.xlsx"                                  # ESTÁ SALVO ASSIM NO MEU COMPUTADOR 
    
    nome_planilha = 'dados'
    usecols=("A:AF")

    df = pd.read_excel(io, sheet_name=nome_planilha, usecols=usecols)
    df.columns= ['CodUnItem', 'NumItem', 'CodGrup', 'NomeGrup', 'CodClass', 'NomeClass', 'CodPDM', 'NomePDM',
                 'Tem_Cod_BR', 'CodItem', 'NomeItem', 'DescItem',
                 'DescForn', 'MarcaForn',
                 'prgIndSRP', 'StatusItem', 'QdeItem', 'ValUnitHomItem', 'DataHomPreg', 'MesHomPreg',
                 'UnidFornItem', 'CodPreg', 'id_externo', 'RegItem', 'UFItem', 'MunItem',
                 'CodUasg', 'NomeUasg', 'NumPreg', 'TipoItem', 'ObjPreg', 'OrigemDado']

    return df

def obter_df_sql_server(data_inicial, data_final, classe):
    # Obter dados com SQL SERVER
    # fomato do input: YYYY-MM-DD
    
    engine = sa.create_engine('mssql+pyodbc://@LABCONTAS')
    df = pd.read_sql(sql=f'''

    --10x_APRIL_SQL_precos_2024_2fontes_TCU.sql

    WITH COMPRASNET AS (                           ---- 10b_APRIL_SQL_precos_2023_comprasnet.sql

    SELECT *
    FROM

    (
    SELECT DISTINCT

    CAST(preg_i.[ipgCod] AS INTEGER) AS CodUnItem -- Código do item gerado na gravação do registro (identificação única). Este é o número do item que é utilizado internamento pelo sistema.
    ,CAST(preg_i.[ipgItem] AS INTEGER) AS NumItem  -- Identifica o item de um pregão pelo código que o usuário o cadastrou no sistema divulgação. Este é o número do item que aparece para os usuários.

    ,CAST(CASE
        WHEN itens_m1.[CODIGO_MATERIAL] IS NOT NULL 
        THEN grupo_m1.[codgrpmat]
        ELSE grupo_m2.[codgrpmat]
    END AS INTEGER) AS CodGrup                     -- Código do grupo do material gerado na gravação do registro (identificação única). Este é o número do grupo do material  que é utilizado internamento pelo sistema.

    ,CASE
        WHEN itens_m1.[CODIGO_MATERIAL] IS NOT NULL 
        THEN LOWER(grupo_m1.[nomgrpmat]) 
        ELSE LOWER(grupo_m2.[nomgrpmat]) 
    END AS NomeGrup                                -- Nome do grupo de material.

    ,CAST(CASE
        WHEN itens_m1.[CODIGO_MATERIAL] IS NOT NULL 
        THEN classe_m1.[codclassemat]
        ELSE classe_m2.[codclassemat]
    END AS INTEGER) AS CodClass                    -- Código da classe do material gerado na gravação do registro (identificação única). Este é o número da classe do material que é utilizado internamento pelo sistema.

    ,CASE
        WHEN itens_m1.[CODIGO_MATERIAL] IS NOT NULL 
        THEN LOWER(classe_m1.[nomclassemat]) 
        ELSE LOWER(classe_m2.[nomclassemat]) 
    END AS NomeClass                               -- Nome da classe do material.

    ,CAST(CASE
        WHEN itens_m1.[CODIGO_MATERIAL] IS NOT NULL 
        THEN mat1.[codconjmat]
        ELSE preg_i.[codmat]
    END AS INTEGER) AS CodPDM                      -- Código do material (PDM).

    ,CASE
        WHEN itens_m1.[CODIGO_MATERIAL] IS NOT NULL 
        THEN LOWER(mat1.[nomconjmat]) 
        ELSE LOWER(mat2.[nomconjmat]) 
    END AS NomePDM                                 -- Nome do material (PDM).

    ,CAST(CASE
        WHEN itens_m1.[CODIGO_MATERIAL] IS NOT NULL 
        THEN 1
        ELSE 0
    END AS INTEGER) AS Tem_Cod_BR                  -- Informa se o CodItem é o CodBR: 1 – Sim / 0 – Não.

    ,CAST(preg_i.[codmat] AS INTEGER) AS CodItem   -- Código BR do material a que corresponde um determinado item de pregão.
    ,LOWER(preg_i.[ipgNomeItem]) AS NomeItem       -- Nome BR do material, de acordo com tb_material.
    ,LOWER(preg_i.[ipgDescricao]) AS DescItem      -- Descrição complementar de um determinado item (pode estar preenchido ou não pelo gestor).

--    ,CAST(CASE
--        WHEN LOWER(preg_i.[ipgNomeItem]) = LOWER(SUBSTRING(preg_i.[ipgDescricao], 1, LEN(preg_i.[ipgNomeItem]))) 
--        THEN LOWER(preg_i.[ipgDescricao])
--        ELSE LOWER(CONCAT(preg_i.[ipgNomeItem], ' ', preg_i.[ipgDescricao]))
--    END AS VARCHAR(8000)) AS NomeDescItem                            -- Concatenação de NomeItem e DescItem.

    ,CAST(LOWER(prop_i.[ippDescrFornec]) AS VARCHAR(8000)) AS DescForn    -- Descrição do item informada pelo fornecedor.
    ,LOWER(prop_i.[ippMarcaFornec]) AS MarcaForn   -- Marca do item de material que o fornecedor está vendendo.

    ,CAST(preg.[prgIndSRP] AS VARCHAR) AS prgIndSRP      -- Indicador de pregão por SRP: S – Sim / N – Não.
    --,preg_i.[spgCod]                             -- Código do status do item de pregão conforme tbb_statuspregaoitem

    ,CASE
        WHEN preg_i.[spgCod] IN (8, 9) 
        THEN 'sucesso'                             -- 8 (item homologado) ou 9 (item adjudicado) é sucesso
        WHEN preg_i.[spgCod] IN (156, 177) 
        THEN 'fracasso'                            -- 156 (item fracassado) ou 177 (item deserto) é fracasso
    END AS StatusItem           

    ,CAST(preg_i.[ipgQuantidade] AS FLOAT) AS QdeItem             -- Quantidade de material que a UASG quer adquirir.

    ,CAST(CASE
        WHEN preg.[prgIndSRP] = 'S' AND preg_i.[spgCod] IN (8, 9) 
        THEN                                       -- (filtros em amarelo)
        CASE
            WHEN preg_i.[ipgItem] > 0 AND preg_i.[ipgFormaJulg]='V' AND (prop_i.[ippValNegAceit] IS NULL OR prop_i.[ippValNegAceit] = 0) -- (filtros em laranja)
                THEN prop_i.[ippLanceMinClassif]                                                              -- situação 1.1 (OK)
            WHEN preg_i.[ipgItem] > 0 AND preg_i.[ipgFormaJulg]='V' AND prop_i.[ippValNegAceit] IS NOT NULL AND prop_i.[ippValNegAceit] <> 0 -- (filtros em laranja)
                THEN prop_i.[ippValNegAceit]                                                                  -- situação 1.2 (OK)
            WHEN preg_i.[ipgItem] > 0 AND preg_i.[ipgFormaJulg]='D' AND (prop_i.[ippValNegAceit] IS NULL OR prop_i.[ippValNegAceit] = 0) -- (filtros em laranja)
                THEN preg_i.[ipgValorRef]*(1+prop_i.[ippLanceMinClassif]/100)                                 -- situação 2.1 (OK)
            WHEN preg_i.[ipgItem] > 0 AND preg_i.[ipgFormaJulg]='D' AND prop_i.[ippValNegAceit] IS NOT NULL AND prop_i.[ippValNegAceit] <> 0 -- (filtros em laranja)
                THEN preg_i.[ipgValorRef]*(1-prop_i.[ippValNegAceit]/100)                                     -- situação 2.2 (OK)
        END

        WHEN preg.[prgIndSRP] = 'N' AND preg_i.[spgCod] IN (8, 9) 
        THEN                                       -- (filtros em amarelo)
        CASE
            WHEN preg_i.[ipgItem] > 0 AND preg_i.[ipgFormaJulg]='V' AND (prop_i.[ippValNegAceit] IS NULL OR prop_i.[ippValNegAceit] = 0) -- (filtros em laranja)
                THEN prop_i.[ippLanceMinClassif]/NULLIF(preg_i.[ipgQuantidade], 0)                              -- situação 3.1 (OK)
            WHEN preg_i.[ipgItem] > 0 AND preg_i.[ipgFormaJulg]='V' AND prop_i.[ippValNegAceit] IS NOT NULL AND prop_i.[ippValNegAceit] <> 0 -- (filtros em laranja)
                THEN prop_i.[ippValNegAceit]/NULLIF(preg_i.[ipgQuantidade], 0)                                  -- situação 3.2 (OK)
            WHEN preg_i.[ipgItem] > 0 AND preg_i.[ipgFormaJulg]='D' AND (prop_i.[ippValNegAceit] IS NULL OR prop_i.[ippValNegAceit] = 0) -- (filtros em laranja)
                THEN preg_i.[ipgValorRef]*(1+prop_i.[ippLanceMinClassif]/100)/NULLIF(preg_i.[ipgQuantidade], 0) -- situação 4.1 (OK)
            WHEN preg_i.[ipgItem] > 0 AND preg_i.[ipgFormaJulg]='D' AND prop_i.[ippValNegAceit] IS NOT NULL AND prop_i.[ippValNegAceit] <>0 -- (filtros em laranja)
                THEN preg_i.[ipgValorRef]*(1-prop_i.[ippValNegAceit]/100)/NULLIF(preg_i.[ipgQuantidade], 0)     -- situação 4.2 (sem ocorrência)
        END
    END AS FLOAT) AS ValUnitHomItem

    --,SQL_VARIANT_PROPERTY(CAST(preg.[prgDataHom] AS DATETIME), 'BaseType') AS TipoBase1A
    ,CAST(preg.[prgDataHom] AS DATETIME) AS DataHomPreg          -- Data em que o resultado da aquisição foi homologada pela autoridade competente.
    --,SQL_VARIANT_PROPERTY(CAST(EOMONTH(preg.[prgDataHom]) AS DATETIME), 'BaseType') AS TipoBase1B
    ,CAST(EOMONTH(preg.[prgDataHom]) AS DATETIME) AS MesHomPreg  -- Mês/Ano em que o resultado da aquisição foi homologada pela autoridade competente.

    ,LOWER(preg_i.[ipgUnidForn]) AS UnidFornItem   -- Unidade de fornecimento do material.

    ,CAST(preg.[prgCod] AS VARCHAR) AS CodPreg     -- Código do pregão gerado no momento da criação do registro.

    ,CONCAT(RIGHT(CONCAT('000000',preg.[coduasg]),6),'05',RIGHT(CONCAT('000000000',preg.[numprp]),9)) AS id_externo -- Concatenação de número de código da Uasg e número do pregão

    ,CASE
        WHEN uf1.[ID_LCAL_REGIAO] IS NULL 
        THEN UPPER(uasg.[ID_LCAL_REGIAO_UNIDADE])
        ELSE UPPER(uf1.[ID_LCAL_REGIAO])
    END AS RegItem                                  -- Região que receberá o item.

    ,CASE
        WHEN preg_i.[coduf] IS NULL 
        THEN UPPER(uasg.[ID_LCAL_UF_UNIDADE])
        ELSE UPPER(preg_i.[coduf])
    END AS UFItem                                   -- UF do Município que receberá o item.

    ,CASE
        WHEN muni2.[nommun] IS NULL 
        THEN UPPER(muni1.[DS_LCAL_MUNICIPIO])
        ELSE UPPER(muni2.[nommun])
    END AS MunItem                                  -- nome do Município que receberá o item

    ,CAST(preg.[coduasg] AS INTEGER) AS CodUasg                      -- Código da UASG responsável pelo pregão.
    ,uasg.[NO_UNDD_UNIDADE] AS NomeUasg             -- Nome da UASG responsável pelo pregão.
    ,CAST(preg.[numprp] AS INTEGER) AS NumPreg                       -- Número do pregão naquela UASG, composto por 9 posições (5 primeiras são o número do pregão naquele ano e as 4 subsequentes são o ano de realização do pregão).
    ,CAST(preg_i.[ipgIdentMat] AS VARCHAR) AS TipoItem               -- Indicador do código codmat: S–Serviço / M–Material / G–Grupo.
    ,LOWER(preg.[prgObjeto]) AS ObjPreg             -- Descrição do objeto de um pregão.

    ,CASE
        WHEN preg.[modprp]=5 
        THEN 'Lei 10.520-2002'
        ELSE 'Lei 8.666-1993'
    END AS OrigemDado                               -- Origem do Dado

    FROM
    (/****** UNION PARA REUNIR [tbl_Pregao] E [tbl_Pregao_hist] ******/
    SELECT                                          --[tbl_Pregao]
    [prgCod]
    ,[coduasg]
    ,[modprp]=5
    ,[numprp]
    ,[prgObjeto]
    ,[prgDescricao]
    ,[prgDataAbertura]
    ,[prgStatus]
    ,[prgDataHom]
    ,[prgProcesso]
    ,[prgIndSRP]
    ,[prgCodEvento]
    ,[prgIndElet]
    ,[prgIndICMS]
    FROM [BD_COMPRASNET].[dbo].[tbl_Pregao]
    UNION
    SELECT                                          --[tbl_Pregao_hist]
    [prgCod]
    ,[coduasg]
    ,[modprp]=5
    ,[numprp]
    ,[prgObjeto]
    ,[prgDescricao]
    ,[prgDataAbertura]
    ,[prgStatus]
    ,[prgDataHom]
    ,[prgProcesso]
    ,[prgIndSRP]
    ,[prgCodEvento]
    ,[prgIndElet]
    ,[prgIndICMS]
    FROM [BD_COMPRASNET].[dbo].[tbl_Pregao_hist]
    ) AS preg

    /* DADOS DA LICITAÇÃO */

    LEFT JOIN [BD_SIASG].[dbo].[D_UNDD_UNIDADE] AS uasg ON (uasg.[ID_UNDD_UNIDADE]=preg.[coduasg] )
    LEFT JOIN [BD_SIASG].[dbo].[D_LCAL_MUNICIPIO] AS muni1 ON uasg.[ID_LCAL_MUNICIPIO_UNIDADE] = muni1.[ID_LCAL_MUNICIPIO]

    /* DADOS DO ITEM */

    LEFT JOIN [BD_COMPRASNET].[dbo].[tbl_pregaoitem] AS preg_i ON (preg_i.[prgCod]=preg.[prgCod])
    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_municipio] AS muni2 ON preg_i.[codmun]=muni2.[codmun]
    LEFT JOIN [BD_SIASG].[dbo].[D_LCAL_UF] AS uf1 ON preg_i.[coduf] = uf1.[ID_LCAL_UF]

    /* DADOS DO FORNECEDOR */

    LEFT JOIN [BD_COMPRASNET].[dbo].[tbl_PropostaItem] AS prop_i ON (prop_i.[ipgCod] = preg_i.[ipgCod] AND prop_i.[ippIndAdjudicado]='S' AND preg_i.[ipgItem] > 0)
    LEFT JOIN [BD_COMPRASNET].[dbo].[tbl_PropostaItemAux] AS prop_i_aux ON prop_i_aux.[ipgCod]=preg_i.[ipgCod]  --------------------

    /* DADOS DO MATERIAL */

    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_itens_material] AS itens_m1 ON preg_i.[codmat]=itens_m1.[CODIGO_MATERIAL]
    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_material] AS mat1 ON itens_m1.[CODIGO_PDM] = mat1.[codconjmat]
    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_classe_material] AS classe_m1 ON itens_m1.[CLASSE_MATERIAL]=classe_m1.[codclassemat]
    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_grupo_material] AS grupo_m1 ON classe_m1.[codgrpmat] = grupo_m1.[codgrpmat]

    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_itens_material] AS itens_m2 ON preg_i.[codmat]=itens_m2.[CODIGO_PDM]
    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_material] AS mat2 ON itens_m2.[CODIGO_PDM] = mat2.[codconjmat]
    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_classe_material] AS classe_m2 ON itens_m2.[CLASSE_MATERIAL]=classe_m2.[codclassemat]
    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_grupo_material] AS grupo_m2 ON classe_m2.[codgrpmat] = grupo_m2.[codgrpmat]

    WHERE preg_i.[ipgItem] > 0                      -- pega só itens e não grupo
    AND preg_i.[ipgIdentMat]='M'                    -- pega só materiais
    AND preg.[prgDataHom]>='{data_inicial} 00:00:00.000000' AND preg.[prgDataHom]<'{data_final} 00:00:00.0000000'  -- pregões homologados neste período
    --AND preg.[prgDataHom]>='2023-12-01 00:00:00.000' AND preg.[prgDataHom]<'2024-09-01 00:00:00.000' -- pregões homologados neste período
    AND preg_i.[spgCod] IN (8, 9)                   -- item está com status homologado ou adjudicado
    --AND (classe_m1.[codclassemat]={classe} OR classe_m2.[codclassemat]={classe})            -- busca classe drogas e medicamentos
    AND (classe_m1.[codclassemat]={classe} OR classe_m2.[codclassemat]={classe})   -- define a classe de materiais que se deseja pesquisar

    ) AS TESTE

    --WHERE TESTE.CodClass={classe} AND TESTE.ValUnitHomItem > 0
    WHERE TESTE.CodClass={classe} AND TESTE.ValUnitHomItem > 0

    --ORDER BY CodItem, MesHomPreg, RegItem, UFItem

    ),

    COMPRAS AS (                                    ---- 10b_APRIL_SQL_precos_2024_compras.sql

    SELECT *

    FROM (

    SELECT
    CAST(item.[ID] AS INTEGER) AS CodUnItem        -- Código do item gerado na gravação do registro (identificação única). Este é o número do item que é utilizado internamento pelo sistema.
    ,CAST(item.[NUMERO_ITEM] AS INTEGER) AS NumItem -- Identifica o item de um pregão pelo código que o usuário o cadastrou no sistema divulgação. Este é o número do item que aparece para os usuários.

    ,CAST(CASE
        WHEN itens_m1.[CODIGO_MATERIAL] IS NOT NULL 
        THEN grupo_m1.[codgrpmat]
        ELSE grupo_m2.[codgrpmat]
    END AS INTEGER) AS CodGrup                      -- Código do grupo do material gerado na gravação do registro (identificação única). Este é o número do grupo do material  que é utilizado internamento pelo sistema.

    ,CASE
        WHEN itens_m1.[CODIGO_MATERIAL] IS NOT NULL 
        THEN LOWER(grupo_m1.[nomgrpmat]) 
        ELSE LOWER(grupo_m2.[nomgrpmat]) 
    END AS NomeGrup                                -- Nome do grupo de material.

    ,CAST(CASE
        WHEN itens_m1.[CODIGO_MATERIAL] IS NOT NULL 
        THEN classe_m1.[codclassemat]
        ELSE classe_m2.[codclassemat]
    END AS INTEGER) AS CodClass                     -- Código da classe do material gerado na gravação do registro (identificação única). Este é o número da classe do material que é utilizado internamento pelo sistema.

    ,CASE
        WHEN itens_m1.[CODIGO_MATERIAL] IS NOT NULL 
        THEN LOWER(classe_m1.[nomclassemat]) 
        ELSE LOWER(classe_m2.[nomclassemat]) 
    END AS NomeClass                               -- Nome da classe do material.

    ,CAST(CASE
        WHEN itens_m1.[CODIGO_MATERIAL] IS NOT NULL 
        THEN mat1.[codconjmat]
        ELSE mat2.[codconjmat]
    END AS INTEGER) AS CodPDM                       -- Código do material (PDM)

    ,CASE
        WHEN itens_m1.[CODIGO_MATERIAL] IS NOT NULL 
        THEN LOWER(mat1.[nomconjmat]) 
        ELSE LOWER(mat2.[nomconjmat]) 
    END AS NomePDM                                 -- Nome do material (PDM).

    ,CAST(CASE
        WHEN itens_m1.[CODIGO_MATERIAL] IS NOT NULL 
        THEN 1
        ELSE 0
    END AS INTEGER) AS Tem_Cod_BR                  -- Informa se o CodItem é o CodBR: 1 – Sim / 0 – Não.

    ,CAST(item.[CODIGO_ITEM_CATALOGO] AS INTEGER) AS CodItem        -- Código do material a que corresponde um determinado item de pregão.
    ,item.[DESCRICAO] AS NomeItem                  -- Nome do item, de acordo com tb_material.
    ,LOWER(item.[DESCRICAO_DETALHADA]) AS DescItem -- Descrição complementar de um determinado item (pode estar preenchido ou não pelo gestor).

--    ,CAST(CASE
--        WHEN LOWER(item.[DESCRICAO]) = LOWER(SUBSTRING(item.[DESCRICAO_DETALHADA], 1, LEN(item.[DESCRICAO]))) 
--        THEN LOWER(item.[DESCRICAO_DETALHADA])
--        ELSE LOWER(CONCAT(item.[DESCRICAO], ' ', item.[DESCRICAO_DETALHADA]))
--    END AS VARCHAR(8000)) AS NomeDescItem          -- Concatenação de NomeItem e DescItem.

    ,CAST(prop_i.[DESCRICAO_DETALHADA] AS VARCHAR(8000)) AS DescForn      -- Descrição do item informada pelo fornecedor.
    ,prop_i.[MODELO_VERSAO] AS MarcaForn           -- Marca do item de material que o fornecedor está vendendo.

    ,CAST(CASE
        WHEN comp.[CARACTERISTICA] = 2 
        THEN 'S'                                   -- compra é Registro de preço/SRP (2) -> Sim
        ELSE 'N'                                   -- compra é Tradicional/SISPP (1)     -> Não
    END AS VARCHAR) AS prgIndSRP                         -- Indicador de pregão por SRP: S – Sim / N – Não.

    /*
    ,CASE
        WHEN item.[HOMOLOGADO] = 'S'               --  Indica se a compra foi homologada(S/N), 
        THEN 8                                     --  Indica se a compra foi homologada(S/N), no comprasnet 8 = homologada 
        ELSE 0
    END AS spgCod                                  -- Código do status do item de pregão conforme tbb_statuspregaoitem
    */

    ,CASE
        WHEN item.[HOMOLOGADO] = 'S'               --  Indica se a compra foi homologada(S/N)
        THEN 'sucesso'                             -- Sim é sucesso
        ELSE 'fracasso'                            -- Não é fracasso
    END AS StatusItem           

    ,CAST(item.[QUANTIDADE_SOLICITADA] AS FLOAT) AS QdeItem       -- Quantidade de material que a UASG quer adquirir.

    --,item.[VALOR_ESTIMADO]
    ,CAST(prop_i.[VALOR_LANCE_CALCULADO] AS FLOAT) AS ValUnitHomItem

    --,SQL_VARIANT_PROPERTY(CAST(item.[DATA_HORA_HOMOLOGACAO] AS DATETIME), 'BaseType') AS TipoBase1A
    ,CAST(item.[DATA_HORA_HOMOLOGACAO] AS DATETIME) AS DataHomPreg          -- Data em que o resultado da aquisição foi homologada pela autoridade competente.
    --,SQL_VARIANT_PROPERTY(CAST(EOMONTH(item.[DATA_HORA_HOMOLOGACAO]) AS DATETIME), 'BaseType') AS TipoBase1B
    ,CAST(EOMONTH(item.[DATA_HORA_HOMOLOGACAO]) AS DATETIME) AS MesHomPreg  -- Mês/Ano em que o resultado da aquisição foi homologada pela autoridade competente.

    ,item.[UNIDADE_FORNECIMENTO] AS UnidFornItem

    ,CAST(comp.[CHAVE_COMPRA_PNCP] AS VARCHAR) AS CodPreg -- Código da aquisição no PNCP

    ,CONCAT(RIGHT(CONCAT('000000',comp.[NUMERO_UASG]),6),RIGHT(CONCAT('00',comp.[CODIGO_MODALIDADE]),2),RIGHT(CONCAT('000000000',CONCAT(comp.[NUMERO_COMPRA], comp.[ANO_COMPRA])),9)) AS id_externo -- Concatenação de número de código da Uasg, modalidade e número da licitação

    ,UPPER(uasg.[ID_LCAL_REGIAO_UNIDADE]) AS RegItem   -- Região da UASG
    ,UPPER(uasg.[ID_LCAL_UF_UNIDADE]) AS UFItem    -- UF da UASG
    ,UPPER(muni1.[DS_LCAL_MUNICIPIO]) AS MunItem   -- nome do Município da UASG

    ,CAST(comp.[NUMERO_UASG] AS INTEGER) AS CodUasg                 -- Código da UASG responsável pela aquisição.
    ,uasg.[NO_UNDD_UNIDADE] AS NomeUasg            -- Nome da UASG responsável pela aquisição.

    ,CAST(CONCAT(comp.[NUMERO_COMPRA], comp.[ANO_COMPRA]) AS INTEGER) AS NumPreg -- Número da aquisição naquela UASG, composto por 9 posições (5 primeiras são o número do pregão naquele ano e as 4 subsequentes são o ano de realização do pregão).

    ,CAST(item.[TIPO_ITEM_CATALOGO] AS VARCHAR) AS TipoItem         -- Indicador do código codmat: S–Serviço / M–Material / G–Grupo.
    ,comp.[OBJETO] AS ObjPreg                      -- Descrição do objeto de um pregão.

    ,CASE
        WHEN item.[CODIGO_ITEM_CATALOGO] IS NOT NULL
        THEN 'Lei 14.133-2021'
        ELSE 'Lei 14.133-2021'
    END AS OrigemDado                               -- Origem do Dado

    FROM [BD_COMPRAS_FASE_EXTERNA].[dbo].[COMPRA] AS comp

    /* DADOS DA LICITAÇÃO */

    LEFT JOIN [BD_SIASG].[dbo].[D_UNDD_UNIDADE] AS uasg ON (uasg.[ID_UNDD_UNIDADE]=comp.[NUMERO_UASG] )
    LEFT JOIN [BD_SIASG].[dbo].[D_LCAL_MUNICIPIO] AS muni1 ON uasg.[ID_LCAL_MUNICIPIO_UNIDADE] = muni1.[ID_LCAL_MUNICIPIO]

    /* DADOS DO ITEM */

    LEFT JOIN [BD_COMPRAS_FASE_EXTERNA].[dbo].[ITEM] AS item ON (comp.[NUMERO_UASG] = item.[NUMERO_UASG] AND 
    comp.[CODIGO_MODALIDADE] = item.[CODIGO_MODALIDADE] AND
    comp.[NUMERO_COMPRA] = item.[NUMERO_COMPRA] AND
    comp.[ANO_COMPRA] = item.[ANO_COMPRA])

    /* DADOS DO MATERIAL */

    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_itens_material] AS itens_m1 ON item.[CODIGO_ITEM_CATALOGO]=itens_m1.[CODIGO_MATERIAL]
    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_material] AS mat1 ON itens_m1.[CODIGO_PDM] = mat1.[codconjmat]
    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_classe_material] AS classe_m1 ON itens_m1.[CLASSE_MATERIAL]=classe_m1.[codclassemat]
    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_grupo_material] AS grupo_m1 ON classe_m1.[codgrpmat] = grupo_m1.[codgrpmat]

    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_itens_material] AS itens_m2 ON item.[CODIGO_ITEM_CATALOGO]=itens_m2.[CODIGO_PDM]
    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_material] AS mat2 ON itens_m2.[CODIGO_PDM] = mat2.[codconjmat]
    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_classe_material] AS classe_m2 ON itens_m2.[CLASSE_MATERIAL]=classe_m2.[codclassemat]
    LEFT JOIN [BD_COMPRASNET].[dbo].[tb_grupo_material] AS grupo_m2 ON classe_m2.[codgrpmat] = grupo_m2.[codgrpmat]

    /* DADOS DA PROPOSTA DO ITEM */

    LEFT JOIN [BD_COMPRAS_FASE_EXTERNA].[dbo].[PROPOSTA_ITEM] AS prop_i ON (prop_i.[ID_ITEM] = item.[ID] AND prop_i.[SITUACAO] = 6)

    WHERE item.[TIPO_ITEM_CATALOGO]='M'           -- pega só materiais
    AND item.[DATA_HORA_HOMOLOGACAO]>='{data_inicial} 00:00:00.000000' AND item.[DATA_HORA_HOMOLOGACAO]<'{data_final} 00:00:00.000000' -- aquisições homologadas neste período
    --AND item.[DATA_HORA_HOMOLOGACAO]>='2023-01-01 00:00:00.000' AND item.[DATA_HORA_HOMOLOGACAO]<'2024-09-01 00:00:00.000'                 -- aquisições homologadas neste período
    AND item.[HOMOLOGADO] = 'S'                   -- item está com status homologado
    --AND (classe_m1.[codclassemat]={classe} OR classe_m2.[codclassemat]={classe})                     -- define a classe de materiais que se deseja pesquisar
    AND (classe_m1.[codclassemat]={classe} OR classe_m2.[codclassemat]={classe})                                                                   -- define a classe de materiais que se deseja pesquisar
    AND prop_i.[SITUACAO] = 6                     -- "6":"Proposta adjudicada"

    ) AS TESTE2

    WHERE TESTE2.CodClass={classe} AND TESTE2.ValUnitHomItem > 0

    --ORDER BY CodItem, MesHomPreg, RegItem, UFItem
    )

    SELECT * 
    FROM COMPRASNET

    UNION

    SELECT *
    FROM COMPRAS

    ORDER BY CodItem, MesHomPreg, RegItem, UFItem

    ''', con=engine)

    return df

################################################################################################
# 2.3 - FUNÇÕES PARA FORMATAR DADOS - FLOAT (DEVE ESTAR ACIMA DO SET OPTION)

def formatar_float(valor, precisao=4): # MODIFICADO COPILOT
    if valor is None:
        return None
    try:
        valor = float(valor)
        s_valor = ('{:.' + str(precisao) + 'f}').format(valor)
        return s_valor
    except:
        return None

# Definir Opções

pd.set_option('display.max_columns', 500)
pd.set_option('display.width', 1000)
pd.set_option('display.max_rows', 2000)
pd.set_option('display.float_format', formatar_float)

################################################################################################
# 2.4 - FUNÇÕES PARA TRANSFORMAR VARIÁVEIS

def transformar_var_df(df):

    # Retirar registros duplicados
    df = df.drop_duplicates()

    int_cols = ['CodUnItem', 'NumItem', 'CodGrup', 'CodClass', 'CodPDM', 
                'Tem_Cod_BR', 'CodItem', 'CodUasg', 'NumPreg']
    float_cols = ['QdeItem', 'ValUnitHomItem']
    str_cols_lower = ['NomeGrup', 'NomeClass', 'NomePDM', 
                      'NomeItem', 'DescItem', 
                      'DescForn','MarcaForn','prgIndSRP',
                      'StatusItem','UnidFornItem', 'ObjPreg','OrigemDado']
    str_cols = ['CodPreg', 'id_externo']
    str_cols_upper = ['RegItem','UFItem','MunItem','NomeUasg','TipoItem']

    # Transformar variáveis para int
    df[int_cols] = df[int_cols].apply(pd.to_numeric, errors='coerce').astype("Int64")
    
    # Transformar variáveis para float
    for col in float_cols:
        df[col] = df[col].astype(str).str.replace(',', '').astype(float).round(4 if col == 'ValUnitHomItem' else 2)

    # Transformar variáveis para string minúscula
    df[str_cols_lower] = df[str_cols_lower].apply(lambda x: x.str.lower() if x.dtype == "object" else x)

    # Transformar variáveis para string
    df[str_cols] = df[str_cols].astype(str)
    
    # Transformar variáveis para string maiúscula
    df[str_cols_upper] = df[str_cols_upper].apply(lambda x: x.str.upper() if x.dtype == "object" else x)

    # Transformar datas
    df['DataHomPreg'] = pd.to_datetime(df['DataHomPreg']).dt.date
    df['MesHomPreg'] = pd.to_datetime(df['MesHomPreg']).dt.date

    return df

def transformar_var_catmat(catmat):

    # Retirar registros duplicados
    catmat = catmat.drop_duplicates()
    
    int_cols = ['CodGrupo','CodClasse','CodPDM','CodBRitem']
    str_cols_lower = ['Tipo','NomeGrupo','NomeClasse','NomePDM',
                      'NomeBRitem','Sit_Atual','Item_Sustentavel']

    # Transformar variáveis para int
    catmat[int_cols] = catmat[int_cols].apply(pd.to_numeric, errors='coerce').astype("Int64")

    # Transformar variáveis para string minúscula
    catmat[str_cols_lower] = catmat[str_cols_lower].apply(lambda x: x.str.lower() if x.dtype == "object" else x)
    
    return catmat

################################################################################################
# 2.5 - FUNÇÕES PARA TRATAR LINHAS COM VALORES NULOS

def tratar_nulos_catmat(catmat):

    catmat = catmat.dropna(subset=['CodBRitem', 'NomeBRitem'])
    return catmat

def tratar_nulos_df(df):

    df = df.dropna(subset=['CodItem', 'QdeItem', 'NomeItem', 'DescItem', 
                           'UnidFornItem', 'ValUnitHomItem', 'DataHomPreg', 
                           'RegItem', 'UFItem'])
    return df

################################################################################################
# 2.6 - FUNÇÕES PARA TRATAR TEXTOS - GERAL

# FUNÇÃO PARA CONVERTER UM X EM STRING COM LETRA MINÚSCULA E COM ESPAÇO ENTRE PALAVRAS  

def converter(x):
    try:
        return ' '.join(x.lower().split())
    except AttributeError:
        return None

# FUNÇÃO PARA APLICAR FILTROS A UMA COLUNA E CRIAR NOVA COLUNA COM O RESULTADO 

# apply regex

def apply_regex_creating_new_collum(data_frame, column, new_column, filters):
    df = data_frame.copy()

    for filter in filters:
        if new_column not in df.columns:
            df[new_column] = df[column].apply(filter)
        else:
            df[new_column] = df[new_column].apply(filter)
    return df

def apply_regex_in_collumns(data_frame, collumns, filters):
    df = data_frame.copy()

    for collumn in collumns:
        for filter in filters:
            df[collumn] = df[collumn].apply(filter)
    return df

def select_from_pattern_match(regex, data_frame, column):
    df = data_frame.copy()
    
    return df.loc[df[column].str.fullmatch(regex)]


# %%

################################################################################################
# 2.7 - FUNÇÕES PARA TRATAR TEXTOS - ESPECÍFICAS - DESCRIÇÃO DE ITEM E UNIDADES DE FORNECIMENTO

def remove_accents(text): # 1
    return unidecode.unidecode(text)

def remove_thousand_separator(text): # 2 (7.000 -> 7000)            
    return re.sub(r'\.(\d{3})', r'\1', text)

def add_space_btw_digit_text(text): # 3 (20mg -> 20 mg)
    return re.sub(r'(\d)([a-z])', r'\1 \2', text)

def replace_dot_2_comma_numbers(text): # 4 (substitui um ponto "." por uma vírgula ",", mas apenas se o ponto estiver entre dígitos)
#    return re.sub(r'(?=[0-9]*)\.(?=[0-9]+)', ',', text)
    return re.sub(r'(?<=\d)\.(?=\d)', ',', text)

def remove_trailing_zeros(text): # 5 (3,0000 -> 3)
    return re.sub(r'(,\d*?[0-9])0*\b|(,)0*\b', r'\1', text)  # UFCG: transforma "2,0" em "2".

def remove_zero_after_comma(text) : # 6 (0,0mg -> 0mg)
    return re.sub(r'(\d),0([a-zA-Z])', r'\1\2', text) 

def replace_comma_2_space(text): # 7 (várias modificações envolvendo vírgula) 
    patterns = [
        (r'mg/m$|mg/m,$', 'mg/ml'),
        (r'mg/m |mg/m, ', 'mg/ml '),
        (r'mg,ml|mgml', 'mg/ml'),
        (r'((mg / ml)|(mg /ml)|(mg/ ml)|(mg/ml)|(mg / m)|(mg /m)|(mg/ m)|(mg/m )|(mg,ml))', 'mg/ml'),
        (r'( 0, )', ' '),
        (r' , ', ' '),
        (r'([a-z])(,)', r'\1 '),
        (r'([a-z])( ,)', r'\1 '),
        (r'(,)([a-z])', r' \2'),
        (r'(, )([a-z])', r' \2'),
        (r'([a-z])(,)([a-z])', r'\1 \3'),
        (r'([0-9])(%,)', r'\1% '),
        (r'([0-9])(% ,)', r'\1% '),
        (r'([0-9])( ,)', r'\1% '),
        (r'([a-z])(%,)', r'\1% '),
        (r'([a-z])(% ,)', r'\1% '),
        (r'\), ', ') '),
    ]
    for pattern, replacement in patterns:
        text = re.sub(pattern, replacement, text)
    return text

def replace_punctuations_2_space(text): # 8 (várias modificações de pontuação e símbolos)
    patterns = [
        (r'{|}|:|;| - ', ' '),
        (r"'", ''),
        (r'~', ''),
        (r'`', ''),
        (r'´', ''),
        (r'\^', ''),
        (r'\!', ''),
        (r'\?', ''),
        (r'\.', ' '),
        (r'_', ' '),
        (r'\(', ' '),
        (r'\)', ' '),
        (r'([a-z]+) -([a-z]+)', r'\1\2'),
        (r'([a-z]+)- ([a-z]+)', r'\1\2'),
        (r'([a-z]+)-([a-z]+)', r'\1\2'),
        (r'([a-z]+) -([0-9]+)', r'\1 \2'),
        (r'([a-z]+)- ([0-9]+)', r'\1 \2'),
        (r'([a-z]+)-([0-9]+)', r'\1 \2'),
        (r'([a-z]+) -', r'\1 '),
        (r'([a-z]+)- ', r'\1 '),
    ]
    for pattern, replacement in patterns:
        text = re.sub(pattern, replacement, text)
    return text

def remove_space_next_bar(text): # 9 (elimina espaço " " antes e/ou depois de barra "/") 
    return re.sub(r' / |/ | /', '/', text)

def removing_zeros_values(text): # 10 (0,0a -> a)
    return re.sub(r'(?i)((\b0+\b(\,|\.)\b0+\b)((\s*[a-z]*)?))', r' ', text) # UFCG: OK, está retirando "0.0" e "0,0"
    
# Funções para substituir nomes
def replace_names(text, patterns=None):
    if patterns is None:
        patterns = [
            (r'( \w+)( 0,)$', r'\1 '),
            (r'(?i)d(?=rag\w*)', 'dragea'),
            (r'(?i)c(?=apsu\w*)', 'capsula'),
            (r'comprimido\(s\)|comprimidos|comprimido|comprimid\.', 'comprimido'),
            (r'(?i)b(?=ols\w*)', 'bolsa'),
            (r'(?i)e(?=nvel\w*)', 'envelope'),
            (r'frascoampola', 'frasco-ampola'),
            (r'(?i)\bfrasco\b(?!-)', 'frasco'),
            (r'(?i)c(?=j\w*)|c(?=onjun\w*)', 'conjunto'),
            (r'dose\(s\)|dose\(s|dose s|doses|dose', 'dose'),
            (r'(?i)b(?=isn\w*)', 'bisnaga'),
            (r'(?i)s(?=uposit\w*)', 'supositorio'),
            (r'(?i)t(?=(bt|abl)\w*)', 'tablete'),
            (r'(?i)unid(\.|\s*)?\w*(\.)?\s*\w*,?\d*\s*\w*', 'unidade'),
            (r'dosagem', 'concentracao')
        ]
    
    for pattern, replacement in patterns:
        text = re.sub(pattern, replacement, text)
    
    return text


# Funções para reduzir espaços

def reduce_remaining_spaces(text): # 100 (elimina espaços adjacentes)
    return re.sub(r'\s\s*', ' ', text)

def reduce_begin_end_spaces(text): # 101 (elimina espaços no início e no final do texto)
    return text.strip()

def remove_space_btw_digit_text(text): # 102 (inverso de #3: 20 mg -> 20mg)
    return re.sub(r'(\d) ([a-zA-Z])', r'\1\2', text)

def remove_space_zero_comma(text): # 103 (elimina " 0," no final de frase)
    patterns = [
        (r'( \w+)( 0,)$', r'\1 '),
        (r'(/)(\w+)( 0,)$', r'\1\2 '),  
        (r'(/)(\w)( 0,)$', r'\1\2 '),
        (r'(%)( 0,)$', r'\1 '),  
        (r'( \d+),$', r'\1 '), 
        (r'(1/200000),$', r'\1 '), 
        (r'(1/100000),$', r'\1 '),  
        (r'( \)) ,$', r'\1 ') 
    ]
    for pattern, replacement in patterns:
        text = re.sub(pattern, replacement, text)
    return text

################################################################################################
# 2.8 - FUNÇÃO MASTER PARA PRÉ-PROCESSAR PALAVRAS

def processar_palavras(text):
    
    funcoes = [
        remove_accents,                # 1 
        remove_thousand_separator,     # 2 (7.000 -> 7000)    
        add_space_btw_digit_text,      # 3 (20mg -> 20 mg)
        replace_dot_2_comma_numbers,   # 4 (substitui um ponto "." por uma vírgula ",", mas apenas se o ponto estiver entre dígitos)
        remove_trailing_zeros,         # 5 (3,0000 -> 3,0)
        remove_zero_after_comma,       # 6 (0,0mg -> 0mg)
        replace_comma_2_space,         # 7 (várias modificaçõe emvonvendo vírgula) 
        replace_punctuations_2_space,  # 8 (várias modificações de pontuação e símbolos)
        remove_space_next_bar,         # 9 (elimina espaço " " antes e/ou depois de barra "/")   
        removing_zeros_values,         # 10 (0,0a -> a)
        replace_names,                 # 21 (vários nomes)
        reduce_remaining_spaces,       # 100 (elimina espaços adjacentes)
        reduce_begin_end_spaces,       # 101 (elimina espaços no início e no final do texto)
        remove_space_btw_digit_text,   # 102 (inverso de #3: 20 mg -> 20mg)
        remove_space_zero_comma,       # 103 (elimina " 0," no final de frase)
        reduce_remaining_spaces,       # 100 (elimina espaços adjacentes)
        reduce_begin_end_spaces        # 101 (elimina espaços no início e no final do texto)
    ]
    
    for func in funcoes:
        text = func(text)
        
    return text

################################################################################################
# 2.9 - FUNÇÃO MASTER PARA PRÉ-PROCESSAR DESCRIÇÃO E UNIDADES DE FORNECIMENTO

def processar_colunas(df, lista_colunas):
    df[lista_colunas] = df[lista_colunas].applymap(processar_palavras)
    return df

# %%

################################################################################################
# 2.10 - FUNÇÕES PARA TRATAR TEXTOS - ESPECÍFICAS - APENAS UNIDADES DE FORNECIMENTO

def processar_palavras_unidades(text):

    def unidades_1(text): # REDUZIR TIPOS DE UNIDADES DE FORNECIMENTO - SIMPLES ########################

        # --------------------------------------------- GERAL ------------------------------------------
        patterns = [
            # Transformar dígitos             
            (r'(\d),0([a-zA-Z])', r'\1\2'),           # (0,0ml -> 0ml, 0,1mg -> 1mg)
            (r'( com uma | c/uma | uma | um )', r'1'), # (uma -> 1)
            (r'( duas | dois )', r' 2 '),
            (r'( tres )', r' 3 '),
            (r'( quatro )', r' 4 '),
            (r'( cinco )', r' 5 '),
            (r'( seis )', r' 6 '),
            (r'( sete )', r' 7 '),
            (r'( oito )', r' 8 '),
            (r'( nove )', r' 9 '),
            (r'( dez )', r' 10 '),
            (r'( 10mil )', r'10000 '),
            (r'\b0*(\d+)(\w+)\b', r'\1\2'),
            # Simplificar valores de unidades de fornecimento
            (r'(\b\w+\b) 1000ml', r'\1 1l'),          # (1000ml -> 1l)
            (r'(\b\w+\b) 1500ml', r'\1 1,5l'),        # (1500ml -> 1,5l)
            (r'(\b\w+\b) 2000ml', r'\1 2l'),          # (2000ml -> 2l)
            (r'(\b\w+\b) 2500ml', r'\1 2,5l'),        # (2500ml -> 2,5l)
            (r'(\b\w+\b) 3000ml', r'\1 3l'),          # (3000ml -> 3l)
            (r'(\b\w+\b) 4000ml', r'\1 4l'),          # (4000ml -> 4l)
            (r'(\b\w+\b) 5000ml', r'\1 5l'),          # (5000ml -> 5l)    
            (r'(\b\w+\b) 6000ml', r'\1 6l'),          # (6000ml -> 6l)
            (r'(\b\w+\b) 7000ml', r'\1 7l'),          # (7000ml -> 7l)
            (r'(\b\w+\b) 8000ml', r'\1 8l'),          # (8000ml -> 8l)
            (r'(\b\w+\b) 9000ml', r'\1 9l'),          # (9000ml -> 9l)
            (r'(\b\w+\b) 10000ml', r'\1 10l'),       # (10000ml -> 10l)
            (r'(\b\w+\b) 1000mg', r'\1 1kg'),          # (1000mg -> 1kg)
            (r'(\b\w+\b) 1500mg', r'\1 1,5kg'),        # (1500mg -> 1,5kg)
            (r'(\b\w+\b) 2000mg', r'\1 2kg'),          # (2000mg -> 2kg)
            (r'(\b\w+\b) 2500mg', r'\1 2,5kg'),        # (2500mg -> 2,5kg)
            (r'(\b\w+\b) 3000mg', r'\1 3kg'),          # (3000mg -> 3kg)
            (r'(\b\w+\b) 4000mg', r'\1 4kg'),          # (4000mg -> 4kg)
            (r'(\b\w+\b) 5000mg', r'\1 5kg'),          # (5000mg -> 5kg)    
            (r'(\b\w+\b) 6000mg', r'\1 6kg'),          # (6000mg -> 6kg)
            (r'(\b\w+\b) 7000mg', r'\1 7kg'),          # (7000mg -> 7kg)
            (r'(\b\w+\b) 8000mg', r'\1 8kg'),          # (8000mg -> 8kg)
            (r'(\b\w+\b) 9000mg', r'\1 9kg'),          # (9000mg -> 9kg)
            (r'(\b\w+\b) 10000mg', r'\1 10kg')        # (10000mg -> 10kg)
        ]
        for pattern, replacement in patterns:
            text = re.sub(pattern, replacement, text)
            
        text = remove_space_btw_digit_text(text)   # 102 (inverso de #3: 20 mg -> 20mg)

        # ------------------------------------------ ESPECÍFICAS ----------------------------------------        
        patterns = [
            # -------------------------------- 6505 ( DROGAS E MEDICAMENTOS ) -------------------------------
            # ampola
            (r'\b(ampola 1,0)\b$', r'ampola 1ml'),     
            (r'\b(ampola 1,5)\b$', r'ampola 1,5ml'),
            (r'\b(ampola 10,0)\b$', r'ampola 10ml'),
            (r'\b(ampola 2,0)\b$', r'ampola 2ml'),
            (r'\b(ampola 2,5)\b$', r'ampola 2,5ml'),
            (r'\b(ampola 20,0)\b$', r'ampola 20ml'),
            (r'\b(ampola 3,0)\b$', r'ampola 3ml'),
            (r'\b(ampola 4,0)\b$', r'ampola 4ml'),
            (r'\b(ampola 5,0)\b$', r'ampola 5ml'),
            (r'\b(am)\b$', r'ampola'),
            # bisnaga
            (r'\b(bisnaga 10,0)\b$', r'bisnaga 10g'),
            (r'\b(bisnaga 25,0)\b$', r'bisnaga 25g'),
            (r'\b(bisnaga 30,0)\b$', r'bisnaga 30g'),
            (r'\b(bisnaga 40,0)\b$', r'bisnaga 40g'),
            (r'\b(bis)\b$', r'bisnaga'),
            # bolsa
            (r'\b(bol)\b$', r'bolsa'),
            # cápsula|drágea|comprimido|pastilha|tablete
            (r'\b(capsula|dragea|comprimido|caps|compr|drag|pastilha|tablete)\b$', r'comprimido'),
            # embalagem
            (r'\b(embalagem 650,0)\b$', r'embalagem 650g'),
            # frasco e frasco-ampola
            (r'\b(frasco 10,0)\b$', r'frasco 10ml'),
            (r'\b(frasco 100,0)\b$', r'frasco 100ml'),
            (r'\b(frasco 1000,0)\b$', r'frasco 1l'),
            (r'\b(frasco 120,0)\b$', r'frasco 120ml'),
            (r'\b(frasco 15,0)\b$', r'frasco 15ml'),
            (r'\b(frasco 150,0)\b$', r'frasco 150ml'),
            (r'\b(frasco 2,5)\b$', r'frasco 2,5ml'),
            (r'\b(frasco 20,0)\b$', r'frasco 20ml'),
            (r'\b(frasco 30,0)\b$', r'frasco 30ml'),
            (r'\b(frasco 5,0)\b$', r'frasco 5ml'),
            (r'\b(frasco 50,0)\b$', r'frasco 50ml'),
            (r'\b(frasco 60,0)\b$', r'frasco 60ml'),
            (r'\b(frasco 500,0)\b$', r'frasco 500ml'),
            (r'\b(fr)\b$', r'frasco'),
            (r'\b(fram)\b$', r'frasco-ampola'),    
            # galão
            (r'\b(galao 5,0)\b$', r'galao 5l'),
            # pote
            (r'\b(pote 500,0)\b$', r'pote 500g'),
            # seringa
            (r'\b(ser)\b$', r'seringa'),
            # supositório
            (r'\b(sup)\b$', r'supositorio'), 
            # --------------- 6508 ( COSMÉTICOS E ARTIGOS DE TOUCADOR DE NATUREZA MEDICINAL ) -------------------
            # bisnaga
            (r'\b(bisnaga 114,0)\b$', r'bisnaga 114g'),
            # embalagem
            (r'\b(emb)\b$', r'embalagem'),
            (r'\b(embalagem 1,0)\b$', r'embalagem'), 
            (r'\b(embalagem 120dos)\b$', r'embalagem 120dose(s)'),
            # unidade
            (r'\b(un)\b$', r'unidade'),     
            # frasco 
            (r'\b(frasco 200,0)\b$', r'frasco 200dose(s)'),  
            # ------------------- 6509 ( DROGAS E PRODUTOS BIOLÓGICOS DE USO VETERINÁRIO ) ----------------------     
            # envelope
            (r'\b(env)\b$', r'envelope'),    
            # galão
            (r'\b(gl)\b$', r'galao'),      
            # sachê
            (r'\b(sac)\b$', r'sache'), 
            # unidade
            (r'\b(milhao unidade)\b$', r'milhao de unidade(s)'),   
            # bisnaga
            (r'\b(bisnaga 3,6)\b$', r'bisnaga 3,6ml'),
            # frasco
            (r'\b(frasco 2,0)\b$', r'frasco 2l'),
            # seringa
            (r'\b(seringa 10,0)\b$', r'seringa 10ml'),
            # ------------------------- 6510 ( MATERIAIS CIRÚRGICOS PARA CURATIVOS ) ----------------------------
            # embalagem 
            (r'\b(embalagem 500,0)\b$', r'embalagem 500g'),   
            (r'\b(embalagem 5,0)\b$', r'embalagem 5unidade(s)'),     
            # envelope  
            (r'\b(envelope 10,0)\b$', r'envelope 10unidade'),   
            # rolo 
            (r'\b(ro)\b$', r'rolo'),
            # pacote    
            (r'\b(pacote 10,0)\b$', r'pacote 10unidade(s)'), 
            (r'\b(pacote 50,0)\b$', r'pacote 50unidade(s)'),     
            (r'\b(pacote 500,0)\b$', r'pacote 500unidade(s)'),
            # ----------- 6515 ( INSTRUMENTOS, EQUIPAMENTOS E SUPRIMENTOS MÉDICOS  E  CIRÚRGICOS ) --------------
            # caixa 
            (r'\b(cx)\b$', r'caixa'),    
            # envelope   
            (r'\b(envelope 2,5)\b$', r'envelope 2,5g'),     
            # metro cúbido por quilograma   
            (r'\b(libra\/pol quadrada)\b$', r'libra/polegada quadrada'), 
            # metro cúbido por quilograma 
            (r'\b(metro cubico\/quilogr)\b$', r'metro cubico/quilograma'),    
            # pacote  
            (r'\b(pct)\b$', r'pacote'),      
            (r'\b(pacote 100,0)\b$', r'pacote 100unidade(s)'),
            # ----------------- 6520 ( INSTRUMENTOS, EQUIPAMENTOS E SUPRIMENTOS DENTÁRIOS ) ---------------------
            # peça    
            (r'\b(peca)\b$', r'unidade'),      
            # rolo  
            (r'\b(rolo 3,0)\b$', r'rolo 3m'),      
            (r'\b(rolo 50,0)\b$', r'rolo 50g'),     
            # seringa  
            (r'\b(sero)\b$', r'seringa'),       
            # cápsula    
            (r'\b(capsula) (\d+)(dose\(s\)|doses|dose)\b$', r'capsula \2dose(s)'),
            # embalagem
            (r'\b(embalagem 10m)\b$', r'embalagem 10unidade(s)'),  
            # ------ 6525 ( EQUIPAMENTOS E SUPRIMENTOS DE RAIOS-X DE USO MÉDICO, DENTÁRIO E VETERINÁRIO ) ------- 
            # não houve
            # ------------- 6530 ( MOBILIÁRIO, EQUIPAMENTOS, UTENSÍLIOS E SUPRIMENTOS  HOSPITALARES ) -----------
            # não houve    
            # ----- 6532 ( VESTUÁRIO HOSPITALAR E CIRÚRGICO E ITENS CORRELATOS DE  FINALIDADES ESPECIAIS ) ------     
            # caixa
            (r'\b(caixa 100,0)\b$', r'caixa 100unidade(s)'),    
            # embalagem
            (r'\b(embalagem 100,0)\b$', r'embalagem 100unidade(s)'),
            # ---------------- 6540 ( EQUIPAMENTOS, INSTRUMENTOS E SUPRIMENTOS OFTALMOLÓGICOS ) ----------------- 
            # não houve
            # -------------------------------- 6545 ( JOGOS E CONJUNTOS MÉDICOS ) -------------------------------
            # não houve
            # --- 6550 ( SUBSTÂNCIAS PARA DIAGNÓSTICO "IN VITRO",  REAGENTES,  CONJUNTOS E JOGOS PARA TESTE ) ---
            #litro
            (r'\b(l)\b$', r'litro'), 
            # teste
            (r'\b(teste)\b$', r'unidade'), 
            # frasco
            (r'\b(frasco 10,0ng|frasco 10ng)\b$', r'frasco 10nmol'),
            (r'\b(frasco 25,0)\b$', r'frasco 25g'),    
            (r'\b(frasco 1,0)\b$', r'frasco'),
            (r'\b(frasco) (\d+(?:,\d+)?)(mg\/ml)\b$', r'frasco \2mg/ml'),     
        ]
        for pattern, replacement in patterns:
            text = re.sub(pattern, replacement, text)

        text = reduce_remaining_spaces(text)       # 100 (elimina espaços adjacentes)
        text = reduce_begin_end_spaces(text)       # 101 (elimina espaços no início e no final do texto)
        return text

    def unidades_2(text): # REDUZIR TIPOS DE UNIDADES DE FORNECIMENTO - COMPOSTAS ###########################

        patterns = [
        # ------------------------------ CLASSE 6505 (DROGAS E MEDICAMENTOS) --------------------------------          
            # frasco|embalagem + dose - OK VAL 2024
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa) (\d+(?:,\d+)?)(dose\(s\)|doses|dose)\b', r'embalagem \2dose(s)'),
            # frasco|embalagem + dose - OK VAL 2024
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa) (\d+(?:,\d+)?)(unidade\(s\)|unidade|unid|un|peca|pec|pc)\b', r'embalagem \2unidade(s)'), 
            # --------------- 6508 ( COSMÉTICOS E ARTIGOS DE TOUCADOR DE NATUREZA MEDICINAL ) -------------------
            # não houve.
            # ------------------- 6509 ( DROGAS E PRODUTOS BIOLÓGICOS DE USO VETERINÁRIO ) ----------------------    
            # não houve.     
            # ------------------------- 6510 ( MATERIAIS CIRÚRGICOS PARA CURATIVOS ) ----------------------------    
            # não houve. 
            # ----------- 6515 ( INSTRUMENTOS, EQUIPAMENTOS E SUPRIMENTOS MÉDICOS  E  CIRÚRGICOS ) --------------
            # frasco|embalagem + folha - OK VAL 2024
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa) (\d+(?:,\d+)?)(folha\(s\)|folhas|folha|folh|fol|fl)\b', r'embalagem \2folhas(s)'),
            # frasco|embalagem + grama - OK VAL 2024
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa) (\d+(?:,\d+)?)(gramas|grama|gr|g)\b', r'embalagem \2g'),
            # ----------------- 6520 ( INSTRUMENTOS, EQUIPAMENTOS E SUPRIMENTOS DENTÁRIOS ) ---------------------    
            # não houve  
            # ------ 6525 ( EQUIPAMENTOS E SUPRIMENTOS DE RAIOS-X DE USO MÉDICO, DENTÁRIO E VETERINÁRIO ) -------    
            # não houve
            # ----- 6532 ( VESTUÁRIO HOSPITALAR E CIRÚRGICO E ITENS CORRELATOS DE  FINALIDADES ESPECIAIS ) ------ 
            # não houve    
            # ---------------- 6540 ( EQUIPAMENTOS, INSTRUMENTOS E SUPRIMENTOS OFTALMOLÓGICOS ) ----------------- 
            # não houve
            # -------------------------------- 6545 ( JOGOS E CONJUNTOS MÉDICOS ) -------------------------------
            # não houve
            # --- 6550 ( SUBSTÂNCIAS PARA DIAGNÓSTICO "IN VITRO",  REAGENTES,  CONJUNTOS E JOGOS PARA TESTE ) ---    
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa)\b$', r'embalagem'),     
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa) (\d+(?:,\d+)?)(kui)\b', r'embalagem \2kui'),     
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa) (\d+(?:,\d+)?)(ui)\b', r'embalagem \2ui'),   
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa) (\d+(?:,\d+)?)(nano mol|nanomol|nmol)\b', r'embalagem \2nmol'),
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa) (\d+(?:,\d+)?)(microgramas|micrograma|microg|mcg)\b', r'embalagem \2mcg'),
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa) (\d+(?:,\d+)?)(microlitros|microlitro|microl|mcl)\b', r'embalagem \2mcl'),
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa) (\d+(?:,\d+)?)(miligramas|miligrama|milig|mg)\b', r'embalagem \2mg'),
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa) (\d+(?:,\d+)?)(mililitros|mililitro|milig|ml)\b', r'embalagem \2ml'),   
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa) (\d+(?:,\d+)?)(litros|litro|litr|lit|l)\b', r'embalagem \2l'),    
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa) (\d+(?:,\d+)?)(quilogramas|quilograma|quilo|kilo|kg)\b', r'embalagem \2kg') ,    
            (r'\b(capsula|lata|saco|balde|flaconete|tubete|tubo|bisnaga|bombona|galao|vidro|frasco|embalagem|blister|sache|caixa|envelope|pacote|cartela|pote|bolsa) (\d+(?:,\d+)?)(gramas|grama|gram|g)\b', r'embalagem \2g')
        ]
        for pattern, replacement in patterns:
            text = re.sub(pattern, replacement, text)
            
        text = reduce_remaining_spaces(text)       # 100 (elimina espaços adjacentes)
        text = reduce_begin_end_spaces(text)       # 101 (elimina espaços no início e no final do texto)
        return text

    # Aplicar as funções de tratamento de unidades
    text = unidades_1(text)
    text = unidades_2(text)
    
    return text 

################################################################################################
# 2.11 - FUNÇÃO MASTER PARA PRÉ-PROCESSAR UNIDADES DE FORNECIMENTO

################################################################################################
# 2.9 - FUNÇÃO MASTER PARA PRÉ-PROCESSAR DESCRIÇÃO E UNIDADES DE FORNECIMENTO

def processar_colunas_unidades(df, lista_colunas):
    df[lista_colunas] = df[lista_colunas].applymap(processar_palavras_unidades)
    return df

################################################################################################
# 2.12- FUNÇÃO MASTER PARA PRÉ-PROCESSAR COLUNAS DE UNIDADES DE FORNECIMENTO

def processar_unidades_detalhes(df_coluna):

    # Remover espaços em branco no início e no final de cada elemento
    df_coluna = df_coluna.str.strip()
    
    # Substituições
    #df_coluna = df_coluna.replace(["ampola(s) 1mg/1ml"],"ampola(s) 1mg/ml")    
    
    return df_coluna

# %%

###############################################################################################################
###################################### O CÓDIGO COMEÇA A RODAR AQUI ###########################################
###############################################################################################################

# 3 - CÓDIGO PRINCIPAL -------------------------------------------------------------------------

def main():
    
    # Obter, tratar nulos e transformar variáveis - catmat
    catmat = obter_catmat_excel()
    catmat = tratar_nulos_catmat(catmat)
    catmat = transformar_var_catmat(catmat)
    #print("Done 1")
    
    # Rodar o código por classes --------------------------------------------

    for classe in lista_classe:

        print(classe)

        # Obter, tratar nulos e transformar variáveis - df por classe
        
        df = obter_df_excel()
        #df = obter_df_sql_server(data_inicial, data_final, classe)
        df = tratar_nulos_df(df)
        df = transformar_var_df(df)
        #print("Done 2")

        # Filtrar catmat por classe 

        catmat_c = catmat[catmat['CodClasse'] == classe].copy()
        #print("Done 3")

        # Criar novas colunas e transformar descrições e unidades de fornecimento - df
        df['NomeDescItem'] = df.apply(
            lambda row: row['NomeItem'] + " " + row['DescItem'] if row['NomeItem'] != row['DescItem'][:len(row['NomeItem'])] else row['DescItem'],
            axis=1
        )
        df['NomePDM_1'] = df['NomePDM'].apply(converter)
        df['NomeItem_1'] = df['NomeItem'].apply(converter)
        df['DescItem_1'] = df['DescItem'].apply(converter)
        df['UnidFornItem_1'] = df['UnidFornItem'].apply(converter)
        #print("Done 4")
        
        lista_cols = ['NomePDM_1', 'NomeItem_1', 'DescItem_1', 'UnidFornItem_1']
        df = processar_colunas(df, lista_cols)                                      # tratar descrições e unidades de fornecimento
        df = processar_colunas_unidades(df, ['UnidFornItem_1'])                     # tratar unidades de fornecimento
        df['UnidFornItem_1'] = processar_unidades_detalhes(df['UnidFornItem_1'])    # tratar unidades de fornecimento
        #print("Done 5")  
        
        # Concatenar df['DescItem_1'] e df['NomeItem_1'] - df
        
        df['NomeDescItem_1'] = df.apply(
            lambda row: row['NomeItem_1'] + " " + row['DescItem_1'] if row['NomeItem_1'] != row['DescItem_1'][:len(row['NomeItem_1'])] else row['DescItem_1'],
            axis=1
        )
        #print("Done 6")
        
        # Criar nova coluna e transformar descrições - catmat
            
        catmat_c['NomeBRitem_1'] = catmat_c['NomeBRitem'].apply(converter)
        catmat_c = processar_colunas(catmat_c, ['NomeBRitem_1'])
        #print("Done 7")

       # Tokenizar Descrições - df e catmat
        df["NomeDescItem_2"] = df['NomeDescItem_1'].apply(lambda x: ' '.join(sorted(word_tokenize(x))))
        catmat_c["NomeBRitem_2"] = catmat_c['NomeBRitem_1'].apply(lambda x: ' '.join(sorted(word_tokenize(x))))
        #print("Done 8")

        # Comparar textos de descrições usando Distância de Levenshtein

        # Inicializar colunas
        df["CodItem_Mod"] = 0
        df["NomeItem_Mod"] = ""
        df["Tipo_Mod"] = ""
        df['Ratio_Lev_0'] = 0
        df['Ratio_Lev_1'] = 0
        df['CodBR_Lev_1'] = 0
        df['NomeBR_Lev_1'] = ""
        df["Lev_1_ModXInf"] = 0

        corte1 = 0.99
        corte2 = 0.95

        #print("Done 9")
        
        if not df.empty:
            #print("Done 10")
        
            for index, row in df.iterrows():
                
                CodBR_inf = row['CodItem']
                NomeBR_inf = row['NomeDescItem_2']
                catmat_inf = catmat_c.loc[catmat_c['CodBRitem'] == CodBR_inf]
                #print("Done 11")

                if not catmat_inf.empty:
                    a = NomeBR_inf
                    b = catmat_inf['NomeBRitem_2'].values[0]
                    Ratio_Lev_0 = Levenshtein.ratio(a, b)
                    #print("Done 12")
                        
                    if Ratio_Lev_0 >= corte1:
                        df.at[index, 'Ratio_Lev_0'] = Ratio_Lev_0
                        df.at[index, "CodItem_Mod"] = catmat_inf['CodBRitem'].values[0]
                        df.at[index, "NomeItem_Mod"] = catmat_inf['NomeBRitem_1'].values[0]
                        df.at[index, "Tipo_Mod"] = "modelo_a"
                        #print("Done 13")

                if df.at[index, "CodItem_Mod"] == 0:
                    CodPDM_inf = row['CodPDM']
                    if any(catmat_c['CodPDM'] == CodPDM_inf):
                        catmat_possiveis = catmat_c.loc[catmat_c['CodPDM'] == CodPDM_inf]
                        catmat_possiveis = catmat_possiveis.filter(['CodBRitem', 'NomeBRitem_1', 'NomeBRitem_2'])
                        catmat_possiveis["Ratio_Lev_1"] = catmat_possiveis['NomeBRitem_2'].apply(lambda x: Levenshtein.ratio(NomeBR_inf, x))
                        #print("Done 14")

                        df.at[index, "Ratio_Lev_1"] = catmat_possiveis["Ratio_Lev_1"].max()
                        Lev_melhor = catmat_possiveis.loc[catmat_possiveis["Ratio_Lev_1"].idxmax()]
                        df.at[index, 'CodBR_Lev_1'] = Lev_melhor["CodBRitem"]
                        df.at[index, 'NomeBR_Lev_1'] = Lev_melhor['NomeBRitem_1']
                        #print("Done 15")

                    if row["CodItem"] == df.at[index, "CodBR_Lev_1"]:
                        df.at[index, "Lev_1_ModXInf"] = 1
                        #print("Done 16")

                    if (df.at[index, "Ratio_Lev_1"] >= 0.5) & (df.at[index, "Lev_1_ModXInf"] == 1):
                        df.at[index, "CodItem_Mod"] = df.at[index, "CodBR_Lev_1"]
                        df.at[index, "NomeItem_Mod"] = df.at[index, "NomeBR_Lev_1"]
                        df.at[index, "Tipo_Mod"] = "modelo_b0"

                    elif (df.at[index, "Ratio_Lev_1"] == 1) & (row["Tem_Cod_BR"] == 1):
                        df.at[index, "CodItem_Mod"] = df.at[index, "CodBR_Lev_1"]
                        df.at[index, "NomeItem_Mod"] = df.at[index, "NomeBR_Lev_1"]
                        df.at[index, "Tipo_Mod"] = "modelo_b1"

                    elif (df.at[index, "Ratio_Lev_1"] == 1) & (row["Tem_Cod_BR"] == 0):
                        df.at[index, "CodItem_Mod"] = df.at[index, "CodBR_Lev_1"]
                        df.at[index, "NomeItem_Mod"] = df.at[index, "NomeBR_Lev_1"]
                        df.at[index, "Tipo_Mod"] = "modelo_b2"

                    elif (df.at[index, "Ratio_Lev_1"] >= corte1) & (row["Tem_Cod_BR"] == 1):
                        df.at[index, "CodItem_Mod"] = df.at[index, "CodBR_Lev_1"]
                        df.at[index, "NomeItem_Mod"] = df.at[index, "NomeBR_Lev_1"]
                        df.at[index, "Tipo_Mod"] = "modelo_b3"
                        
                    elif (df.at[index, "Ratio_Lev_1"] >= corte1) & (row["Tem_Cod_BR"] == 0):
                        df.at[index, "CodItem_Mod"] = df.at[index, "CodBR_Lev_1"]
                        df.at[index, "NomeItem_Mod"] = df.at[index, "NomeBR_Lev_1"]
                        df.at[index, "Tipo_Mod"] = "modelo_b4"
                        
                    elif (df.at[index, "Ratio_Lev_1"] >= corte2) & (row["Tem_Cod_BR"] == 1):
                        df.at[index, "CodItem_Mod"] = df.at[index, "CodBR_Lev_1"]
                        df.at[index, "NomeItem_Mod"] = df.at[index, "NomeBR_Lev_1"]
                        df.at[index, "Tipo_Mod"] = "modelo_b5"      
                        
                    elif (df.at[index, "Ratio_Lev_1"] >= corte2) & (row["Tem_Cod_BR"] == 0):
                        df.at[index, "CodItem_Mod"] = df.at[index, "CodBR_Lev_1"]
                        df.at[index, "NomeItem_Mod"] = df.at[index, "NomeBR_Lev_1"]
                        df.at[index, "Tipo_Mod"] = "modelo_b6"
                        
                    else:
                        df.at[index, "CodItem_Mod"] = row["CodItem"]
                        df.at[index, "NomeItem_Mod"] = row["NomeDescItem_1"]
                        df.at[index, "Tipo_Mod"] = "modelo_c"                
                        
            # Organização das colunas - catmat
        
    df = df.filter(['CodPreg', 'id_externo', 'RegItem', 'UFItem', 'MunItem', 'CodUasg', 'NomeUasg', 'NumPreg',
                    'TipoItem', 'ObjPreg', 'OrigemDado',
                    'CodUnItem', 'NumItem', 'CodGrup', 'NomeGrup', 'CodClass', 'NomeClass', 'CodPDM', 'NomePDM',
                    'CodItem', 'NomeDescItem', 'DescForn', 'MarcaForn', 'prgIndSRP', 'StatusItem',
                    'QdeItem', 'ValUnitHomItem', 'DataHomPreg', 'MesHomPreg', 'UnidFornItem', 'UnidFornItem_1',
                    'CodItem_Mod', 'NomeItem_Mod'])

    return df  

# %%

# Run the main function

if __name__ == "__main__":
    df_final = main()
    df_final.to_excel("DF_final.xlsx", index=False)
    print("Fim")
# %%
