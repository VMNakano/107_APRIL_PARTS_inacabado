from datahelper.db import SQL
from datahelper.query import get_query
from datetime import datetime
import pandas as pd               # biblioteca para manipulação de dados em formato de dataframe
from alerta.util import obter_catmat_excel

def precond_comprasnet_compras(sql, referencia):
    
    # Verifica se o comprasnet e compras possuem uma quantidade de aceitavel 
    # de registros durante o período desejado (mês anterior à referência)

    # obtem a data de referencia a partir da referencia 
    # no formato YYYYMM, padrão do alerta
    data_ref = datetime.strptime(referencia, '%Y%m')

    query = get_query('precondicao_comprasnet_compras')
    df = sql.as_df(query, ano_mes_ref=data_ref)

    qtd_itens = df.iloc[0]['qtd_itens']
    
    # 1 foi considerada uma quantidade razóavel de registros
    assert qtd_itens >= 1, \
           "Precondição da quantidade de itens no comprasnet e no compras não atendida para a referência {ref}. Esperados >= 1. Encontrados {qtd}".format(
               ref=referencia, qtd=qtd_itens
           )  

def precond_catmat():
 
    # Verifica se o catmat possui uma quantidade de aceitavel 
    # de registros 

    catmat = obter_catmat_excel()

    qtd_cod = len(catmat)
    
    # 100.000 foi considerada uma quantidade razóavel de registros
    assert qtd_cod >= 100000, \
           "Precondição da quantidade de códigos no catmat não atendida. Esperados >= 100000. Encontrados {qtd}".format(
               qtd=qtd_cod
           )    

def precond(referencia):
    
    sql = SQL('conn_sql_server')

    precond_comprasnet_compras(sql, referencia)
    precond_catmat()

    return None