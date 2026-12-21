// ==============================================================================
// Dim_Calendario — Calendario fiscal español (Modelo 303 y Time Intelligence)
// Marcar como tabla de fechas sobre [Fecha].
// Ordenar [Mes_Nombre] por [Mes_Num] y [Periodo_303] por [AñoTrimestre].
//
// Vencimiento_303 — convención de días fijos (art. 71.4 RD 1624/1992):
//   1T → 20 de abril;  2T → 20 de julio;  3T → 20 de octubre;
//   4T → 30 de enero del año siguiente.
// No se desplaza la fecha si cae en sábado, domingo o festivo. El calendario
// de la AEAT sí puede pasar el plazo al siguiente día hábil; aquí se conserva
// el día reglamentario en bruto para que el control sea reproducible y no
// dependa de un calendario de festivos. La misma regla no está en el CSV:
// Dim_Calendario.csv trae el calendario base y esta consulta añade el vencimiento.
// ==============================================================================
let
    // Para hacerlo dinámico según Fact_Diario, sustituye estas dos líneas por:
    // FechaInicio = #date(Date.Year(List.Min(Fact_Diario[Fecha_Asiento])), 1, 1),
    // FechaFin    = #date(Date.Year(List.Max(Fact_Diario[Fecha_Asiento])), 12, 31),
    FechaInicio = #date(2025, 1, 1),
    FechaFin    = #date(2026, 12, 31),

    NumeroDias  = Duration.Days(FechaFin - FechaInicio) + 1,
    ListaFechas = List.Dates(FechaInicio, NumeroDias, #duration(1, 0, 0, 0)),
    TablaBase   = Table.FromList(ListaFechas, Splitter.SplitByNothing(), {"Fecha"}, null, ExtraValues.Error),
    TipoFecha   = Table.TransformColumnTypes(TablaBase, {{"Fecha", type date}}),

    AddAnio       = Table.AddColumn(TipoFecha, "Año", each Date.Year([Fecha]), Int64.Type),
    AddTrimNum    = Table.AddColumn(AddAnio, "Trimestre_Num", each Date.QuarterOfYear([Fecha]), Int64.Type),
    AddAnioTrim   = Table.AddColumn(AddTrimNum, "AñoTrimestre", each [Año] * 10 + [Trimestre_Num], Int64.Type),
    AddPeriodo303 = Table.AddColumn(AddAnioTrim, "Periodo_303", each Text.From([Año]) & "-" & Text.From([Trimestre_Num]) & "T", type text),

    AddMesNum     = Table.AddColumn(AddPeriodo303, "Mes_Num", each Date.Month([Fecha]), Int64.Type),
    AddMesNombre  = Table.AddColumn(AddMesNum, "Mes_Nombre", each Text.Proper(Date.MonthName([Fecha], "es-ES")), type text),
    AddAnioMes    = Table.AddColumn(AddMesNombre, "AñoMes", each [Año] * 100 + [Mes_Num], Int64.Type),
    AddFinMes     = Table.AddColumn(AddAnioMes, "Fin_De_Mes", each Date.EndOfMonth([Fecha]), type date),

    // Día fijo del art. 71.4 RD 1624/1992, sin ajuste a día hábil.
    AddVto303 = Table.AddColumn(
        AddFinMes,
        "Vencimiento_303",
        each
            if [Trimestre_Num] = 1 then #date([Año], 4, 20)
            else if [Trimestre_Num] = 2 then #date([Año], 7, 20)
            else if [Trimestre_Num] = 3 then #date([Año], 10, 20)
            else #date([Año] + 1, 1, 30),
        type date
    )
in
    AddVto303
