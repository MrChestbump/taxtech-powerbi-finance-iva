// ==============================================================================
// Fact_Diario (Producción ERP) — Motor de etiquetado estructural PGC (RD 1514/2007)
// Clasifica cada asiento por su composición de cuentas, sin depender del texto libre:
// Regularizacion (129 + 6/7), Liquidacion_IVA (472/477 + 4750/4700), Cierre, Apertura, Normal.
//
// Parámetro requerido: CarpetaDatos (texto, con separador de directorio final).
// Definición y ejemplo de valor: power_query/CarpetaDatos.pq.
// Esta consulta no contiene rutas absolutas:
//   CarpetaDatos & "Fact_Diario.csv"
// Apunta el parámetro a la carpeta del extracto real del ERP (mismo esquema de columnas).
// ==============================================================================
let
    RutaArchivo = CarpetaDatos & "Fact_Diario.csv",
    Origen = Csv.Document(
        File.Contents(RutaArchivo),
        [Delimiter = ";", Columns = 8, Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),
    TipadoBase = Table.TransformColumnTypes(
        Encabezados,
        {
            {"Asiento_ID", type text},
            {"Fecha_Asiento", type date},
            {"Cuenta_ID", type text},
            {"Tercero_ID", type text},
            {"CC_ID", type text},
            {"Debe", Currency.Type},
            {"Haber", Currency.Type},
            {"Tipo_Asiento", type text}
        },
        "es-ES"
    ),
    LimpiezaTexto = Table.TransformColumns(
        TipadoBase,
        {
            {"Asiento_ID", each Text.Trim(Text.Clean(_)), type text},
            {"Cuenta_ID", each Text.Trim(Text.Clean(_)), type text},
            {"Tercero_ID", each Text.Trim(Text.Clean(_)), type text},
            {"CC_ID", each Text.Trim(Text.Clean(_)), type text}
        }
    ),
    SinNulos = Table.ReplaceValue(LimpiezaTexto, null, 0, Replacer.ReplaceValue, {"Debe", "Haber"}),

    // Recalcular Tipo_Asiento de forma determinista por composición de cuentas PGC
    BaseSinTipo = Table.RemoveColumns(SinNulos, {"Tipo_Asiento"}, MissingField.Ignore),
    AsientosAgrupados = Table.Group(
        BaseSinTipo,
        {"Asiento_ID"},
        {
            {"Fecha_Ref", each List.Min([Fecha_Asiento]), type date},
            {"Cuentas_Lista", each List.Distinct([Cuenta_ID]), type list},
            {"Detalle", each _, type table}
        }
    ),
    ClasificarAsiento = Table.AddColumn(
        AsientosAgrupados,
        "Tipo_Asiento",
        each
            let
                cuentas    = [Cuentas_Lista],
                fecha      = [Fecha_Ref],
                numCuentas = List.Count(cuentas),
                tiene129   = List.AnyTrue(List.Transform(cuentas, each Text.StartsWith(_, "129"))),
                tienePyG   = List.AnyTrue(List.Transform(cuentas, each Text.StartsWith(_, "6") or Text.StartsWith(_, "7"))),
                tieneIVA   = List.AnyTrue(List.Transform(cuentas, each Text.StartsWith(_, "472") or Text.StartsWith(_, "477"))),
                tieneHPIVA = List.AnyTrue(List.Transform(cuentas, each Text.StartsWith(_, "4750") or Text.StartsWith(_, "4700"))),
                es31Dic    = Date.Month(fecha) = 12 and Date.Day(fecha) = 31,
                es01Ene    = Date.Month(fecha) = 1 and Date.Day(fecha) = 1
            in
                if tiene129 and tienePyG then "Regularizacion"
                else if tieneIVA and tieneHPIVA and not tienePyG then "Liquidacion_IVA"
                else if es31Dic and not tienePyG and numCuentas >= 4 then "Cierre"
                else if es01Ene and not tienePyG and numCuentas >= 4 then "Apertura"
                else "Normal",
        type text
    ),
    SeleccionarCols = Table.SelectColumns(ClasificarAsiento, {"Asiento_ID", "Tipo_Asiento", "Detalle"}),
    ExpandirDetalle = Table.ExpandTableColumn(
        SeleccionarCols,
        "Detalle",
        {"Fecha_Asiento", "Cuenta_ID", "Tercero_ID", "CC_ID", "Debe", "Haber"},
        {"Fecha_Asiento", "Cuenta_ID", "Tercero_ID", "CC_ID", "Debe", "Haber"}
    ),
    Reordenar = Table.ReorderColumns(
        ExpandirDetalle,
        {"Asiento_ID", "Fecha_Asiento", "Cuenta_ID", "Tercero_ID", "CC_ID", "Debe", "Haber", "Tipo_Asiento"}
    ),
    TipadoFinal = Table.TransformColumnTypes(
        Reordenar,
        {
            {"Asiento_ID", type text},
            {"Fecha_Asiento", type date},
            {"Cuenta_ID", type text},
            {"Tercero_ID", type text},
            {"CC_ID", type text},
            {"Debe", Currency.Type},
            {"Haber", Currency.Type},
            {"Tipo_Asiento", type text}
        }
    )
in
    TipadoFinal
