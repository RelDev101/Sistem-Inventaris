import sqlite3

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from .db import audit_event, get_db, utc_now
from .security import admin_required, login_required

bp = Blueprint("inventory", __name__)


def _item_from_form():
    form = {
        "item_code": request.form.get("item_code", "").strip().upper(),
        "name": request.form.get("name", "").strip(),
        "category": request.form.get("category", "").strip(),
        "quantity": request.form.get("quantity", "").strip(),
        "location": request.form.get("location", "").strip(),
        "description": request.form.get("description", "").strip(),
    }
    errors = []
    if not form["item_code"] or len(form["item_code"]) > 32:
        errors.append("Kode barang wajib diisi dan maksimal 32 karakter.")
    if not form["name"] or len(form["name"]) > 120:
        errors.append("Nama barang wajib diisi dan maksimal 120 karakter.")
    if not form["category"] or len(form["category"]) > 80:
        errors.append("Kategori wajib diisi dan maksimal 80 karakter.")
    if not form["location"] or len(form["location"]) > 120:
        errors.append("Lokasi wajib diisi dan maksimal 120 karakter.")
    if len(form["description"]) > 500:
        errors.append("Deskripsi maksimal 500 karakter.")

    try:
        quantity = int(form["quantity"])
        if quantity < 0 or quantity > 1_000_000:
            raise ValueError
        form["quantity"] = quantity
    except ValueError:
        errors.append("Jumlah stok harus bilangan bulat antara 0 dan 1.000.000.")
    return form, errors


@bp.get("/")
@login_required
def dashboard():
    db = get_db()
    summary = db.execute(
        "SELECT COUNT(*) AS item_count, COALESCE(SUM(quantity), 0) AS total_stock FROM items"
    ).fetchone()
    low_stock = db.execute(
        "SELECT id, item_code, name, quantity, location FROM items "
        "WHERE quantity <= 5 ORDER BY quantity ASC, name COLLATE NOCASE LIMIT 5"
    ).fetchall()
    recent = db.execute(
        "SELECT id, item_code, name, quantity, category FROM items "
        "ORDER BY updated_at DESC, id DESC LIMIT 5"
    ).fetchall()
    return render_template("dashboard.html", summary=summary, low_stock=low_stock, recent=recent)


@bp.get("/items")
@login_required
def items():
    query = request.args.get("q", "").strip()[:80]
    db = get_db()
    if query:
        pattern = f"%{query}%"
        rows = db.execute(
            """SELECT id, item_code, name, category, quantity, location, updated_at
               FROM items
               WHERE item_code LIKE ? COLLATE NOCASE
                  OR name LIKE ? COLLATE NOCASE
                  OR category LIKE ? COLLATE NOCASE
               ORDER BY name COLLATE NOCASE""",
            (pattern, pattern, pattern),
        ).fetchall()
    else:
        rows = db.execute(
            """SELECT id, item_code, name, category, quantity, location, updated_at
               FROM items ORDER BY name COLLATE NOCASE"""
        ).fetchall()
    return render_template("items.html", items=rows, query=query)


@bp.get("/items/<int:item_id>")
@login_required
def item_detail(item_id):
    item = get_db().execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if item is None:
        abort(404)
    return render_template("item_detail.html", item=item)


@bp.route("/items/new", methods=("GET", "POST"))
@admin_required
def item_create():
    if request.method == "POST":
        item, errors = _item_from_form()
        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("item_form.html", item=item, is_edit=False), 400
        try:
            cursor = get_db().execute(
                """INSERT INTO items
                   (item_code, name, category, quantity, location, description, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    item["item_code"], item["name"], item["category"], item["quantity"],
                    item["location"], item["description"], utc_now(), utc_now(),
                ),
            )
            get_db().commit()
        except sqlite3.IntegrityError:
            get_db().rollback()
            flash("Kode barang sudah digunakan. Gunakan kode yang berbeda.", "danger")
            return render_template("item_form.html", item=item, is_edit=False), 400
        audit_event("item_created", user_id=g.user["id"], target_type="item", target_id=cursor.lastrowid)
        flash("Barang berhasil ditambahkan.", "success")
        return redirect(url_for("inventory.item_detail", item_id=cursor.lastrowid))
    return render_template("item_form.html", item=None, is_edit=False)


@bp.route("/items/<int:item_id>/edit", methods=("GET", "POST"))
@admin_required
def item_edit(item_id):
    db = get_db()
    existing = db.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if existing is None:
        abort(404)
    if request.method == "POST":
        item, errors = _item_from_form()
        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("item_form.html", item=item, is_edit=True), 400
        try:
            db.execute(
                """UPDATE items SET item_code = ?, name = ?, category = ?, quantity = ?,
                   location = ?, description = ?, updated_at = ? WHERE id = ?""",
                (
                    item["item_code"], item["name"], item["category"], item["quantity"],
                    item["location"], item["description"], utc_now(), item_id,
                ),
            )
            db.commit()
        except sqlite3.IntegrityError:
            db.rollback()
            flash("Kode barang sudah digunakan oleh barang lain.", "danger")
            return render_template("item_form.html", item=item, is_edit=True), 400
        audit_event("item_updated", user_id=g.user["id"], target_type="item", target_id=item_id)
        flash("Data barang berhasil diperbarui.", "success")
        return redirect(url_for("inventory.item_detail", item_id=item_id))
    return render_template("item_form.html", item=existing, is_edit=True)


@bp.post("/items/<int:item_id>/delete")
@admin_required
def item_delete(item_id):
    db = get_db()
    existing = db.execute("SELECT id FROM items WHERE id = ?", (item_id,)).fetchone()
    if existing is None:
        abort(404)
    db.execute("DELETE FROM items WHERE id = ?", (item_id,))
    db.commit()
    audit_event("item_deleted", user_id=g.user["id"], target_type="item", target_id=item_id)
    flash("Barang berhasil dihapus.", "success")
    return redirect(url_for("inventory.items"))


@bp.get("/admin/activity")
@admin_required
def activity():
    rows = get_db().execute(
        """SELECT audit_logs.event_type, audit_logs.target_type, audit_logs.target_id,
                  audit_logs.created_at, users.username
           FROM audit_logs LEFT JOIN users ON users.id = audit_logs.user_id
           ORDER BY audit_logs.id DESC LIMIT 50"""
    ).fetchall()
    return render_template("activity.html", events=rows)
