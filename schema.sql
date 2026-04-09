DROP DATABASE IF EXISTS campusbookstore;
CREATE DATABASE campusbookstore;
USE campusbookstore;

CREATE TABLE students (
    student_id   INT PRIMARY KEY AUTO_INCREMENT,
    name         VARCHAR(100) NOT NULL,
    email        VARCHAR(100) UNIQUE NOT NULL,
    balance      DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    CHECK (balance >= 0)
);

CREATE TABLE books (
    book_id      INT PRIMARY KEY AUTO_INCREMENT,
    title        VARCHAR(200) NOT NULL,
    author       VARCHAR(100) NOT NULL,
    price        DECIMAL(10,2) NOT NULL,
    stock        INT NOT NULL DEFAULT 0,
    seller_id    INT NOT NULL,
    CHECK (stock >= 0),
    CHECK (price > 0),
    FOREIGN KEY (seller_id) REFERENCES students(student_id)
);

CREATE TABLE orders (
    order_id     INT PRIMARY KEY AUTO_INCREMENT,
    buyer_id     INT NOT NULL,
    order_date   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10,2) NOT NULL,
    status       VARCHAR(20) NOT NULL DEFAULT 'pending',
    FOREIGN KEY (buyer_id) REFERENCES students(student_id)
);

CREATE TABLE order_items (
    item_id      INT PRIMARY KEY AUTO_INCREMENT,
    order_id     INT NOT NULL,
    book_id      INT NOT NULL,
    quantity     INT NOT NULL,
    unit_price   DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (book_id) REFERENCES books(book_id)
);

CREATE TABLE transaction_log (
    log_id       INT PRIMARY KEY AUTO_INCREMENT,
    student_id   INT NOT NULL,
    action_type  VARCHAR(50) NOT NULL,
    amount       DECIMAL(10,2),
    log_time     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    notes        VARCHAR(255),
    FOREIGN KEY (student_id) REFERENCES students(student_id)
);

-- 👇 Your names here
INSERT INTO students (name, email, balance) VALUES
    ('Haida M', 'haida@university.edu', 150.00),
    ('Divin F', 'divin@university.edu', 80.00),
    ('Closarah P', 'closarah@university.edu', 200.00),
    ('Grace M', 'grace@university.edu', 20.00),
    ('Rachel K', 'rachel@university.edu', 0.00),
    ('Peniel P', 'peniel@university.edu', 100.00);

-- Books (linked to students by ID)
INSERT INTO books (title, author, price, stock, seller_id) VALUES
    ('Database Systems: The Complete Book', 'Garcia-Molina', 45.00, 3, 1),
    ('Introduction to Algorithms', 'Cormen', 60.00, 1, 2),
    ('Operating System Concepts', 'Silberschatz', 55.00, 2, 3),
    ('Computer Networks', 'Tanenbaum', 40.00, 0, 1),
    ('Discrete Mathematics', 'Rosen', 35.00, 4, 2);