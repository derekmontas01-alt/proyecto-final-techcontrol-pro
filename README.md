# TechControl Pro

Sistema web de gestión de inventario tecnológico con control de acceso por roles, categorías, movimientos de stock, alertas automáticas y pruebas automatizadas con Selenium.

**Autor:** Derek Alexander Montas Pirela (2025-0943)  
**Asignatura:** Programación III — ITLA

## Tecnologías utilizadas
- Python 3 + Flask
- SQLite3
- HTML5 / CSS3 (Jinja2)
- Pytest + Selenium + pytest-html

## Instalación y ejecución local
```bash
git clone [https://github.com/derekmontas01-alt/proyecto-final-techcontrol-pro.git](https://github.com/derekmontas01-alt/proyecto-final-techcontrol-pro.git)
cd proyecto-final-techcontrol-pro
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python database.py
python app.py
```

Luego abre `http://127.0.0.1:5000` en tu navegador.

## Credenciales iniciales
- **Administrador:** `admin` / `Admin1234`
- **Operador:** `operador` / `Oper1234`