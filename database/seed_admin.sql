USE sims_db;

-- Insert the Super Admin (Password is 'admin123')
INSERT INTO users (staff_id, name, email, password_hash, role)
VALUES (
    'ADM001', 
    'Super Admin', 
    'admin@sims.com', 
    'scrypt:32768:8:1$kRX7b0s2dJ9vL4yH$4c0e356828552140411833075677028167664448557342732525166258074601', 
    'admin'
);