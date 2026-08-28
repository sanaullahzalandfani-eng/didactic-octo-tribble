from flask import Flask, render_template, request, redirect, session
import sqlite3
import os
from datetime import date, timedelta

app = Flask(__name__)

# ==========================================
# SECRET KEY
# ==========================================

app.secret_key = "zaland_hospital_secret_2026"


# ==========================================
# DATABASE
# ==========================================

DATABASE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "hospital_new.db"
)

print("DATABASE PATH:", DATABASE)


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# ==========================================
# DATABASE SETUP
# ==========================================

def create_tables():

    connection = get_db()
    cursor = connection.cursor()

    # PATIENTS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            father_name TEXT,
            age INTEGER,
            gender TEXT,
            phone TEXT,
            address TEXT,
            patient_type TEXT,
            diagnosis TEXT,
            doctor_name TEXT,
            admission_date TEXT,
            notes TEXT
        )
    """)

    cursor.execute("PRAGMA table_info(patients)")
    patient_columns = [row[1] for row in cursor.fetchall()]

    for column, sql in [
        ("patient_type", "ALTER TABLE patients ADD COLUMN patient_type TEXT"),
        ("diagnosis", "ALTER TABLE patients ADD COLUMN diagnosis TEXT"),
        ("doctor_name", "ALTER TABLE patients ADD COLUMN doctor_name TEXT"),
        ("admission_date", "ALTER TABLE patients ADD COLUMN admission_date TEXT"),
        ("notes", "ALTER TABLE patients ADD COLUMN notes TEXT")
    ]:
        if column not in patient_columns:
            cursor.execute(sql)

    # DOCTORS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doctor_name TEXT NOT NULL,
            gender TEXT,
            specialty TEXT,
            phone TEXT,
            consultation_fee REAL DEFAULT 0,
            notes TEXT
        )
    """)

    # MEDICINES
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            medicine_name TEXT NOT NULL,
            medicine_type TEXT,
            unit TEXT,
            quantity_in INTEGER DEFAULT 0,
            quantity_out INTEGER DEFAULT 0,
            purchase_price REAL DEFAULT 0,
            selling_price REAL DEFAULT 0,
            batch_number TEXT,
            expiry_date TEXT,
            supplier TEXT,
            notes TEXT
        )
    """)

    # MEDICINE USAGE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medicine_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            medicine_id INTEGER NOT NULL,
            patient_id INTEGER,
            quantity INTEGER NOT NULL,
            usage_date TEXT NOT NULL,
            notes TEXT
        )
    """)

    # EQUIPMENT
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS equipment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipment_name TEXT NOT NULL,
            equipment_type TEXT,
            unit TEXT,
            quantity_in INTEGER DEFAULT 0,
            quantity_out INTEGER DEFAULT 0,
            purchase_price REAL DEFAULT 0,
            supplier TEXT,
            purchase_date TEXT,
            condition TEXT,
            notes TEXT
        )
    """)

    # EQUIPMENT USAGE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS equipment_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipment_id INTEGER NOT NULL,
            patient_id INTEGER,
            quantity INTEGER NOT NULL,
            usage_date TEXT NOT NULL,
            notes TEXT
        )
    """)

    # INCOME
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS income (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            income_type TEXT NOT NULL,
            patient_id INTEGER,
            doctor_id INTEGER,
            amount REAL NOT NULL,
            income_date TEXT NOT NULL,
            description TEXT,
            notes TEXT
        )
    """)

    # EXPENSES
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            expense_type TEXT NOT NULL,
            amount REAL NOT NULL,
            expense_date TEXT NOT NULL,
            description TEXT,
            notes TEXT
        )
    """)

    # SETTINGS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY,
            hospital_name TEXT,
            address TEXT,
            phone TEXT,
            email TEXT,
            logo TEXT,
            theme_color TEXT
        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO settings
        (id, hospital_name, address, phone, email, logo, theme_color)
        VALUES
        (1, 'ځلاند روغتون', '', '', '', '🏥', '#2563eb')
    """)

    connection.commit()
    connection.close()

    print("DATABASE TABLES READY")


# جوړول
create_tables()


# ==========================================
# LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if username == "admin" and password == "1234":

            session["logged_in"] = True

            return redirect("/")

        return "Username یا Password غلط دی"

    return render_template("login.html")


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


# ==========================================
# DASHBOARD
# ==========================================

@app.route("/")
def dashboard():

    if not session.get("logged_in"):
        return redirect("/login")

    connection = get_db()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM patients")
    total_patients = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM doctors")
    total_doctors = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM medicines")
    total_medicines = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM equipment")
    total_equipment = cursor.fetchone()[0]

    cursor.execute("""
        SELECT *
        FROM settings
        WHERE id = 1
    """)

    settings_data = cursor.fetchone()

    connection.close()

    return render_template(
        "dashboard.html",
        total_patients=total_patients,
        total_doctors=total_doctors,
        total_medicines=total_medicines,
        total_equipment=total_equipment,
        settings=settings_data
    )


# ==========================================
# PATIENTS
# ==========================================

@app.route("/patients", methods=["GET", "POST"])
def patients():

    if not session.get("logged_in"):
        return redirect("/login")

    connection = get_db()
    cursor = connection.cursor()

    if request.method == "POST":

        cursor.execute("""
            INSERT INTO patients (
                patient_name,
                father_name,
                age,
                gender,
                phone,
                address,
                patient_type,
                diagnosis,
                doctor_name,
                admission_date,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            request.form.get("patient_name"),
            request.form.get("father_name"),
            request.form.get("age"),
            request.form.get("gender"),
            request.form.get("phone"),
            request.form.get("address"),
            request.form.get("patient_type"),
            request.form.get("diagnosis"),
            request.form.get("doctor_name"),
            request.form.get("admission_date") or date.today().isoformat(),
            request.form.get("notes")
        ))

        connection.commit()
        connection.close()

        return redirect("/patients")

    cursor.execute("""
        SELECT *
        FROM patients
        ORDER BY id DESC
    """)

    patients_list = cursor.fetchall()

    connection.close()

    return render_template(
        "patients.html",
        patients=patients_list
    )


