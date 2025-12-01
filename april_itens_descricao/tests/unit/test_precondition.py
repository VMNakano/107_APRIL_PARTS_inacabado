from datahelper.query import get_query
from alerta.precondicao import precond_macica, precond_sirc, precond
import pytest

def test_precond_macica_ok(engine_sql_dese):

    """
    GIVEN uma referencia
    WHEN  uma precondição positiva é acionada  
    THEN check se o retorno é ok
    """
    try:
        precond_macica(engine_sql_dese, "202301") # Referencia OK
    except Exception as ex:
        assert False, "Esperado OK, retornando {ex}".format(ex=ex)     

def test_precond_macica_nok(engine_sql_dese):

    """
    GIVEN uma referencia
    WHEN  uma precondição negativa é acionada  
    THEN check se o retorno é não ok
    """
    with pytest.raises(AssertionError) as excinfo:
        precond_macica(engine_sql_dese, "205001") # Referencia NOK

    assert str(excinfo.value)[:52] == 'Precondição da Macica não atendida para a referência'         


def test_precond_sirc_ok(engine_sql_dese):

    """
    GIVEN uma referencia
    WHEN  uma precondição positiva é acionada  
    THEN check se o retorno é ok
    """
    try:
        precond_sirc(engine_sql_dese, "202301") # Referencia OK
    except Exception as ex:
        assert False, "Esperado OK, retornando {ex}".format(ex=ex)     

def test_precond_sirc_nok(engine_sql_dese):

    """
    GIVEN uma referencia
    WHEN  uma precondição negativa é acionada  
    THEN check se o retorno é não ok
    """
    with pytest.raises(AssertionError) as excinfo:
        precond_sirc(engine_sql_dese, "205001") # Referencia NOK

    assert str(excinfo.value)[:50] == 'Precondição do Sirc não atendida para a referência'         

def test_precond_ok():

    """
    GIVEN uma referencia
    WHEN  uma precondição positiva é acionada  
    THEN check se o retorno é ok
    """
    try:
        precond("202301") # Referencia OK
    except Exception as ex:
        assert False, "Esperado OK, retornando {ex}".format(ex=ex)     

def test_precond_nok():

    """
    GIVEN uma referencia
    WHEN  uma precondição negativa é acionada  
    THEN check se o retorno é não ok
    """
    with pytest.raises(AssertionError) as excinfo:
        precond("205001") # Referencia NOK

    assert str(excinfo.value)[:52] == 'Precondição da Macica não atendida para a referência'         



