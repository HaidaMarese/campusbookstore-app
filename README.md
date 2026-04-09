# CampusBookstore Transaction App

##  Overview
The CampusBookstore Transaction App is a Flask + MySQL web application designed to manage textbook purchases safely using database transactions.

---

##  Features

- Secure purchase transaction system
- Stock validation
- Balance updates (buyer & seller)
- Automatic rollback on failure
- Transaction logging
- Search books (title & author)
- Login system (admin & student)
- Admin dashboard
- Transaction history page
- Data visualization charts

---

##  Technologies Used

- Python (Flask)
- MySQL
- HTML + Bootstrap
- Chart.js
- GitHub
- Render (deployment)

---

##  Database Tables

- students
- books
- orders
- order_items
- transaction_log
- users

---

## Login Credentials

Admin:
- username: admin
- password: admin123

Student:
- username: student
- password: student123

---

##  Testing

###  Successful Purchase
- stock decreases
- balance updates
- order created
- logs created

###  Out of Stock
- rollback triggered
- no data changes

###  Insufficient Funds
- rollback triggered
- no data changes

---

## Transaction Safety

The system uses database transactions to ensure that:
- All steps succeed together
- Errors trigger rollback
- No inconsistent data is saved

---

##  Additional Features

- Search system
- Admin dashboard
- Transaction history
- Charts for balances and stock

---

## Future Improvements

- Seller dashboard
- Role-based authentication
- Isolation level demo
- Stored procedure transactions
- Cloud database integration

---

##  Deployment

Deployed using Render:
- Build: `pip install -r requirements.txt`
- Start: `gunicorn app:app`

---

## Author

CS.Student@UNCC- HAIDAMAKOUANGOU  
CampusBookstore Database Project