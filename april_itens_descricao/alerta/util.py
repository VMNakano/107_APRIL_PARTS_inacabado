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
# 2 - LIGAR FUNÇÕES ----------------------------------------------------------------------------

################################################################################################
# 2.1 - FUNÇÃO PARA OBTER DADOS CATMAT

def obter_catmat_excel():
    import pandas as pd               # biblioteca para manipulação de dados em formato de dataframe
    import openpyxl                   # biblioteca para ler arquivo xlsx 

    # Obter tabela catmat do arquivo excel
    io = "dados/catmat.xlsx"                                # ESTÁ SALVO ASSIM NO MEU COMPUTADOR 
    # Obter tabela catmat da internet www.gov.br
    #io = r'https://www.gov.br/compras/pt-br/acesso-a-informacao/consulta-detalhada/planilha-catmat-catser/catmat.xlsx/@@download/file/catmat.xlsx'

    nome_planilha = 'Materiais'
    header=2
    usecols=("A:H")

    catmat = pd.read_excel(io, sheet_name=nome_planilha, skiprows=header, usecols=usecols)
    catmat.columns= ['CodGrupo', 'NomeGrupo','CodClasse', 'NomeClasse', 'CodPDM', 'NomePDM',
                        'CodBRitem','NomeBRitem'] 
        
    return catmat

#%%
################################################################################################
# 2.2 - FUNÇÕES PARA OBTER DADOS DE AQUISIÇÃO

# está em join_comprasnet_compras.sql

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

#%%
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
                      'StatusItem','UnidFornItem', 'ObjPreg', 'OrigemDado']
    str_cols = ['CodPreg', 'id_externo', 'Lei']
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
    str_cols_lower = ['NomeGrupo','NomeClasse','NomePDM',
                      'NomeBRitem']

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

    df = df.dropna(subset=['CodPDM', 'NomePDM', 'CodItem', 'NomeItem', 'DescItem', 
                           'UnidFornItem', 'QdeItem', 'ValUnitHomItem', 'DataHomPreg', 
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
        (r'\{|\}|\:|\;| \- ', ' '),
        (r"\'", ''),
        (r'\~', ''),
        (r'\`', ''),
        (r'\´', ''),
        (r'\^', ''),
        (r'\!', ''),
        (r'\?', ''),
        (r'\.', ' '),
        (r'\_', ' '),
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
# 2.9 - FUNÇÃO MASTER PARA PRÉ-PROCESSAR COLUNAS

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

def processar_colunas_unidades(df, lista_colunas):
    df[lista_colunas] = df[lista_colunas].applymap(processar_palavras_unidades)
    return df

################################################################################################
# 2.12- FUNÇÃO MASTER PARA PRÉ-PROCESSAR DETALHES DE UNIDADES DE FORNECIMENTO

def processar_unidades_detalhes(df_coluna):

    # Remover espaços em branco no início e no final de cada elemento
    df_coluna = df_coluna.str.strip()
    
    # Substituições
    #df_coluna = df_coluna.replace(["ampola(s) 1mg/1ml"],"ampola(s) 1mg/ml")    
    
    return df_coluna