# ==========================================
# DOCTORS
# ==========================================

@app.route("/doctors", methods=["GET", "POST"])
def doctors():

    if not session.get("logged_in"):
        return redirect("/login")

    connection = get_db()
    cursor = connection.cursor()

    if request.method == "POST":

        cursor.execute("""
            INSERT INTO doctors (
                doctor_name,
                gender,
                specialty,
                phone,
                consultation_fee,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            request.form.get("doctor_name"),
            request.form.get("gender"),
            request.form.get("specialty"),
            request.form.get("phone"),
            request.form.get("consultation_fee") or 0,
            request.form.get("notes")
        ))

        connection.commit()
        connection.close()

        return redirect("/doctors")

    cursor.execute("""
        SELECT *
        FROM doctors
        ORDER BY id DESC
    """)

    doctors_list = cursor.fetchall()

    connection.close()

    return render_template(
        "doctors.html",
        doctors=doctors_list
    )


# ==========================================
# MEDICINES
# ==========================================

@app.route("/medicines", methods=["GET", "POST"])
def medicines():

    if not session.get("logged_in"):
        return redirect("/login")

    connection = get_db()
    cursor = connection.cursor()

    if request.method == "POST":

        cursor.execute("""
            INSERT INTO medicines (
                medicine_name,
                medicine_type,
                unit,
                quantity_in,
                quantity_out,
                purchase_price,
                selling_price,
                batch_number,
                expiry_date,
                supplier,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            request.form.get("medicine_name"),
            request.form.get("medicine_type"),
            request.form.get("unit"),
            request.form.get("quantity_in") or 0,
            0,
            request.form.get("purchase_price") or 0,
            request.form.get("selling_price") or 0,
            request.form.get("batch_number"),
            request.form.get("expiry_date"),
            request.form.get("supplier"),
            request.form.get("notes")
        ))

        connection.commit()
        connection.close()

        return redirect("/medicines")

    cursor.execute("""
        SELECT *
        FROM medicines
        ORDER BY id DESC
    """)

    medicines_list = cursor.fetchall()

    connection.close()

    return render_template(
        "medicines.html",
        medicines=medicines_list
    )


# ==========================================
# MEDICINE USAGE
# ==========================================

