**Commit**

```powershell
Set-Location "$HOME\Documents\Dashboard_cliente"
python .\tablero\generar_dashboard.py
git add .
git commit -m "Actualizar tablero de seguimiento de obra"
```

**Push**

```powershell
git push -u origin main
```
