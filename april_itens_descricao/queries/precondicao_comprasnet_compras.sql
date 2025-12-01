SELECT count(Cod) as qtd_itens

FROM
(
    /****** UNION PARA REUNIR comprasnet E compras ******/
    SELECT
        comprasnet.[prgCod] as Cod,
        comprasnet.[prgDataHom] as DataHom
    FROM
    (
        /****** UNION PARA REUNIR comprasnet.[tbl_Pregao] E comprasnet.[tbl_Pregao_hist] ******/
        SELECT
            [tbl_Pregao].[prgCod],
            [tbl_Pregao].[prgDataHom]
        FROM [BD_COMPRASNET].[dbo].[tbl_Pregao]

        UNION

        SELECT
            [tbl_Pregao_hist].[prgCod],
            [tbl_Pregao_hist].[prgDataHom]
        FROM [BD_COMPRASNET].[dbo].[tbl_Pregao_hist]
    ) AS comprasnet
    WHERE comprasnet.[prgDataHom] >= DATEADD(MONTH, -1, CONVERT(DATETIME, :ano_mes_ref + '01 00:00:00.000', 112))
    AND comprasnet.[prgDataHom] < CONVERT(DATETIME, :ano_mes_ref + ' 00:00:00.000', 112)
    
    UNION

    SELECT
        [ID] as Cod,
        [DATA_HORA_HOMOLOGACAO] as DataHom
    FROM [BD_COMPRAS_FASE_EXTERNA].[dbo].[ITEM]
    WHERE [DATA_HORA_HOMOLOGACAO] >= DATEADD(MONTH, -1, CONVERT(DATETIME, :ano_mes_ref + '01 00:00:00.000', 112))
    AND [DATA_HORA_HOMOLOGACAO] < CONVERT(DATETIME, :ano_mes_ref + ' 00:00:00.000', 112)
) AS resultado