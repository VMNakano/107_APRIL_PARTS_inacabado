# Sinal de Alerta Exemplo para ilustar o uso da Biblioteca BatchHelper
import logging
from batchhelper import BatchHelper
from alerta.corpo import exec_function
from alerta.precondicao import precond


def execute(nome_alerta):

    helper = BatchHelper(nome_alerta, "alerta", 
                precond,                                # função de precondição
                exec_function,                          # função principal do alerta
                db_config='conn_sql_server',
                tb_controle_config='tab_controle',
                tb_saida_config='tab_resultado',
                arq_mapeamentos='mapeamentos', #Sub pastas são permitidas
                classe_objeto_controle=14,
                orgao_unico='37202',
                unidade_curadoria_principal=300002,
                agente_curadoria_principal="aloisiodn",
                unidade_curadoria_secundaria=200221,
                agente_curadoria_secundario="fabianamr",
                cleanup_func=None, 
                temp_tables=[{'db_config':'conn_sql_server', 'tb_config':'tab_temp01'}], #tabelas temporárias são opcionais
                periodicidade='mensal',                  # default
                formato_referencia='YYYYMM',             # default
                db_config_file='.conf/conf.yml',         # default 
                tb_config_file='.conf/table_conf.yml',   # default
                referencia_inicial='202301',
                log_level=logging.INFO
            )


    helper.execute()


if __name__ == "__main__":
    execute(nome_alerta="EXAMPLE-RED-FLAG-SINGLE")