@app.route("/medicine-usage", methods=["GET", "POST"])
def medicine_usage():

    if not session.get("logged_in"):
        return redirect("/login")

    connection = get_db()
    cursor = connection.cursor()

    if request.method == "POST":

        medicine_id = request.form.get("medicine_id")
        patient_id = request.form.get("patient_id")
        quantity = request.form.get("quantity")
        usage_date = request.form.get("usage_date") or date.today().isoformat()
        notes = request.form.get("notes")

        cursor.execute(
            "SELECT * FROM medicines WHERE id = ?",
            (medicine_id,)
        )

        medicine = cursor.fetchone()

        if medicine is None:
            connection.close()
            return "درمل پیدا نه شو"

        if not quantity or int(quantity) <= 0:
            connection.close()
            return "مقدار باید له صفر څخه زیات وي"

        remaining = (
            int(medicine["quantity_in"])
            - int(medicine["quantity_out"])
        )

        if int(quantity) > remaining:
            connection.close()
            return "د درملو موجودي کافي نه ده. پاتې مقدار: " + str(remaining)

        cursor.execute("""
            INSERT INTO medicine_usage
            (medicine_id, patient_id, quantity, usage_date, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (
            medicine_id,
            patient_id if patient_id else None,
            quantity,
            usage_date,
            notes
        ))

        cursor.execute("""
            UPDATE medicines
            SET quantity_out = quantity_out + ?
            WHERE id = ?
        """, (quantity, medicine_id))

        connection.commit()
        connection.close()

        return redirect("/medicine-usage")

    cursor.execute("""
        SELECT *
        FROM medicines
        ORDER BY medicine_name
    """)

    medicines_list = cursor.fetchall()

    cursor.execute("""
        SELECT *
        FROM patients
        ORDER BY patient_name
    """)

    patients_list = cursor.fetchall()

    cursor.execute("""
        SELECT
            medicine_usage.id,
            medicines.medicine_name,
            patients.patient_name,
            medicine_usage.quantity,
            medicine_usage.usage_date,
            medicine_usage.notes
        FROM medicine_usage
        LEFT JOIN medicines
            ON medicine_usage.medicine_id = medicines.id
        LEFT JOIN patients
            ON medicine_usage.patient_id = patients.id
        ORDER BY medicine_usage.id DESC
    """)

    usages = cursor.fetchall()

    connection.close()

    return render_template(
        "medicine_usage.html",
        medicines=medicines_list,
        patients=patients_list,
        usages=usages
    )


# ==========================================
# EQUIPMENT
# ==========================================

@app.route("/equipment", methods=["GET", "POST"])
def equipment():

    if not session.get("logged_in"):
        return redirect("/login")

    connection = get_db()
    cursor = connection.cursor()

    if request.method == "POST":

        cursor.execute("""
            INSERT INTO equipment (
                equipment_name,
                equipment_type,
                unit,
                quantity_in,
                quantity_out,
                purchase_price,
                supplier,
                purchase_date,
                condition,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            request.form.get("equipment_name"),
            request.form.get("equipment_type"),
            request.form.get("unit"),
            request.form.get("quantity_in") or 0,
            0,
            request.form.get("purchase_price") or 0,
            request.form.get("supplier"),
            request.form.get("purchase_date"),
            request.form.get("condition"),
            request.form.get("notes")
        ))

        connection.commit()
        connection.close()

        return redirect("/equipment")

    cursor.execute("""
        SELECT *
        FROM equipment
        ORDER BY id DESC
    """)

    equipment_list = cursor.fetchall()

    connection.close()

    return render_template(
        "equipment.html",
        equipment=equipment_list
    )


# ==========================================
# EQUIPMENT USAGE
# ==========================================

