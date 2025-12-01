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

lista_classe = [
                6505, 
                6508,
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

#%%

# 0 - INSTALAR BIBLIOTECAS ---------------------------------------------------------------------

#!pip install pandas==2.2.3
#!pip install openpyxl==3.1.5
#!pip install numpy==1.23.5
##!pip install sqlalchemy==2.0.23 # NÃO INSTALEI ESTE NO AMBIENTE DO TCU, PORQUE JÁ USA SQLALCHEMY NA DATAHELPER
#!python -m pip install statsmodels==0.14.3 

#!pip install python-Levenshtein==0.21.0
#!pip install nltk==3.9.1
#!pip install requests==2.28.1

#!pip install unidecode
#!pip install datetime

#%%
# 1 - LIGAR BIBLIOTECAS ------------------------------------------------------------------------

# Ignorar warnings

import warnings                   # módulo para controlar como as mensagens de aviso são exibidas
warnings.filterwarnings('ignore') # comando para para ignorar os avisos durante a execução do código 

# Importar Bibliotecas Gerais

import pandas as pd               # biblioteca para manipulação de dados em formato de dataframe
import openpyxl                   # biblioteca para ler arquivo xlsx 
import numpy as np                # biblioteca para operações matemáticas multidimensionais
##import sqlalchemy as sa           # biblioteca para usar SQL server ou oracle 
import statsmodels                # biblioteca para fazer cálculos estatísticos

import Levenshtein                # biblioteca para calcular distância de Levenshtein
import nltk                       # biblioteca para processamento de linguagem natural (NLP)
from nltk import word_tokenize    # função para dividir um texto em palavras individuais (tokens)
#nltk.download('punkt')            # download dos dados necessários para a tokenização de palavras usando o NLTK 
nltk.download('punkt', download_dir='C:/Users/valeriamn/AppData/Roaming/nltk_data/tokenizers/punkt/PY3')

import unidecode                  # biblioteca para transformar caracteres especiais
from datetime import timedelta, datetime, date     # biblioteca para formatar datas e horários
import re                         # biblioteca para espressões regulares (regex)

from calendar import monthrange   # biblioteca para obter o dia da semana do primeiro dia do mês e o número de dias no mês
import sys                        # biblioteca para funcionalidades relacionadas ao sistema
import unicodedata                # biblioteca para manipular strings (ex: ç para "c" + "cedilha")
import math                       # biblioteca para operações matemáticas

#%%
# Importar Bibliotecas Parts

from datetime import datetime
from datahelper.db import SQL
from datahelper.query import get_query

#%%
# Importar bibliotecas April

from util import (
    obter_catmat_excel,
    formatar_float,
    transformar_var_df,
    transformar_var_catmat,

    tratar_nulos_catmat,
    tratar_nulos_df,

    converter,
    apply_regex_creating_new_collum,
    apply_regex_in_collumns,
    select_from_pattern_match,

    remove_accents,
    remove_thousand_separator,
    add_space_btw_digit_text,
    replace_dot_2_comma_numbers,
    remove_trailing_zeros,
    remove_zero_after_comma,
    replace_comma_2_space,
    replace_punctuations_2_space,
    remove_space_next_bar,
    removing_zeros_values,
    replace_names,
    reduce_remaining_spaces,
    reduce_begin_end_spaces,
    remove_space_btw_digit_text,
    remove_space_zero_comma,

    processar_palavras,
    processar_colunas,
    processar_palavras_unidades,
    processar_colunas_unidades,
    processar_unidades_detalhes
    )

#%%

def exec_function(referencia, seq_controle):

    sql = SQL('conn_sql_server', fast_executemany=True)

    # obtem a data de referencia a partir da referencia 
    # no formato YYYYMM, padrão do alerta
    data_ref ='202412'
    print(data_ref)
    data_ref = datetime.strptime(data_ref, '%Y%m').strftime('%Y-%m-01 00:00:00.000')
    print(data_ref)
    data_inicial = data_ref - timedelta(days=30)
    data_final = data_ref
    data_inicial_f = data_inicial.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
    data_final_f = data_final.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]

    print(data_ref)
    print(data_inicial)
    print(data_final)
    print(data_inicial_f)
    print(data_final_f)

    # Executa a query secundária e traz os dados para a memória 
    query = get_query('data_recente_tb_itens_descricao')
    DF = sql.as_df(query)

    # Obter o valor da data mais recente
    data_recente = DF['DataRecente'].iloc[0]

    # Garantir que a data esteja no formato desejado, tratando o caso de valor nulo
    if data_recente is not None:
        data_recente_f = data_recente.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3] if hasattr(data_recente, 'strftime') else str(data_recente)
    else:
        data_recente_f = None
    print(data_recente)

    if data_recente_f is None:
        data_inicio_sql = data_inicial_f
    else:
        data_inicio_sql = data_recente_f
        
    # Obter, tratar nulos e transformar variáveis - catmat
    catmat = obter_catmat_excel()
    catmat = tratar_nulos_catmat(catmat)
    catmat = transformar_var_catmat(catmat)
    #print("Done 1")
    
    # Rodar o código por classes --------------------------------------------

    for classe in lista_classe:

        print(classe)

        # Obter, tratar nulos e transformar variáveis - df por classe
        
    # Executa a query principal e traz os dados para a memória - df

        query = get_query('join_comprasnet_compras')
        df = sql.as_df(query, data_inicio_sql = data_inicio_sql, data_final_f = data_final_f, classe = classe)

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

    # Determina a confiança relativa de cada alerta 
    # No caso como não é inferencia é sempre 1
    df['confianca'] = 1

    df['referencia'] = referencia

    # Calcula o campo descrição geral do Alerta
    df['descricao'] = df.apply(lambda x: 'Texto da descrição do item foi tratado.')

    # Gera a tabela de resultado final
    return df

print("ok")
# %%
