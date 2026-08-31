DROP DATABASE IF EXISTS thermal_complex;
CREATE DATABASE thermal_complex;
USE thermal_complex;

CREATE TABLE positions (
    position_id INT AUTO_INCREMENT PRIMARY KEY,
    position_name VARCHAR(50) UNIQUE NOT NULL,
    daily_rate DECIMAL(10,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE employees (
    employee_id INT AUTO_INCREMENT PRIMARY KEY,
    last_name VARCHAR(50) NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    middle_name VARCHAR(50) NULL,
    position_id INT NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    hire_date DATE NOT NULL,
    FOREIGN KEY (position_id) REFERENCES positions(position_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE clients (
    client_id INT AUTO_INCREMENT PRIMARY KEY,
    last_name VARCHAR(50) NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    middle_name VARCHAR(50) NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    registration_date DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE services (
    service_id INT AUTO_INCREMENT PRIMARY KEY,
    service_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    duration INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    client_id INT NOT NULL,
    service_id INT NOT NULL,
    employee_id INT NULL,
    start_datetime DATETIME NOT NULL,
    status ENUM('ожидает', 'подтверждено', 'отменено', 'выполнено') DEFAULT 'ожидает',
    is_paid BOOLEAN DEFAULT FALSE,
    amount DECIMAL(10,2) NULL,
    FOREIGN KEY (client_id) REFERENCES clients(client_id) ON DELETE CASCADE,
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE RESTRICT,
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    payment_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    amount DECIMAL(10,2) NOT NULL,
    method ENUM('наличные', 'карта', 'онлайн') NOT NULL,
    status ENUM('успешно', 'ошибка', 'отменен') DEFAULT 'успешно',
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO positions (position_name, daily_rate) VALUES
('Администратор', 2500.00),
('Массажист', 3000.00),
('Спа-специалист', 2800.00),
('Инструктор по плаванию', 2700.00),
('Менеджер', 3500.00);

INSERT INTO employees (last_name, first_name, middle_name, position_id, phone, email, password_hash, hire_date) VALUES
('Иванов', 'Сергей', 'Петрович', 1, '+79161234567', 'ivanov@termysly.com', 'admin123', '2023-01-15'),
('Петрова', 'Анна', 'Владимировна', 2, '+79161234568', 'petrova@termysly.com', 'massage123', '2023-02-01'),
('Смирнов', 'Алексей', 'Николаевич', 3, '+79161234569', 'smirnov@termysly.com', 'spa123', '2023-03-10'),
('Козлова', 'Екатерина', 'Дмитриевна', 4, '+79161234570', 'kozlova@termysly.com', 'user123', '2023-04-05'),
('Соколов', 'Дмитрий', 'Андреевич', 5, '+79161234571', 'sokolov@termysly.com', 'manager123', '2023-05-01');

INSERT INTO clients (last_name, first_name, middle_name, phone, email, password_hash, registration_date) VALUES
('Морозов', 'Александр', 'Иванович', '+79161234572', 'morozov@mail.ru', 'client123', '2024-01-10 10:30:00'),
('Новикова', 'Ольга', 'Сергеевна', '+79161234573', 'novikova@yandex.ru', 'user123', '2024-02-15 14:20:00'),
('Кузнецов', 'Павел', 'Викторович', '+79161234574', 'kuznetsov@gmail.com', 'test123', '2024-03-20 09:15:00'),
('Васильева', 'Наталья', 'Алексеевна', '+79161234575', 'vasilieva@mail.ru', 'client123', '2024-04-01 16:45:00'),
('Степанов', 'Артем', 'Владимирович', '+79161234576', 'stepanov@yandex.ru', 'user123', '2024-05-01 11:00:00');

INSERT INTO services (service_name, category, duration, price, is_active) VALUES
('Бассейн с гидромассажем', 'Бассейн', 60, 1200.00, TRUE),
('Детский бассейн', 'Бассейн', 45, 800.00, TRUE),
('Расслабляющий массаж', 'Массаж', 60, 2000.00, TRUE),
('Лечебный массаж', 'Массаж', 90, 2800.00, TRUE),
('Спортивный массаж', 'Массаж', 60, 2200.00, TRUE),
('Русская баня на дровах', 'Сауна', 90, 1800.00, TRUE),
('Финская сауна', 'Сауна', 60, 1500.00, TRUE),
('Хаммам', 'Сауна', 60, 1600.00, TRUE),
('SPA-обертывание', 'Уходовые процедуры', 90, 3500.00, TRUE),
('Ароматерапия', 'Уходовые процедуры', 45, 2000.00, TRUE),
('Скрабирование тела', 'Уходовые процедуры', 60, 2800.00, FALSE);

INSERT INTO bookings (client_id, service_id, employee_id, start_datetime, status, is_paid, amount) VALUES
(1, 1, 1, '2024-06-10 10:00:00', 'выполнено', TRUE, 1200.00),
(2, 3, 2, '2024-06-12 14:00:00', 'выполнено', TRUE, 2000.00),
(3, 6, 3, '2024-06-15 11:00:00', 'подтверждено', TRUE, 1800.00),
(1, 4, 4, '2024-06-18 09:00:00', 'ожидает', FALSE, 2800.00),
(4, 2, 1, '2024-06-20 16:00:00', 'ожидает', FALSE, 800.00),
(5, 9, 5, '2024-06-22 13:00:00', 'подтверждено', TRUE, 3500.00),
(2, 5, 2, '2024-06-25 10:00:00', 'отменено', FALSE, 2200.00),
(3, 7, 3, '2024-06-28 15:00:00', 'ожидает', FALSE, 1500.00),
(4, 10, 4, '2024-07-01 11:00:00', 'ожидает', FALSE, 2000.00),
(5, 1, 1, '2024-07-03 14:00:00', 'подтверждено', TRUE, 1200.00);

INSERT INTO payments (booking_id, payment_date, amount, method, status) VALUES
(1, '2024-06-10 10:05:00', 1200.00, 'наличные', 'успешно'),
(2, '2024-06-12 14:10:00', 2000.00, 'карта', 'успешно'),
(3, '2024-06-15 11:05:00', 1800.00, 'онлайн', 'успешно'),
(6, '2024-06-22 13:10:00', 3500.00, 'карта', 'успешно'),
(10, '2024-07-03 14:05:00', 1200.00, 'наличные', 'успешно');

CREATE USER IF NOT EXISTS 'pyuser'@'localhost' IDENTIFIED BY 'mypassword123';
GRANT ALL PRIVILEGES ON thermal_complex.* TO 'pyuser'@'localhost';
FLUSH PRIVILEGES;

SHOW GRANTS FOR 'pyuser'@'localhost';
