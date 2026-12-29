import sqlite3
import pandas as pd
from datetime import datetime
import tkinter as tk
from tkinter import filedialog
from contextlib import closing

DB_FILE = "transport_db.sqlite"
TABLE_NAME = "transport"

# checks if entered login and password matches user table records in DB
def check_login(login_value, passw_value):
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql(""" SELECT * FROM user
    WHERE login = ? AND password = ?
    """, conn, params=(login_value, passw_value))
    
    conn.close()
    
    if not df.empty:
        return df.iloc[0].to_dict()  # return user data
    return None

def create_table():
    """Create a table if it does not exist"""
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
CREATE TABLE IF NOT EXISTS transport (
    nr INTEGER PRIMARY KEY AUTOINCREMENT,
    sap_po INTEGER,
    sender TEXT,
    delivery TEXT,
    loading TEXT,
    unloading TEXT,
    pallets INTEGER,
    weight REAL,
    forwarder TEXT,
    forwarder_contact TEXT,
    cost INTEGER,
    customs TEXT,
    ref TEXT,
    info TEXT
)
""")
    conn.commit()
    conn.close()
    
def read_all(table_name, id_header):
    """ Reads all data from database """
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql(f"SELECT * FROM {table_name} ORDER BY {id_header}", conn)
    conn.close()
    return df

def add_db(sap_po, sender, sender_adr, sender_cont, delivery, delivery_adr, delivery_cont, loading, loading_to, unloading, unloading_to, pallets, ldm, weight, forwarder, forwarder_contact, cost, customs, ref, temp_min, temp_max, info, add_info_to_order, purch_manager, cargo_type, transport_invoice, order_type, load_reference, unload_reference):
    """Adds new transport order record into database"""
    new_row = pd.DataFrame([{
        "sap_po":	sap_po,
        "sender":	sender,
        "sender_adr": sender_adr,
        "sender_cont": sender_cont,
        "delivery":	delivery,
        "delivery_adr": delivery_adr,
        "delivery_cont": delivery_cont,
        "loading":	loading,
        "loading_to":	loading_to,
        "unloading":unloading,
        "unloading_to":unloading_to,
        "pallets":	pallets,
        "ldm": ldm,
        "weight":	weight,
        "forwarder":forwarder,
        "forwarder_contact":forwarder_contact,
        "cost":		cost,
        "customs":	customs,
        "ref":		ref,
        "temp_min":		temp_min,
        "temp_max":		temp_max,
        "info": info,
        "add_info_to_order": add_info_to_order,
        "purch_manager": purch_manager,
        "cargo_type": cargo_type,
        "transport_invoice": transport_invoice,
        "order_type": order_type,
        "load_reference": load_reference,
        "unload_reference": unload_reference,
    }])
    conn = sqlite3.connect(DB_FILE)
    new_row.to_sql(TABLE_NAME, conn, if_exists="append", index=False)
    new_record = pd.read_sql("SELECT MAX(nr) as nr FROM transport", conn)["nr"].iloc[0]
    conn.close()

    return new_record

# function to update specific data into a database
def add_spec_data(table_name, column_name, id_col, col_nr, entered_value):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    
    query = f"UPDATE {table_name} SET {column_name} = ? WHERE {id_col} = ?"
    cur.execute(query, (entered_value, col_nr))
    
    cur.execute("PRAGMA table_info(transport)")
    print(cur.fetchall())
    
    conn.commit()
    conn.close()

# function to return value from specific doc_loc
def check_doc_loc(number):
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT doc_loc FROM transport WHERE nr = ?",
            (number,)
        )
        row = cursor.fetchone()
    return row[0] if row else None

def add_user(name, surname, role, email, phone, login, password):
    """Adds new user record into database"""
    new_row=pd.DataFrame([{
        'name': name,
        'surname': surname,
        'role': role,
        'email': email,
        'phone': phone,
        'login': login,
        'password': password
    }])
    conn = sqlite3.connect(DB_FILE)
    new_row.to_sql("user", conn, if_exists="append", index=False)
    new_record = pd.read_sql("SELECT MAX(nr) as nr FROM user", conn)["nr"].iloc[0]
    conn.close()

    return new_record

def add_forwarder(name, reg, vat, street, city, postcode, country, payment):
    """Adds new forwarder record into database"""
    new_row=pd.DataFrame([{
        'fw_name': name,
        'fw_reg_nr': reg,
        'fw_vat_nr': vat,
        'fw_street': street,
        'fw_city': city,
        'fw_post_code': postcode,
        'fw_country': country,
        'fw_payment_terms': payment
    }])
    conn = sqlite3.connect(DB_FILE)
    new_row.to_sql("t_forwarder", conn, if_exists="append", index=False)
    new_record = pd.read_sql("SELECT MAX(forwarder_id) as nr FROM t_forwarder", conn)["nr"].iloc[0]
    conn.close()

    return new_record

def add_company(name, reg, vat, street, city, postcode, country, notes, product):
    """Adds new company record into database"""
    new_row=pd.DataFrame([{
        'c_name': name,
        'c_reg': reg,
        'c_vat': vat,
        'c_street': street,
        'c_city': city,
        'c_post_code': postcode,
        'c_country': country,
        'c_notes': notes,
        'c_prod_type': product
    }])
    conn = sqlite3.connect(DB_FILE)
    new_row.to_sql("t_company", conn, if_exists="append", index=False)
    new_record = pd.read_sql("SELECT MAX(company_id) as nr FROM t_company", conn)["nr"].iloc[0]
    conn.close()

    return new_record

def edit_db(nr, updated_values, table_name, id_name = 'nr'):
    """Updates record in a database"""
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    
    set_variables = ", ".join(f"{x} = ?" for x in updated_values)
    values = list(updated_values.values())
    values.append(nr)

    cur.execute(f"UPDATE {table_name} SET {set_variables} WHERE {id_name} = ?", values)
    
    conn.commit()
    conn.close()
    
def search_db(search_value, tableName):
    conn = sqlite3.connect(DB_FILE)
    if tableName == 'transport':
        df = pd.read_sql(f""" SELECT * FROM {tableName}
        WHERE sap_po LIKE ? OR sender LIKE ? OR sender_adr LIKE ? OR delivery LIKE ? OR delivery_adr LIKE ? OR loading LIKE ? OR unloading LIKE ? OR pallets LIKE ? OR weight LIKE ? OR forwarder LIKE ? OR forwarder_contact LIKE ? OR cost LIKE ? OR transport_invoice LIKE ?
        ORDER BY nr
        """, conn, params=(f"%{search_value}%", f"%{search_value}%", f"%{search_value}%", f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%"))
    elif tableName == 't_forwarder':
        df = pd.read_sql(f""" SELECT * FROM {tableName}
        WHERE fw_name LIKE ? OR fw_reg_nr LIKE ? OR fw_vat_nr LIKE ? OR fw_street LIKE ? OR fw_city LIKE ? OR fw_post_code LIKE ? OR fw_country LIKE ? OR fw_payment_terms LIKE ? 
        ORDER BY forwarder_id
        """, conn, params=(f"%{search_value}%", f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%"))
    elif tableName == 't_company':
        df = pd.read_sql(f""" SELECT * FROM {tableName}
        WHERE c_name LIKE ? OR c_reg LIKE ? OR c_vat LIKE ? OR c_street LIKE ? OR c_city LIKE ? OR c_post_code LIKE ? OR c_country LIKE ? OR c_notes LIKE ? 
        ORDER BY company_id
        """, conn, params=(f"%{search_value}%", f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%",f"%{search_value}%"))
    
    conn.close()
    return df

    
def delete_db(nr, table_name, id_name = 'nr'):
    """Deletes selected record/Nr"""
    conn = sqlite3.connect(DB_FILE)
    conn.execute(f"DELETE FROM {table_name} WHERE {id_name} = ?", (nr,))
    conn.commit()
    conn.close()
    
def filter_db(filters):

    conditions = []
    parameters = []

    # Text fields
    for field in ("sender","delivery","forwarder","customs","ref"):

        value = filters.get(field,"").strip()

        if value:
            conditions.append(f"{field} LIKE ?")
            parameters.append(f"%{value}%")

    # Date ranges

    date_ranges = {
        "loading": ("loading_from","loading_to"),
        "unloading": ("unloading_from","unloading_to"),
    }

    for column,(key_from,key_to) in date_ranges.items():

        from_value = filters.get(key_from,"").strip()
        to_value = filters.get(key_to,"").strip()

        if from_value:
            conditions.append(f"{column} >= ?")
            parameters.append(from_value)

        if to_value:
            conditions.append(f"{column} <= ?")
            parameters.append(to_value)

    # Numeric ranges

    numeric_ranges = {
        "sap_po": ("sap_po_from","sap_po_to"),
        "pallets": ("pallets_min","pallets_max"),
        "weight": ("weight_min","weight_max"),
        "cost": ("cost_min","cost_max"),
    }

    for column,(key_from,key_to) in numeric_ranges.items():

        from_value = filters.get(key_from,"").strip()
        to_value = filters.get(key_to,"").strip()

        if from_value:
            conditions.append(f"{column} >= ?")
            parameters.append(float(from_value))

        if to_value:
            conditions.append(f"{column} <= ?")
            parameters.append(float(to_value))

    sql = "SELECT * FROM transport"

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += " ORDER BY nr"

    conn = sqlite3.connect(DB_FILE)

    df = pd.read_sql(sql, conn, params=parameters)

    conn.close()

    return df

def return_forwarders(selected_forwarder_name = None):
    """ Get all current forwarder names from DB """
    forw_list = []
    
    conn = sqlite3.connect(DB_FILE)
    
    if selected_forwarder_name:
        fw_id = pd.read_sql(f"SELECT forwarder_id FROM t_forwarder WHERE fw_name = '{selected_forwarder_name}'", conn)
        conn.close()
        print(f'fw_id = {fw_id}')
         # Pārbauda, vai rezultāts nav tukšs
        if not fw_id.empty:
            print(f'int(fw_id.iloc[0, 0]) = {int(fw_id.iloc[0, 0])}')
            return int(fw_id.iloc[0, 0]) 
    
    else:
        df = pd.read_sql(f"SELECT fw_name FROM t_forwarder ORDER BY fw_name", conn)
        conn.close()
        forw_list = df['fw_name'].tolist()
        forw_list.sort()
        return forw_list
    
def return_fw_data(forwarder_name):
    """ Get all data of a specific forwarder (returned in dataframe) - used in pdf.py to display forwarder details """
    if forwarder_name:
        conn = sqlite3.connect(DB_FILE)
        df = pd.read_sql("""SELECT * FROM t_forwarder WHERE fw_name = ?""", conn, params=(forwarder_name,))
        conn.close()
        return df

def return_fw_contact_df(contact_name, forwarder_id):
    """ Get all data of a specific forwarder contact (returned in dataframe) - used in pdf.py to display contact details """
    if contact_name:
        conn = sqlite3.connect(DB_FILE)
        df = pd.read_sql("SELECT * FROM t_fw_contact WHERE (fw_c_name || ' ' || fw_c_surname) = ? AND forwarder_id = ?", conn, params=(contact_name, int(forwarder_id)))
        conn.close()
        return df
    return pd.DataFrame() # returns empty df

def return_fw_contacts(forwarder_id, list_required = None):
    conn = sqlite3.connect(DB_FILE)
    
    if list_required:
        df = pd.read_sql(f"SELECT fw_c_name || ' ' || fw_c_surname FROM t_fw_contact  WHERE forwarder_id = {forwarder_id} ORDER BY fw_c_name", conn)
        conn.close()
        forw_cont_list = df.iloc[:, 0].tolist()
        return forw_cont_list
    else:
        df = pd.read_sql(f"SELECT * FROM t_fw_contact WHERE forwarder_id = {forwarder_id} ORDER BY fw_contact_id", conn)
        conn.close()
        return df

def add_fw_contact(fw_id, fwc_name, fwc_surname, fwc_position, fwc_phone, fwc_email):
    """Adds new forwarder contact record into database"""
    new_row=pd.DataFrame([{
        'forwarder_id': fw_id,
        'fw_c_name': fwc_name,
        'fw_c_surname': fwc_surname,
        'fw_c_position': fwc_position,
        'fw_c_phone': fwc_phone,
        'fw_c_email': fwc_email
    }])
    conn = sqlite3.connect(DB_FILE)
    new_row.to_sql("t_fw_contact", conn, if_exists="append", index=False)
    new_record = pd.read_sql("SELECT MAX(fw_contact_id) as nr FROM t_fw_contact", conn)["nr"].iloc[0]
    conn.close()

    return new_record

def return_company_contacts(company_id, list_required = None):
    conn = sqlite3.connect(DB_FILE)
    
    if list_required:
        df = pd.read_sql(f"SELECT c_con_name || ' ' || c_con_surname FROM t_company_contact  WHERE company_id = {company_id} ORDER BY c_con_name", conn)
        conn.close()
        company_cont_list = df.iloc[:, 0].tolist()
        return company_cont_list
    else:
        df = pd.read_sql(f"SELECT * FROM t_company_contact WHERE company_id = {company_id} ORDER BY c_con_id", conn)
        conn.close()
        return df
    
def add_company_contact(company_id, compc_name, compc_surname, compc_position, compc_phone, compc_email):
    """Adds new Company Contact record into database"""
    new_row=pd.DataFrame([{
        'company_id': company_id,
        'c_con_name': compc_name,
        'c_con_surname': compc_surname,
        'c_con_position': compc_position,
        'c_con_phone': compc_phone,
        'c_con_email': compc_email
    }])
    conn = sqlite3.connect(DB_FILE)
    new_row.to_sql("t_company_contact", conn, if_exists="append", index=False)
    new_record = pd.read_sql("SELECT MAX(c_con_id) as nr FROM t_company_contact", conn)["nr"].iloc[0]
    conn.close()

    return new_record

def add_company_address(company_id, c_a_name, c_a_street, c_a_city, c_a_post_code, c_a_country, c_a_hours, c_a_book_slot, c_a_reference, c_a_notes):
    """Adds new Company Contact record into database"""
    new_row=pd.DataFrame([{
        'company_id': company_id,
        'adr_name': c_a_name,
        'adr_street': c_a_street,
        'adr_city': c_a_city,
        'adr_post_code': c_a_post_code,
        'adr_country': c_a_country,
        'adr_hours': c_a_hours,
        'adr_book_slot': c_a_book_slot,
        'adr_reference': c_a_reference,
        'adr_notes': c_a_notes,
    }])
    conn = sqlite3.connect(DB_FILE)
    new_row.to_sql("t_company_address", conn, if_exists="append", index=False)
    new_record = pd.read_sql("SELECT MAX(address_id) as nr FROM t_company_address", conn)["nr"].iloc[0]
    conn.close()

    return new_record

def return_company_addresses(company_id, list_required = None):
    conn = sqlite3.connect(DB_FILE)
    
    if list_required:
        df = pd.read_sql(f"SELECT adr_name FROM t_company_address WHERE company_id = {company_id} ORDER BY adr_name", conn)
        conn.close()
        company_cont_list = df.iloc[:, 0].tolist()
        return company_cont_list
    else:
        df = pd.read_sql(f"SELECT * FROM t_company_address WHERE company_id = {company_id} ORDER BY address_id", conn)
        conn.close()
        return df
    
def return_company(selected_company_name = None):
    """ Get one or all company data from DB """
    company_list = []
    
    conn = sqlite3.connect(DB_FILE)
    
    # used if only one company name needs to be returned
    if selected_company_name:
        comp_id = pd.read_sql(
            "SELECT company_id FROM t_company WHERE c_name = ?",
            conn,
            params=(selected_company_name,)
        )
        conn.close()
        print(f'comp_id = {comp_id}')
         # Pārbauda, vai rezultāts nav tukšs
        if not comp_id.empty:
            print(f'int(comp_id.iloc[0, 0]) = {int(comp_id.iloc[0, 0])}')
            return int(comp_id.iloc[0, 0]) 
    # used if all company names need to be returned
    else:
        df = pd.read_sql(f"SELECT c_name FROM t_company ORDER BY c_name", conn)
        conn.close()
        company_list = df['c_name'].tolist()
        company_list.sort()
        return company_list

def return_company_data(company_name):
    """ Get all data of a specific company (returned in dataframe) - used in pdf.py to display company details """
    if company_name:
        conn = sqlite3.connect(DB_FILE)
        df = pd.read_sql("""SELECT * FROM t_company WHERE c_name = ?""", conn, params=(company_name,))
        conn.close()
        return df

def return_company_address(company_name, company_id):
    """ Get all data of a specific company (returned in a dataframe) - used in pdf.py to display contact details """
    if company_name:
        conn = sqlite3.connect(DB_FILE)
        df = pd.read_sql("""SELECT * FROM t_company_address WHERE company_id = ? AND adr_name = ?""", conn, params=(int(company_id), company_name))
        conn.close()
        return df
    return pd.DataFrame() # returns empty df

def return_company_contact(contact_name, company_id):
    """ Get all data of a specific company contact (returned in dataframe) - used in pdf.py to display contact details """
    if contact_name:
        conn = sqlite3.connect(DB_FILE)
        df = pd.read_sql("""SELECT * FROM t_company_contact WHERE (c_con_name || ' ' || c_con_surname) = ? AND company_id = ?""", conn, params=(contact_name, int(company_id)))
        conn.close()
        return df
    return pd.DataFrame() # returns empty df
    
def get_purchase_managers():
    conn = sqlite3.connect(DB_FILE)
    
    purchase_manager_df = pd.read_sql(f"SELECT manager_name || ' ' || manager_surname FROM t_purchase_manager ORDER BY manager_name ASC", conn)
    conn.close()
    purchase_manager_df = purchase_manager_df.iloc[:, 0].tolist()
    purchase_manager_df.sort()
    
    return purchase_manager_df

def get_pallet_details(order_id):
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql("""SELECT * FROM t_pallet_details WHERE order_id = ? ORDER BY pallet_id """, conn, params=(order_id,))
    conn.close()
    return df

def insert_pallet(nr, pll_quantity, pll_length, pll_width, pll_height):
    """Adds new pallet details into database"""
    new_row=pd.DataFrame([{
        'order_id': nr,
        'quantity': pll_quantity,
        'length': pll_length,
        'width': pll_width,
        'height': pll_height
    }])
    conn = sqlite3.connect(DB_FILE)
    new_row.to_sql("t_pallet_details", conn, if_exists="append", index=False)
    #new_record = pd.read_sql("SELECT MAX(pallet_id) as nr FROM t_pallet_details", conn)["nr"].iloc[0]
    conn.close()
    
def get_purchase_manager_df(name_surname):
    conn = sqlite3.connect(DB_FILE)
    
    if name_surname:
        purchase_manager_df = pd.read_sql(f"SELECT * FROM t_purchase_manager WHERE manager_name || ' ' || manager_surname == ?", conn, params=(name_surname,))
        conn.close()
        return purchase_manager_df
    conn.close()
    return pd.DataFrame() # returns empty df

def get_tender_emails(country):
    conn = sqlite3.connect(DB_FILE)
    if country:
        email_string = ''
        emails_df = pd.read_sql(f"""
    SELECT fwc.fw_c_email
            FROM t_tender_contact_countries AS tcc
            INNER JOIN t_fw_contact AS fwc
                ON tcc.tender_contact_id = fwc.fw_contact_id
            WHERE LOWER(TRIM(tcc.country)) = LOWER(?)
    """,
    conn, params=(country,))

    conn.close()
    return "; ".join(emails_df["fw_c_email"].dropna())

def get_contact_countries(contact_id):
    """Reads the list of countries assigned to a forwarder contact."""
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute(
        "SELECT country FROM t_tender_contact_countries WHERE tender_contact_id = ?",
        (contact_id,)
    )
    rows = cur.fetchall()
    conn.close()
    return [r[0] for r in rows]  # e.g. ["Germany", "Poland"]

def save_contact_countries(contact_id, countries_list):
    """Replaces a forwarder contact's country list with the new one."""
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    # simplest reliable approach: wipe old rows, insert current ones
    cur.execute(
        "DELETE FROM t_tender_contact_countries WHERE tender_contact_id = ?",
        (contact_id,)
    )
    cur.executemany(
        "INSERT INTO t_tender_contact_countries (tender_contact_id, country) VALUES (?, ?)",
        [(contact_id, country) for country in countries_list]
    )

    conn.commit()
    conn.close()
    
