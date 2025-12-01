# Sinal de Alerta Exemplo para ilustar o uso da Biblioteca BatchHelper

import logging
from batchhelper import BatchHelper
from alerta.precondicao import precond
from alerta.corpo import exec_function

helper = BatchHelper("APRIL_ITENS_DESCRICAO", "alerta", 
                     precond,                                # função de precondição
                     exec_function,                          # função principal do alerta
                     db_config='conn_sql_server',
                     tb_controle_config='tab_controle',
                     tb_saida_config='tab_resultado',
                     arq_mapeamentos='arq_mapeamentos', #Sub pastas são permitidas
                     classe_objeto_controle=2,
                     orgao_unico='12345',
                     unidade_curadoria_principal=300002,
                     agente_curadoria_principal="valeriamn",
                     unidade_curadoria_secundaria=300002,
                     agente_curadoria_secundario="mirandas",                     
                     cleanup_func=None, 
                     temp_tables=None,
                     periodicidade='mensal',                  # default
                     formato_referencia='YYYYMM',             # default
                     db_config_file='.conf/conf.yml',         # default 
                     tb_config_file='.conf/table_conf.yml',   # default
                     referencia_inicial='202001',
                     log_level=logging.INFO
                     ) 
