import mysql.connector
from datetime import datetime

conn = mysql.connector.connect(
    host = "localhost",
    user = "root",
    password = "mohdsavaaD@123$",
    database = "hotel_db"
)

cursor = conn.cursor()

def admin_login():
    username = input("Username: ")
    password = input("Password: ")

    cursor.execute("SELECT * FROM admin WHERE username=%s AND password=%s", (username, password))
    data = cursor.fetchone()

    if data:
        print("\n Login successful!")
        menu()
    else:
        print("\n Invalid username or password")

def show_rooms():
    cursor.execute("select * from rooms")
    headers = [header[0] for header in cursor.description]
    print("\n Rooms")
    print("\t".join(headers))
    print("."*50)
    for row in cursor.fetchall():
        print (row)


def available_rooms():
    cursor.execute("SELECT * FROM rooms WHERE status = 'available'")
    headers = [header[0] for header in cursor.description]
    print("\n Available Rooms")
    print("\t".join(headers))
    print("."*50)
    for row in cursor.fetchall():
        print(row)

# available_rooms()

def booking():
    try:
        name = input("Name: ")
        phone = input("Number: ")
        proof = input ("ID Proof: ")

        if name == ""  or phone == "" or proof == "":
            print("Name, Phone, Proof cannot be empty")
            return

        cursor.execute("INSERT INTO customers(name, phone, id_proof) VALUES(%s, %s, %s)", (name, phone, proof))
        conn.commit()

        cid = cursor.lastrowid

        available_rooms()
        room = input("Enter Room ID: ")
        cursor.execute(
            "SELECT status, price_per_day FROM rooms WHERE room_id=%s",(room,))
        room_data = cursor.fetchone()

        if room_data is None:
            print("Invalid Room ID")
            return
        
        status, price = room_data

        if status == "booked":
            print("Room already booked")
            return

        checkin = input("Check-in (YYYY-MM-DD): ")
        checkout = input("Checkout (YYYY-MM-DD): ")

        try:
            d1 = datetime.strptime(checkin, "%Y-%m-%d")
            d2 = datetime.strptime(checkout, "%Y-%m-%d")

            days = (d2 - d1).days

        except:
            print(" Invalid date format! Use YYYY-MM-DD")
            return

        total = days * price

        cursor.execute("INSERT INTO bookings VALUES(NULL, %s,%s,%s,%s,%s,%s)", (cid, room, checkin, checkout, days, total))

        cursor.execute("UPDATE rooms SET status = 'Booked' where room_id = %s", (room,))
        conn.commit()

        print("Room booked Successfully!")
        print("Total days:", days)
        print("Total bill:", total)

    except Exception as e:
        print(" Error:", e)

def checkout():
    book_id = input("Enter Room ID")

    cursor.execute("update rooms set status = 'available' where room_id = %s", (book_id,))
    conn.commit()
    print ("Checkout Done")


def update_room():
    room_id = input("Room ID: ")
    price = input("Ner Price: ")

    cursor.execute("update rooms set price_per_day = %s where room_id =%s", (price, room_id))
    conn.commit()
    print("Updated Succesfully!")

def view_bookings():
    cursor.execute("select * from bookings")
    for row in cursor.fetchall():
        print(row)

def search():
    name = input("Enter Name: ")

    cursor.execute("select * from customers where name like %s", ("%" + name + "%",))

    row = cursor.fetchall()

    if not row:
        print("No customer found!")
        return
    
    headers = [header[0] for header in cursor.description]
    print("\n Search Results")
    print("\t".join(headers))
    print("."*50)
    for i in row:
        print(i)

def monthly_report():
    month = input("Enter month (YYYY-MM): ")

    cursor.execute(
        "SELECT COUNT(*) AS Total_Bookings, SUM(total_amount) AS total_income "
        "FROM bookings WHERE checkin LIKE %s",
        (month + "%",)
    )

    data = cursor.fetchone()

    if data[0] == 0:
        print("No bookings found for this month")
    else:
        print("\n Monthly Income Report")
        print("Month:", month)
        print("Total Bookings:", data[0])
        print("Total Income:", data[1])

def menu():
    while True:
        print("\n====== ADMIN MENU ======")
        print("1. Show all rooms")
        print("2. Show available rooms")
        print("3. Book a room")
        print("4. Checkout room")
        print("5. Update Room")
        print("6. Search Customer")
        print("7. Monthly Income Report")
        print("8. Logout")


        ch = input("Choose option: ")

        if ch == "1":
            show_rooms()
        elif ch == "2":
            available_rooms()
        elif ch == "3":
            booking()
        elif ch == "4":
            checkout()   
        elif ch == "5":
            update_room()
        elif ch == "6":
            search() 
        elif ch == "7":
            monthly_report() 
        elif ch == "8":
            print("Logged out successfully!") 
            break
        else: print("Invalid choice! Try again.")


while True:
    print("\n1. Admin Login")
    print("2. Exit")

    option = input("Choose: ")

    if option == "1":
        admin_login()
    elif option == "2":
        print("Exiting...")
        break
    else:
        print("Invalid option!")


