import os
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db_connection, init_db

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "techcontrol-pro-secret-key-2026")

# Asegura que las tablas y datos base existan al iniciar la aplicación
init_db()


# -----------------------------
# Decoradores de seguridad (HU-02)
# -----------------------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("rol") != "Administrador":
            flash("No tiene permisos para acceder a esta sección.", "error")
            return redirect(url_for("dashboard"))
        return f(*args, **kwargs)
    return decorated_function


# -----------------------------
# HU-01 y HU-02: Autenticación y cierre de sesión
# -----------------------------
@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not (4 <= len(username) <= 20) or not (4 <= len(password) <= 20):
            flash("El usuario y la contraseña deben tener entre 4 y 20 caracteres.", "error")
            return render_template("login.html")

        conn = get_db_connection()
        try:
            user = conn.execute(
                "SELECT * FROM usuarios WHERE username = ?", (username,)
            ).fetchone()
        finally:
            conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["rol"] = user["rol"]
            return redirect(url_for("dashboard"))

        flash("Usuario o contraseña incorrectos.", "error")

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "success")
    return redirect(url_for("login"))


# -----------------------------
# HU-03: Gestión de usuarios (solo Administrador)
# -----------------------------
@app.route("/usuarios", methods=["GET", "POST"])
@login_required
@admin_required
def usuarios():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        rol = request.form.get("rol", "").strip()

        if not username or not password or not rol:
            flash("Todos los campos del usuario son obligatorios.", "error")
            return redirect(url_for("usuarios"))

        if not (4 <= len(username) <= 20):
            flash("El nombre de usuario debe tener entre 4 y 20 caracteres.", "error")
            return redirect(url_for("usuarios"))

        if not (6 <= len(password) <= 20):
            flash("La contraseña debe tener entre 6 y 20 caracteres.", "error")
            return redirect(url_for("usuarios"))

        if rol not in ("Administrador", "Operador"):
            flash("El rol seleccionado no es válido.", "error")
            return redirect(url_for("usuarios"))

        conn = get_db_connection()
        try:
            conn.execute(
                "INSERT INTO usuarios (username, password_hash, rol) VALUES (?, ?, ?)",
                (username, generate_password_hash(password), rol),
            )
            conn.commit()
            flash("Usuario creado correctamente.", "success")
        except sqlite3.IntegrityError:
            flash("El nombre de usuario ya está registrado.", "error")
        finally:
            conn.close()

        return redirect(url_for("usuarios"))

    conn = get_db_connection()
    try:
        lista_usuarios = conn.execute(
            "SELECT id, username, rol, creado_en FROM usuarios ORDER BY id ASC"
        ).fetchall()
    finally:
        conn.close()

    return render_template("usuarios.html", usuarios=lista_usuarios)


# -----------------------------
# HU-04: Gestión de categorías
# -----------------------------
@app.route("/categorias", methods=["GET", "POST"])
@login_required
def categorias():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        descripcion = request.form.get("descripcion", "").strip()

        if not (2 <= len(nombre) <= 30):
            flash("El nombre de la categoría debe tener entre 2 y 30 caracteres.", "error")
            return redirect(url_for("categorias"))

        conn = get_db_connection()
        try:
            existente = conn.execute(
                "SELECT id FROM categorias WHERE LOWER(nombre) = LOWER(?)", (nombre,)
            ).fetchone()
            if existente:
                flash("Esta categoría ya existe.", "error")
            else:
                conn.execute(
                    "INSERT INTO categorias (nombre, descripcion) VALUES (?, ?)",
                    (nombre, descripcion),
                )
                conn.commit()
                flash("Categoría registrada correctamente.", "success")
        finally:
            conn.close()

        return redirect(url_for("categorias"))

    conn = get_db_connection()
    try:
        lista_categorias = conn.execute(
            "SELECT id, nombre, descripcion, creado_en FROM categorias ORDER BY nombre ASC"
        ).fetchall()
    finally:
        conn.close()

    return render_template("categorias.html", categorias=lista_categorias)


