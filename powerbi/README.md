# Carpeta del Proyecto Power BI (`.pbip` / `.pbix`)

Guarda aquí tu informe de Power BI Desktop una vez montado con el dataset sintético generado por `../python/generar_dataset_taxtech.py`.

## Recomendación para GitHub: Formato Proyecto Power BI (`.pbip`)
1. En Power BI Desktop, ve a **Archivo → Opciones y configuración → Opciones → Características en versión preliminar**.
2. Activa **Opción para guardar proyectos de Power BI (.pbip)**.
3. Guarda el informe dentro de esta carpeta como **Proyecto de Power BI (`.pbip`)** para que el modelo semántico y las medidas DAX se versionen en texto plano (TMDL/JSON).

## Checklist de Validación Antes del `git push`
- [ ] Parámetro de texto `CarpetaDatos` apuntando a `dataset_powerbi_taxtech` (con barra final). Las consultas de `Fact_Diario` no llevan ruta absoluta; ver `../power_query/CarpetaDatos.pq`.
- [ ] `Dim_Calendario` marcada como **Tabla de fechas** (`Fecha`). `Vencimiento_303` usa los días fijos del art. 71.4 RD 1624/1992, sin pasar a día hábil.
- [ ] `Mes_Nombre` ordenada por `Mes_Num` y `Periodo_303` ordenada por `AñoTrimestre`.
- [ ] `IVA_SOP_21_NODED` con régimen **No deducible** y `Porcentaje_Deducible = 0`. No es una operación exenta.
- [ ] Todas las relaciones en `1:*` con dirección de filtro única (sin bidireccionales).
- [ ] `2026-3T` muestra `[Descuadre IVA Repercutido] = +420,00 €` (`CLI-001`).
- [ ] `2026-4T` muestra `[Descuadre IVA Soportado] = +189,00 €` (`PRV-005`).
- [ ] Capturas anonimizadas de las 3 páginas. Enlazarlas en el `README.md` raíz solo cuando los ficheros existan; no dejar rutas de imagen vacías.
