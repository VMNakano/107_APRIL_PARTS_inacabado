# tests/conftest.py
import pytest
from datahelper.db import SQL, Oracle
from datahelper.query import get_query
import os


@pytest.fixture(scope='module')
def engine_sql_dese():
    os.environ['APP_ENV']= 'desenv'  
    sql = SQL("conn_sql_server", fast_executemany=True)

    yield sql  # this is where the testing happens!    
    
