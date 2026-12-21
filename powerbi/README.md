# Carpeta del Proyecto Power BI (`.pbip` / `.pbix`)

Guarda aquí tu informe de Power BI Desktop una vez montado con el dataset sintético generado por `../python/generar_dataset_taxtech.py`.

## Recomendación para GitHub: Formato Proyecto Power BI (`.pbip`)
1. En Power BI Desktop, ve a **Archivo → Opciones y configuración → Opciones → Características en versión preliminar**.
2. Activa **Opción para guardar proyectos de Power BI (.pbip)**.
3. Guarda el informe dentro de esta carpeta como **Proyecto de Power BI (`.pbip`)** para que el modelo semántico y las medidas DAX se versionen en texto plano (TMDL/JSON).

## Checklist de Validación Antes del `git push`
- [ ] `Dim_Calendario` marcada como **Tabla de fechas** (`Fecha`).
- [ ] `Mes_Nombre` ordenada por `Mes_Num` y `Periodo_303` ordenada por `AñoTrimestre`.
- [ ] Todas las relaciones en `1:*` con dirección de filtro única (sin bidireccionales).
- [ ] `2026-3T` muestra `[Descuadre IVA Repercutido] = +420,00 €` (`CLI-001`).
- [ ] `2026-4T` muestra `[Descuadre IVA Soportado] = +189,00 €` (`PRV-005`).
- [ ] Capturas de pantalla anonimizadas de las 3 páginas listas para enlazar en el `README.md` raíz.
