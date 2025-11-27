# 🌪️ Disaster Management System

The **Disaster Management System** is a full-stack web application developed using **Python (Flask)** and **MySQL**.
It streamlines disaster response operations by connecting administrators, volunteers, donors, victims, and rescue teams — allowing coordinated relief management on a unified digital platform.

---

## 📘 Overview

During disaster situations, efficient communication and data management are critical.
This system provides role-based dashboards to manage all aspects of disaster relief — from rescue operations to donation tracking.

**Key Functionalities:**

* Maintain records of disasters, victims, volunteers, and donations.
* Manage rescue operations and assign rescue teams.
* Allow users to register, log in, and track relief activities.
* Enable administrators to monitor all roles and operations centrally.

> ⚙️ The project includes full database integration and working modules for core functions.
> Some additional automation and analytics features are planned for upcoming updates.

---

## 🧩 Tech Stack

**Frontend:**

* HTML5
* CSS3
* JavaScript
* Bootstrap

**Backend:**

* Python (Flask Framework)

**Database:**

* MySQL

**Tools Used:**

* Visual Studio Code
* XAMPP / MySQL Workbench
* Git & GitHub for version control

---

## 📂 Folder Structure

```
Disaster_Management_System/
│
├── app.py                     # Main Flask application
├── database.py                # Database connection and operations
├── database.sql               # MySQL database schema
├── requirements.txt           # Python dependencies
│
├── static/                    # CSS, JS, and image assets
│
├── templates/                 # HTML templates (Frontend UI)
│   ├── admin_dashboard.html
│   ├── donor_dashboard.html
│   ├── victim_dashboard.html
│   ├── volunteer_dashboard.html
│   ├── rescue_team_dashboard.html
│   ├── login.html
│   └── base.html
│
├── venv/                      # Virtual environment (ignored in .gitignore)
├── .gitignore                 # Ignored files and folders
└── README.md                  # Project documentation
```

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/<your-username>/Disaster-Management-System.git
cd Disaster-Management-System
```

### 2️⃣ Create and Activate a Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate      # For Windows
# or
source venv/bin/activate   # For macOS/Linux
```

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Configure and Import the Database

1. Create a database in MySQL:

   ```sql
   CREATE DATABASE disaster_management_system;
   ```
2. Import the schema:

   ```bash
   mysql -u root -p disaster_management_system < database.sql
   ```
3. Edit `database.py` if needed to match your local credentials:

   ```python
   connection = mysql.connector.connect(
       host="localhost",
       user="root",
       password="your_password",
       database="disaster_management_system"
   )
   ```

---

## ▶️ Run the Application

```bash
python app.py
```

Then open your browser and visit:
👉 **[http://127.0.0.1:5000/](http://127.0.0.1:5000/)**

---

## 🧭 Dashboards & Roles

| Role                | Dashboard                    | Description                                     |
| ------------------- | ---------------------------- | ----------------------------------------------- |
| 🧑‍💼 **Admin**     | `admin_dashboard.html`       | Manage users, view reports, assign rescue teams |
| 🤝 **Donor**        | `donor_dashboard.html`       | Contribute financial/material donations         |
| 🧍‍♂️ **Victim**    | `victim_dashboard.html`      | Request assistance, update needs                |
| 🧑‍🚒 **Volunteer** | `volunteer_dashboard.html`   | Participate in field operations                 |
| 🚨 **Rescue Team**  | `rescue_team_dashboard.html` | Manage rescue missions and track operations     |

---

## 🧾 Current Status

| Feature                   | Status             |
| ------------------------- | ------------------ |
| Login & Role-based Access | ✅ Working          |
| Admin Dashboard           | ✅ Working          |
| Donor Dashboard           | ✅ Working          |
| Victim Dashboard          | ✅ Working          |
| Volunteer Dashboard       | ✅ Working          |
| Rescue Team Dashboard     | ✅ Integrated       |
| Database (MySQL)          | ✅ Fully Functional |
| Analytics & Reports       | ⚙️ In Progress     |
| Deployment                | 🚧 Planned         |

---

## 🌟 Future Enhancements

* Integrate Google Maps API for real-time rescue location tracking
* Add email/SMS alerts for registered users
* Implement automated resource allocation using data analysis
* Create REST APIs for mobile access
* Deploy on cloud (Render / Vercel / AWS)

---

## 👨‍💻 Author

**Gun Sharma**
B.Tech | Computer Science Engineering
Passionate about building impactful tech-driven solutions for social good and emergency management.

---

### 💡 Notes

This project demonstrates:

* End-to-end web app structure using Flask
* SQL database connectivity and schema design
* Multi-role dashboard integration
* Modular codebase and scalable structure
