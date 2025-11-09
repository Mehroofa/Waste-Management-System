from db import get_connect_to_postgre
from tabulate import tabulate
import getpass

# ---------------------------
# ADMIN MENU
# ---------------------------
def admin_menu():
    while True:
        print("\n--- ADMIN MENU ---")
        print("1. Login")
        print("2. Exit to Main Menu")

        choice = input("Enter your choice: ")

        if choice == '1':
            admin_login()
        elif choice == '2':
            break
        else:
            print("Invalid choice! Try again.")


# ---------------------------
# ADMIN LOGIN
# ---------------------------
def admin_login():
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    print("\n--- Admin Login ---")
    name = input("Enter admin username: ")
    password = getpass.getpass("Enter password: ")

    try:
        cur.execute("SELECT * FROM admin WHERE name=%s AND password=%s", (name, password))
        data = cur.fetchone()

        if data:
            print(f"\n✅ Welcome, {name}!")
            admin_dashboard()
        else:
            print("❌ Invalid credentials!")
    except Exception as e:
        print("❌ Error during login:", e)
    finally:
        conn.close()


# ---------------------------
# ADMIN DASHBOARD
# ---------------------------
def admin_dashboard():
    while True:
        print("\n--- ADMIN DASHBOARD ---")
        print("1. Verify Users")
        print("2. Add Locality")
        print("3. Add Waste Type")
        print("4. Add Collector")
        print("5. Assign Collector to Waste Type")
        print("6. View Complaints")
        print("7. Logout")

        ch = input("Enter your choice: ")

        if ch == '1':
            verify_users()
        elif ch == '2':
            add_locality()
        elif ch == '3':
            add_waste_type()
        elif ch == '4':
            add_collector()
        elif ch == '5':
            assign_collector_waste()
        elif ch == '6':
            view_all_complaints()
        elif ch == '7':
            print("Logging out...")
            break
        else:
            print("Invalid option!")


# ---------------------------
# VERIFY USERS
# ---------------------------
def verify_users():
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    try:
        cur.execute("SELECT user_id, name, email, phone FROM users WHERE verified = FALSE")
        data = cur.fetchall()

        if not data:
            print("No users pending verification.")
            return

        print("\nPending User Verifications:")
        print(tabulate(data, headers=["User ID", "Name", "Email", "Phone"], tablefmt="grid"))

        uid = input("Enter User ID to verify: ")
        cur.execute("UPDATE users SET verified = TRUE WHERE user_id = %s", (uid,))
        conn.commit()
        print("✅ User verified successfully.")
    except Exception as e:
        print("❌ Error verifying user:", e)
    finally:
        conn.close()


# ---------------------------
# ADD LOCALITY
# ---------------------------
def add_locality():
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    try:
        name = input("Enter new locality name: ").strip()
        cur.execute("INSERT INTO localities(locality_name) VALUES (%s)", (name,))
        conn.commit()
        print("✅ Locality added successfully.")
    except Exception as e:
        print("❌ Error adding locality:", e)
    finally:
        conn.close()


# ---------------------------
# ADD WASTE TYPE
# ---------------------------
def add_waste_type():
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    try:
        name = input("Enter waste type (e.g., Food Waste / E-Waste / Garbage): ").strip()
        cur.execute("INSERT INTO waste_types(waste_name) VALUES (%s)", (name,))
        conn.commit()
        print("✅ Waste type added successfully.")
    except Exception as e:
        print("❌ Error adding waste type:", e)
    finally:
        conn.close()


# ---------------------------
# ADD COLLECTOR
# ---------------------------
def add_collector():
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    try:
        name = input("Collector Name: ").strip()
        email = input("Collector Email: ").strip()
        password = getpass.getpass("Enter Password: ")
        locality = input("Locality ID: ").strip()
        org = input("Organization ID: ").strip()

        cur.execute("""
            INSERT INTO collectors (name, email, password, locality_id, org_id)
            VALUES (%s, %s, %s, %s, %s)
        """, (name, email, password, locality, org))
        conn.commit()
        print("✅ Collector added successfully.")
    except Exception as e:
        print("❌ Error adding collector:", e)
    finally:
        conn.close()


# ---------------------------
# ASSIGN COLLECTOR TO WASTE TYPE
# ---------------------------
def assign_collector_waste():
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    try:
        cid = input("Collector ID: ").strip()
        wid = input("Waste Type ID: ").strip()

        cur.execute("""
            INSERT INTO collector_waste(collector_id, waste_id)
            VALUES (%s, %s)
        """, (cid, wid))
        conn.commit()
        print("✅ Collector assigned to waste type successfully.")
    except Exception as e:
        print("❌ Error assigning collector:", e)
    finally:
        conn.close()


# ---------------------------
# VIEW ALL COMPLAINTS
# ---------------------------
def view_all_complaints():
    conn = get_connect_to_postgre()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT c.complaint_id, u.name, w.waste_name, l.locality_name, c.status
            FROM complaints c
            JOIN users u ON c.user_id = u.user_id
            JOIN waste_types w ON c.waste_id = w.waste_id
            JOIN localities l ON c.locality_id = l.locality_id
        """)
        data = cur.fetchall()

        if data:
            print("\nAll Complaints:")
            print(tabulate(data, headers=["Complaint ID", "User", "Waste Type", "Locality", "Status"], tablefmt="grid"))
        else:
            print("No complaints found.")
    except Exception as e:
        print("❌ Error viewing complaints:", e)
    finally:
        conn.close()
