// ==============================================================================
// Fact_Diario — Carga, Limpieza y Tipado Currency.Type (Dataset Sintético)
// Sustituye RutaArchivo por la ruta local en tu equipo Windows.
// ==============================================================================
let
    RutaArchivo = "C:\Ruta\A\Tu\Carpeta\dataset_powerbi_taxtech\Fact_Diario.csv",
    Origen = Csv.Document(
        File.Contents(RutaArchivo),
        [Delimiter = ";", Columns = 8, Encoding = 65001, QuoteStyle = QuoteStyle.None]
    ),
    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),

    // Tipado estricto con configuración regional es-ES (Currency.Type = decimal fijo)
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

    // Normalización de claves de texto (elimina espacios y caracteres ocultos)
    LimpiezaTexto = Table.TransformColumns(
        TipadoBase,
        {
            {"Asiento_ID", each Text.Trim(Text.Clean(_)), type text},
            {"Cuenta_ID", each Text.Trim(Text.Clean(_)), type text},
            {"Tercero_ID", each Text.Trim(Text.Clean(_)), type text},
            {"CC_ID", each Text.Trim(Text.Clean(_)), type text},
            {"Tipo_Asiento", each Text.Trim(Text.Clean(_)), type text}
        }
    ),

    // Blindaje contra nulos en importes contables
    SinNulos = Table.ReplaceValue(LimpiezaTexto, null, 0, Replacer.ReplaceValue, {"Debe", "Haber"})
in
    SinNulos
