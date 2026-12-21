// ==============================================================================
// CarpetaDatos — parámetro de texto (Power Query)
//
// Las consultas Fact_Diario.pq y Fact_Diario_Produccion_ERP.pq no llevan rutas
// absolutas: resuelven el CSV como CarpetaDatos & "Fact_Diario.csv".
//
// Crear en Power BI Desktop:
//   Inicio → Administrar parámetros → Nuevo parámetro
//   Nombre: CarpetaDatos
//   Tipo:   Texto
//   Valor:  ruta absoluta de la carpeta dataset_powerbi_taxtech, CON separador final
//           Windows: "D:\proyectos\taxtech-powerbi-finance-iva\dataset_powerbi_taxtech\"
//           macOS:   "/Users/tu-usuario/taxtech-powerbi-finance-iva/dataset_powerbi_taxtech/"
//
// En un proyecto .pbip el mismo parámetro puede pegarse en el editor avanzado.
// Sustituye el marcador de abajo por la ruta local antes de actualizar.
// ==============================================================================
"REEMPLAZA_ESTA_RUTA/dataset_powerbi_taxtech/" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]
