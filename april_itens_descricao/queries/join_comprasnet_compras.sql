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
        THEN '10.520-2002'
        ELSE '8.666-1993'
    END AS Lei                                     -- Lei Vigente

    ,'comprasnet' AS OrigemDado                    -- Origem do Dado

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

    WHERE preg_i.[ipgItem] > 0                                                                         -- pega só itens e não grupo

    AND preg_i.[ipgIdentMat]='M'                                                                       -- pega só materiais

    --AND preg.[prgDataHom]>='2024-11-01 00:00:00.000' AND preg.[prgDataHom]<'2024-12-06 00:00:00.000' -- período desejado
    AND preg.[prgDataHom] > CONVERT(DATETIME, :data_inicio_sql, 112))
    AND preg.[prgDataHom] < CONVERT(DATETIME, :data_final_f, 112)

   AND preg_i.[spgCod] IN (8, 9)                                                                       -- status homologado ou adjudicado

    --AND (classe_m1.[codclassemat]=6505 OR classe_m2.[codclassemat]=6505)                             -- classe de materiais que se deseja pesquisar
    AND (classe_m1.[codclassemat]=:classe OR classe_m2.[codclassemat]=:classe)  

    ) AS TESTE

    --WHERE TESTE.CodClass=6505 AND TESTE.ValUnitHomItem > 0
    WHERE TESTE.CodClass=:classe AND TESTE.ValUnitHomItem > 0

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

    ,'14.133-2021' AS Lei                      -- Lei Vigente

    ,'compras.gov.br' AS OrigemDado                -- Origem do Dado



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

    WHERE item.[TIPO_ITEM_CATALOGO]='M'                                                                                       -- pega só materiais

    --AND item.[DATA_HORA_HOMOLOGACAO]>='2024-11-01 00:00:00.000' AND item.[DATA_HORA_HOMOLOGACAO]<'2024-12-06 00:00:00.000'  -- período desejado
    AND item.[DATA_HORA_HOMOLOGACAO] > CONVERT(DATETIME, :data_inicio_sql, 112))
    AND item.[DATA_HORA_HOMOLOGACAO] < CONVERT(DATETIME, :data_final_f, 112)

    AND item.[HOMOLOGADO] = 'S'                                                                                               -- item está com status homologado
 
    --AND (classe_m1.[codclassemat]=6505 OR classe_m2.[codclassemat]=6505)                                                    -- define a classe de materiais que se deseja pesquisar
    AND (classe_m1.[codclassemat]=:classe OR classe_m2.[codclassemat]=:classe)

    AND prop_i.[SITUACAO] = 6                                                                                                  -- "6":"Proposta adjudicada"

    ) AS TESTE2

    --WHERE TESTE2.CodClass=6505 AND TESTE2.ValUnitHomItem > 0
    WHERE TESTE2.CodClass=:classe AND TESTE2.ValUnitHomItem > 0

	--ORDER BY CodItem, MesHomPreg, RegItem, UFItem
    )

    SELECT * 
    FROM COMPRASNET

    UNION

    SELECT *
    FROM COMPRAS

    ORDER BY CodItem, MesHomPreg, RegItem, UFItem