# -----------------------------
# HU-05 y HU-06: Panel, consulta, filtro y registro de equipos
# -----------------------------
@app.route("/dashboard")
@login_required
def dashboard():
    q = request.args.get("q", "").strip()
    categoria_id = request.args.get("categoria_id", "").strip()

    conn = get_db_connection()
    try:
        lista_categorias = conn.execute(
            "SELECT id, nombre FROM categorias ORDER BY nombre ASC"
        ).fetchall()

        if len(q) > 50:
            flash("La búsqueda no puede exceder los 50 caracteres.", "error")
            equipos = []
        else:
            query = """
                SELECT e.id, e.nombre, e.categoria_id, c.nombre AS categoria_nombre,
                       e.cantidad, e.stock_minimo, e.precio
                FROM equipos e
                JOIN categorias c ON e.categoria_id = c.id
                WHERE 1=1
            """
            params = []

            if q:
                query += " AND LOWER(e.nombre) LIKE LOWER(?)"
                params.append(f"%{q}%")

            if categoria_id.isdigit():
                query += " AND e.categoria_id = ?"
                params.append(int(categoria_id))

            query += " ORDER BY e.id DESC"
            equipos = conn.execute(query, params).fetchall()
    finally:
        conn.close()

    return render_template(
        "dashboard.html",
        equipos=equipos,
        categorias=lista_categorias,
        q=q,
        categoria_id=categoria_id,
    )


@app.route("/equipos/crear", methods=["POST"])
@login_required
def crear_equipo():
    nombre = request.form.get("nombre", "").strip()
    categoria_id_str = request.form.get("categoria_id", "").strip()
    cantidad_str = request.form.get("cantidad", "").strip()
    stock_minimo_str = request.form.get("stock_minimo", "").strip()
    precio_str = request.form.get("precio", "").strip()

    if not nombre or not categoria_id_str or not cantidad_str or not stock_minimo_str or not precio_str:
        flash("Todos los campos del equipo son obligatorios.", "error")
        return redirect(url_for("dashboard"))

    if not (3 <= len(nombre) <= 50):
        flash("El nombre del equipo debe tener entre 3 y 50 caracteres.", "error")
        return redirect(url_for("dashboard"))

    try:
        categoria_id = int(categoria_id_str)
        cantidad = int(cantidad_str)
        stock_minimo = int(stock_minimo_str)
        precio = float(precio_str)
    except ValueError:
        flash("Los valores numéricos del equipo no son válidos.", "error")
        return redirect(url_for("dashboard"))

    if not (1 <= cantidad <= 500):
        flash("La cantidad debe estar entre 1 y 500.", "error")
        return redirect(url_for("dashboard"))

    if not (1 <= stock_minimo <= 100):
        flash("El stock mínimo debe estar entre 1 y 100.", "error")
        return redirect(url_for("dashboard"))

    if not (1 <= precio <= 200000):
        flash("El precio debe estar entre 1 y 200000.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db_connection()
    try:
        cat = conn.execute(
            "SELECT id FROM categorias WHERE id = ?", (categoria_id,)
        ).fetchone()
        if not cat:
            flash("La categoría seleccionada no existe.", "error")
            return redirect(url_for("dashboard"))

        conn.execute(
            """
            INSERT INTO equipos (nombre, categoria_id, cantidad, stock_minimo, precio)
            VALUES (?, ?, ?, ?, ?)
            """,
            (nombre, categoria_id, cantidad, stock_minimo, precio),
        )
        conn.commit()
        flash("Equipo creado correctamente.", "success")
    finally:
        conn.close()

    return redirect(url_for("dashboard"))


# Ruta protegida reservada para el Sprint 2 (HU-08 / HU-10)
@app.route("/movimientos")
@login_required
def movimientos():
    flash("El módulo de movimientos se implementará en el Sprint 2.", "error")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)