# saves 'transport' table data into an Excel file. It adds also countries of the loading addresses.
def save_to_excel():
    # 1. Paslēpj galveno Tkinter logu
    root = tk.Tk()
    root.withdraw()

    # 2. Atver faila saglabāšanas logu
    selected_file_path = filedialog.asksaveasfilename(
        defaultextension=".xlsx",
        filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
        title="Izvēlieties, kur saglabāt Excel failu"
    )

    root.destroy()

    if selected_file_path:
        # 3. Savienojas ar SQLite datubāzi
        conn = sqlite3.connect(DB_FILE)

        # 4. Iegūst visus transport datus + nosūtītāja valsti
        query = """
            SELECT
                t.*,
                a.adr_country AS sender_country
            FROM transport AS t
            LEFT JOIN t_company_address AS a
                ON TRIM(t.sender_adr) = TRIM(a.adr_name) COLLATE NOCASE
            ORDER BY t.nr
        """

        # 5. Ielasa datus pandas DataFrame
        df = pd.read_sql_query(query, conn)

        # 6. Aizver datubāzes savienojumu
        conn.close()

        # 7. Saglabā Excel failu
        df.to_excel(selected_file_path, index=False)

        print(f"Fails veiksmīgi saglabāts šeit: {selected_file_path}")

    else:
        print("Saglabāšana tika atcelta.")

def get_cargo_types():
    """Gets all possible cargo types from DB and saves them in a list"""
    query = """
        SELECT type_name
        FROM t_cargo_type
        WHERE type_name IS NOT NULL
    """
    with closing(sqlite3.connect(DB_FILE)) as conn:
        return [row[0] for row in conn.execute(query)]
    
def get_order_by_type(cargo_type):
    """ Return transport orders of the given type or 'All' for all orders """
    query = "SELECT * FROM transport"
    params = ()
    
    if cargo_type != "All":
        query += " WHERE order_type = ?"
        params = (cargo_type,)
        
    query += " ORDER BY nr DESC"
    
    with closing(sqlite3.connect(DB_FILE)) as conn:
        return (pd.read_sql(query, conn, params=params))