# Guía de uso del tablero de obras

## Inicio

Abra el enlace del tablero que le compartió Inversora Macroandes. La fecha y hora debajo del título indican cuándo se actualizaron los datos. El nombre del cliente se configura en `configuracion.js`.

Para cambiar el nombre mostrado en el tablero y en los informes PDF, edite el valor `cliente` en `configuracion.js`.

El tablero se genera desde `Tablero Control Cliente.xlsx`, ubicado en `C:\Users\HP I5\Dropbox\Macroandes\Inversora Macroandes`. Instale los requisitos una sola vez y regenere el tablero después de actualizar el Excel:

```powershell
python -m pip install -r .\tablero\requirements.txt
python .\tablero\generar_dashboard.py
```

La hoja **Tabla de Control** alimenta el resumen de obras y sus archivos. La hoja **Valuaciones** alimenta la tabla y los informes PDF. Si el Excel no tiene las columnas **Abono** o **Saldo**, los informes no las inventan y el saldo total aparece como no disponible.

En **Archivos**, indique el nombre de una subcarpeta que exista dentro de la carpeta de Dropbox indicada arriba. Si la carpeta no existe, el tablero se genera sin adjuntos y muestra un aviso.

Las tarjetas superiores presentan el presupuesto total, el monto desembolsado en las obras en curso, el monto total por pagar y la cantidad de proyectos por estado. El monto desembolsado suma los desembolsos de todas las obras en curso que coincidan con los filtros y la búsqueda aplicados.

## Consultar proyectos

1. En **Todos los proyectos**, seleccione **Todos**, **En curso**, **Listos** o **En estudio** para filtrar la lista.
2. Escriba el nombre de una obra en el campo de búsqueda para localizarla.
3. Seleccione el nombre del proyecto para ver su avance, situación financiera y documentos asociados.
4. Seleccione el botón de archivos de la fila para abrir los documentos o las imágenes disponibles.

## Consultar valuaciones

Seleccione **Valuaciones Pendientes** en el panel izquierdo para ir a la tabla. La tarjeta **Saldo por Valuaciones** muestra el saldo pendiente total cuando la hoja incluye la columna **Saldo**. La tabla presenta las valuaciones registradas por proyecto.

En pantallas pequeñas, deslice horizontalmente la tabla para consultar todas las columnas.

## Descargar informes en PDF

### Informe de obras en curso

Seleccione **Generar resumen de obras en curso PDF**. El informe incluye las obras que aparecen como **En curso**.

### Informe de valuaciones

En el encabezado de la tabla **Valuaciones**, seleccione **Generar PDF**. El informe incluye una presentación general y el detalle de la tabla.

### Guardar el informe

El informe se abrirá en una nueva pestaña. Seleccione **Imprimir / Guardar como PDF** y, en el cuadro de impresión del navegador, elija **Guardar como PDF**. Si no se abre una pestaña, permita las ventanas emergentes para el tablero e inténtelo de nuevo.
