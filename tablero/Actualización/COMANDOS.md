# Actualizar y publicar el tablero

Ejecute estos comandos desde la raíz del proyecto:

```powershell
Set-Location "$HOME\Documents\Dashboard_cliente"
python ".\tablero\generar_dashboard.py"
git add .
git commit -m "Actualizar tablero de seguimiento de obra"
git push --set-upstream origin main
```