@app.route("/equipment-usage", methods=["GET", "POST"])
def equipment_usage():

    if not session.get("logged_in"):
        return redirect("/login")

    connection = get_db()
    cursor = connection.cursor()

    if request.method == "POST":

        equipment_id = request.form.get("equipment_id")
        patient_id = request.form.get("patient_id")
        quantity = request.form.get("quantity")
        usage_date = request.form.get("usage_date") or date.today().isoformat()
        notes = request.form.get("notes")

        cursor.execute(
            "SELECT * FROM equipment WHERE id = ?",
            (equipment_id,)
        )

        equipment_item = cursor.fetchone()

        if equipment_item is None:
            connection.close()
            return "طبي سامان پیدا نه شو"

        if not quantity or int(quantity) <= 0:
            connection.close()
            return "مقدار باید له صفر څخه زیات وي"

        remaining = (
            int(equipment_item["quantity_in"])
            - int(equipment_item["quantity_out"])
        )

        if int(quantity) > remaining:
            connection.close()
            return "د طبي سامان موجودي کافي نه ده. پاتې مقدار: " + str(remaining)

        cursor.execute("""
            INSERT INTO equipment_usage
            (equipment_id, patient_id, quantity, usage_date, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (
            equipment_id,
            patient_id if patient_id else None,
            quantity,
            usage_date,
            notes
        ))

        cursor.execute("""
            UPDATE equipment
            SET quantity_out = quantity_out + ?
            WHERE id = ?
        """, (quantity, equipment_id))

        connection.commit()
        connection.close()

        return redirect("/equipment-usage")

    cursor.execute("""
        SELECT *
        FROM equipment
        ORDER BY equipment_name
    """)

    equipment_list = cursor.fetchall()

    cursor.execute("""
        SELECT *
        FROM patients
        ORDER BY patient_name
    """)

    patients_list = cursor.fetchall()

    cursor.execute("""
        SELECT
            equipment_usage.id,
            equipment.equipment_name,
            patients.patient_name,
            equipment_usage.quantity,
            equipment_usage.usage_date,
            equipment_usage.notes
        FROM equipment_usage
        LEFT JOIN equipment
            ON equipment_usage.equipment_id = equipment.id
        LEFT JOIN patients
            ON equipment_usage.patient_id = patients.id
        ORDER BY equipment_usage.id DESC
    """)

    usages = cursor.fetchall()

    connection.close()

    return render_template(
        "equipment_usage.html",
        equipment=equipment_list,
        patients=patients_list,
        usages=usages
    )


# ==========================================
# INCOME
# ==========================================

@app.route("/income", methods=["GET", "POST"])
def income():

    if not session.get("logged_in"):
        return redirect("/login")

    connection = get_db()
    cursor = connection.cursor()

    if request.method == "POST":

        income_type = request.form.get("income_type")
        patient_id = request.form.get("patient_id")
        doctor_id = request.form.get("doctor_id")
        amount = request.form.get("amount")
        income_date = request.form.get("income_date") or date.today().isoformat()
        description = request.form.get("description")
        notes = request.form.get("notes")

        try:
            amount_value = float(amount)
        except (TypeError, ValueError):
            connection.close()
            return "د عاید مبلغ صحیح ولیکه"

        if amount_value < 0:
            connection.close()
            return "د عاید مبلغ صحیح ولیکه"

        cursor.execute("""
            INSERT INTO income (
                income_type,
                patient_id,
                doctor_id,
                amount,
                income_date,
                description,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            income_type,
            patient_id if patient_id else None,
            doctor_id if doctor_id else None,
            amount_value,
            income_date,
            description,
            notes
        ))

        connection.commit()
        connection.close()

        return redirect("/income")

    cursor.execute("""
        SELECT *
        FROM patients
        ORDER BY patient_name
    """)

    patients_list = cursor.fetchall()

    cursor.execute("""
        SELECT *
        FROM doctors
        ORDER BY doctor_name
    """)

    doctors_list = cursor.fetchall()

    cursor.execute("""
        SELECT
            income.id,
            income.income_type,
            income.amount,
            income.income_date,
            income.description,
            income.notes,
            patients.patient_name,
            doctors.doctor_name
        FROM income
        LEFT JOIN patients
            ON income.patient_id = patients.id
        LEFT JOIN doctors
            ON income.doctor_id = doctors.id
        ORDER BY income.id DESC
    """)

    incomes = cursor.fetchall()

    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM income
    """)

    total_income = cursor.fetchone()[0]

    connection.close()

    return render_template(
        "income.html",
        patients=patients_list,
        doctors=doctors_list,
        incomes=incomes,
        total_income=total_income
    )


# ==========================================
# EXPENSES
# ==========================================

@app.route("/expenses", methods=["GET", "POST"])
def expenses():

    if not session.get("logged_in"):
        return redirect("/login")

    connection = get_db()
    cursor = connection.cursor()

    if request.method == "POST":

        expense_type = request.form.get("expense_type")
        amount = request.form.get("amount")
        expense_date = request.form.get("expense_date") or date.today().isoformat()
        description = request.form.get("description")
        notes = request.form.get("notes")

        try:
            amount_value = float(amount)
        except (TypeError, ValueError):
            connection.close()
            return "د مصرف مبلغ صحیح ولیکه"

        if amount_value < 0:
            connection.close()
            return "د مصرف مبلغ صحیح ولیکه"

        cursor.execute("""
            INSERT INTO expenses (
                expense_type,
                amount,
                expense_date,
                description,
                notes
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            expense_type,
            amount_value,
            expense_date,
            description,
            notes
        ))

        connection.commit()
        connection.close()

        return redirect("/expenses")

    cursor.execute("""
        SELECT *
        FROM expenses
        ORDER BY id DESC
    """)

    expenses_list = cursor.fetchall()

    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
    """)

    total_expenses = cursor.fetchone()[0]

    connection.close()

    return render_template(
        "expense.html",
        expenses=expenses_list,
        total_expenses=total_expenses
    )


# ==========================================
# SETTINGS
# ==========================================

@app.route("/settings", methods=["GET", "POST"])
def settings():

    if not session.get("logged_in"):
        return redirect("/login")

    connection = get_db()
    cursor = connection.cursor()

    if request.method == "POST":

        hospital_name = request.form.get("hospital_name")
        address = request.form.get("address")
        phone = request.form.get("phone")
        email = request.form.get("email")
        logo = request.form.get("logo")
        theme_color = request.form.get("theme_color")

        cursor.execute("""
            UPDATE settings
            SET
                hospital_name = ?,
                address = ?,
                phone = ?,
                email = ?,
                logo = ?,
                theme_color = ?
            WHERE id = 1
        """, (
            hospital_name,
            address,
            phone,
            email,
            logo,
            theme_color
        ))

        connection.commit()
        connection.close()

        return redirect("/settings")

    cursor.execute("""
        SELECT *
        FROM settings
        WHERE id = 1
    """)

    settings_data = cursor.fetchone()

    connection.close()

    return render_template(
        "settings.html",
        hospital_name=settings_data["hospital_name"],
        settings=settings_data
    )


# ==========================================
# REPORTS
# ==========================================

@app.route("/reports")
def reports():

    if not session.get("logged_in"):
        return redirect("/login")

    connection = get_db()
    cursor = connection.cursor()

    selected_date = request.args.get(
        "date",
        date.today().isoformat()
    )

    period = request.args.get(
        "period",
        "daily"
    )

    try:
        selected = date.fromisoformat(selected_date)
    except ValueError:
        selected = date.today()
        selected_date = selected.isoformat()

    if period == "weekly":

        start_date = selected - timedelta(
            days=selected.weekday()
        )

        end_date = start_date + timedelta(days=6)

    elif period == "monthly":

        start_date = selected.replace(day=1)

        if selected.month == 12:

            next_month = selected.replace(
                year=selected.year + 1,
                month=1,
                day=1
            )

        else:

            next_month = selected.replace(
                month=selected.month + 1,
                day=1
            )

        end_date = next_month - timedelta(days=1)

    else:

        start_date = selected
        end_date = selected

    start = start_date.isoformat()
    end = end_date.isoformat()

    # PATIENTS
    cursor.execute("""
        SELECT COUNT(*)
        FROM patients
        WHERE admission_date >= ?
        AND admission_date <= ?
    """, (start, end))

    total_patients = cursor.fetchone()[0]

    # DOCTORS
    cursor.execute("""
        SELECT COUNT(*)
        FROM doctors
    """)

    doctor_count = cursor.fetchone()[0]

    # INCOME
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM income
        WHERE income_date >= ?
        AND income_date <= ?
    """, (start, end))

    total_income = cursor.fetchone()[0]

    # EXPENSES
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
        WHERE expense_date >= ?
        AND expense_date <= ?
    """, (start, end))

    total_expenses = cursor.fetchone()[0]

    # NET
    net_income = total_income - total_expenses

    # INCOME LIST
    cursor.execute("""
        SELECT
            income.id,
            income.income_type,
            income.amount,
            income.income_date,
            income.description,
            patients.patient_name,
            doctors.doctor_name
        FROM income
        LEFT JOIN patients
            ON income.patient_id = patients.id
        LEFT JOIN doctors
            ON income.doctor_id = doctors.id
        WHERE income.income_date >= ?
        AND income.income_date <= ?
        ORDER BY income.id DESC
    """, (start, end))

    incomes = cursor.fetchall()

    # EXPENSE LIST
    cursor.execute("""
        SELECT
            id,
            expense_type,
            amount,
            expense_date,
            description
        FROM expenses
        WHERE expense_date >= ?
        AND expense_date <= ?
        ORDER BY id DESC
    """, (start, end))

    expenses_list = cursor.fetchall()

    # DOCTOR REPORT
    cursor.execute("""
        SELECT
            doctors.doctor_name,
            COUNT(income.id) AS patients_count,
            COALESCE(SUM(income.amount), 0) AS doctor_income
        FROM doctors
        LEFT JOIN income
            ON doctors.id = income.doctor_id
            AND income.income_date >= ?
            AND income.income_date <= ?
        GROUP BY doctors.id
        ORDER BY doctor_income DESC
    """, (start, end))

    doctors_report = cursor.fetchall()

    connection.close()

    return render_template(
        "reports.html",
        selected_date=selected_date,
        period=period,
        total_patients=total_patients,
        doctor_count=doctor_count,
        total_income=total_income,
        total_expenses=total_expenses,
        net_income=net_income,
        incomes=incomes,
        expenses=expenses_list,
        doctors_report=doctors_report
    )


# ==========================================
# START SERVER
# ==========================================

if __name__ == "__main__":
    print("FLASK SERVER STARTING...")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )