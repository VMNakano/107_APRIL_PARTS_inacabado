# Sinal de Alerta Exemplo para ilustar o uso da Biblioteca BatchHelper
# Sinal de Alerta Exemplo para ilustar multiplos alertas em um projeto
import logging
import importlib  

# Aqui vai o código principal do Alerta
def execute():
    
    example_red_flag = importlib.import_module("example-red-flag")
    
    logging.info(f"Executando o arquivo .py parametrizado {__file__}")
    
    example_red_flag.execute(nome_alerta="EXAMPLE-RED-FLAG-MULTI-A")


if __name__ == "__main__":
    execute()    