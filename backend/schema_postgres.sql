-- VenueBook PostgreSQL Schema for Supabase
-- Converted from MySQL schema_realtime.sql

-- ================================
-- CREATE ENUM TYPES
-- ================================

CREATE TYPE user_role AS ENUM ('user', 'owner', 'admin', 'bot');
CREATE TYPE verification_status AS ENUM ('pending', 'verified', 'rejected');
CREATE TYPE venue_status AS ENUM ('active', 'inactive', 'pending', 'rejected');
CREATE TYPE conversation_type AS ENUM ('customer_owner', 'customer_admin', 'owner_admin', 'with_bot');
CREATE TYPE booking_status AS ENUM ('pending', 'confirmed', 'rejected', 'completed');
CREATE TYPE time_slot AS ENUM ('full-day', 'morning', 'evening');
CREATE TYPE payment_method AS ENUM ('bank-transfer', 'cash');
CREATE TYPE payment_status AS ENUM ('pending', 'completed', 'failed');
CREATE TYPE notification_type AS ENUM ('booking', 'system', 'verification');
CREATE TYPE availability_enum AS ENUM ('yes', 'no');

-- ================================
-- DROP TABLES (in reverse FK order)
-- ================================
DROP TABLE IF EXISTS messages CASCADE;
DROP TABLE IF EXISTS conversations CASCADE;
DROP TABLE IF EXISTS booking_customer_details CASCADE;
DROP TABLE IF EXISTS booking_facilities CASCADE;
DROP TABLE IF EXISTS notifications CASCADE;
DROP TABLE IF EXISTS logs CASCADE;
DROP TABLE IF EXISTS venue_payment_info CASCADE;
DROP TABLE IF EXISTS venue_reviews CASCADE;
DROP TABLE IF EXISTS booking_reviews CASCADE;
DROP TABLE IF EXISTS booking_payments CASCADE;
DROP TABLE IF EXISTS bookings CASCADE;
DROP TABLE IF EXISTS venue_availability CASCADE;
DROP TABLE IF EXISTS venue_facility_map CASCADE;
DROP TABLE IF EXISTS venue_facilities CASCADE;
DROP TABLE IF EXISTS venue_images CASCADE;
DROP TABLE IF EXISTS venues CASCADE;
DROP TABLE IF EXISTS owners CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- ================================
-- 1. USERS
-- ================================
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    phone VARCHAR(50),
    role user_role DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ================================
-- 2. OWNERS
-- ================================
CREATE TABLE owners (
    owner_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    business_name VARCHAR(200),
    cnic VARCHAR(50),
    verification_status verification_status DEFAULT 'pending',
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- ================================
-- 3. VENUES
-- ================================
CREATE TABLE venues (
    venue_id SERIAL PRIMARY KEY,
    owner_id INT NOT NULL,
    name VARCHAR(200) NOT NULL,
    type VARCHAR(50),
    address VARCHAR(500),
    city VARCHAR(100),
    capacity INT,
    base_price NUMERIC(12,2),
    rating NUMERIC(3,2),
    description TEXT,
    status venue_status DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (owner_id) REFERENCES owners(owner_id)
);

-- ================================
-- 4. CONVERSATIONS
-- ================================
CREATE TABLE conversations (
    conversation_id SERIAL PRIMARY KEY,

    user_id INT NULL,
    owner_id INT NULL,
    admin_id INT NULL,
    venue_id INT NULL,

    conversation_type conversation_type DEFAULT 'customer_owner',

    title VARCHAR(255) NULL,
    last_message_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,

    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (owner_id) REFERENCES owners(owner_id),
    FOREIGN KEY (admin_id) REFERENCES users(user_id),
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id),

    CONSTRAINT chk_conversation_type CHECK (
        (conversation_type = 'customer_owner'
            AND user_id IS NOT NULL
            AND owner_id IS NOT NULL
            AND admin_id IS NULL)

        OR
        (conversation_type = 'customer_admin'
            AND user_id IS NOT NULL
            AND owner_id IS NULL
            AND admin_id IS NOT NULL)

        OR
        (conversation_type = 'owner_admin'
            AND user_id IS NULL
            AND owner_id IS NOT NULL
            AND admin_id IS NOT NULL)

        OR
        (conversation_type = 'with_bot'
            AND user_id IS NOT NULL
            AND owner_id IS NULL
            AND admin_id IS NULL)
    ),

    UNIQUE (user_id, owner_id, venue_id),
    UNIQUE (user_id, admin_id),
    UNIQUE (owner_id, admin_id)
);

-- ================================
-- 5. MESSAGES
-- ================================
CREATE TABLE messages (
    message_id SERIAL PRIMARY KEY,
    conversation_id INT NOT NULL,
    sender_id INT NOT NULL,
    content TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (conversation_id)
        REFERENCES conversations(conversation_id)
        ON DELETE CASCADE,

    FOREIGN KEY (sender_id)
        REFERENCES users(user_id)
);

CREATE INDEX idx_conversation_created ON messages(conversation_id, created_at);
CREATE INDEX idx_sender ON messages(sender_id);
CREATE INDEX idx_is_read ON messages(is_read);
CREATE INDEX idx_conversation_unread ON messages(conversation_id, is_read);

-- ================================
-- 6. VENUE_PAYMENT_INFO
-- ================================
CREATE TABLE venue_payment_info (
    id SERIAL PRIMARY KEY,
    venue_id INT NOT NULL,
    account_holder_name VARCHAR(150),
    account_number VARCHAR(100),
    contact_number VARCHAR(50),
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id)
);

-- ================================
-- 7. VENUE IMAGES
-- ================================
CREATE TABLE venue_images (
    image_id SERIAL PRIMARY KEY,
    venue_id INT NOT NULL,
    image_url VARCHAR(1000),
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id)
);

-- ================================
-- 8. FACILITIES
-- ================================
CREATE TABLE venue_facilities (
    facility_id SERIAL PRIMARY KEY,
    facility_name VARCHAR(100),
    extra_price NUMERIC(10,2) DEFAULT 0
);

CREATE TABLE venue_facility_map (
    map_id SERIAL PRIMARY KEY,
    venue_id INT NOT NULL,
    facility_id INT NOT NULL,
    availability availability_enum DEFAULT 'yes',
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id),
    FOREIGN KEY (facility_id) REFERENCES venue_facilities(facility_id)
);

-- ================================
-- 9. AVAILABILITY
-- ================================
CREATE TABLE venue_availability (
    availability_id SERIAL PRIMARY KEY,
    venue_id INT NOT NULL,
    date DATE NOT NULL,
    slot time_slot,
    is_available BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id),
    UNIQUE (venue_id, date, slot)
);

-- ================================
-- 10. BOOKINGS
-- ================================
CREATE TABLE bookings (
    booking_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    venue_id INT NOT NULL,
    event_date DATE NOT NULL,
    slot time_slot,
    event_type VARCHAR(100),
    special_requirements TEXT,
    total_price NUMERIC(12,2),
    status booking_status DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id)
);

-- ================================
-- 11. BOOKING CUSTOMER DETAILS
-- ================================
CREATE TABLE booking_customer_details (
    id SERIAL PRIMARY KEY,
    booking_id INT NOT NULL,
    fullname VARCHAR(150),
    email VARCHAR(255),
    phone_primary VARCHAR(50),
    phone_secondary VARCHAR(50) NULL,
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id)
);

-- ================================
-- 12. BOOKING FACILITIES
-- ================================
CREATE TABLE booking_facilities (
    booking_facility_id SERIAL PRIMARY KEY,
    booking_id INT NOT NULL,
    facility_id INT NOT NULL,
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id),
    FOREIGN KEY (facility_id) REFERENCES venue_facilities(facility_id)
);

-- ================================
-- 13. BOOKING PAYMENTS
-- ================================
CREATE TABLE booking_payments (
    payment_id SERIAL PRIMARY KEY,
    booking_id INT NOT NULL,
    amount NUMERIC(12,2),
    method payment_method,
    trx_id VARCHAR(255) NULL,
    payment_status payment_status,
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id)
);

-- ================================
-- 14. VENUE REVIEWS
-- ================================
CREATE TABLE venue_reviews (
    review_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    venue_id INT NOT NULL,
    rating INT CHECK (rating BETWEEN 1 AND 5),
    review_text TEXT,
    review_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id)
);

-- ================================
-- 15. NOTIFICATIONS
-- ================================
CREATE TABLE notifications (
    notification_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    type notification_type DEFAULT 'system',
    booking_id INT NULL,
    venue_id INT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id),
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id)
);

-- ================================
-- 16. GENERAL LOG TABLE
-- ================================
CREATE TABLE logs (
    log_id SERIAL PRIMARY KEY,
    action_by INT NULL,
    action_type VARCHAR(100),
    target_table VARCHAR(50),
    details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (action_by) REFERENCES users(user_id)
);

-- ================================
-- CREATE INDEXES FOR PERFORMANCE
-- ================================

-- Users indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);

-- Venues indexes
CREATE INDEX idx_venues_owner ON venues(owner_id);
CREATE INDEX idx_venues_status ON venues(status);
CREATE INDEX idx_venues_city ON venues(city);
CREATE INDEX idx_venues_type ON venues(type);

-- Bookings indexes
CREATE INDEX idx_bookings_user ON bookings(user_id);
CREATE INDEX idx_bookings_venue ON bookings(venue_id);
CREATE INDEX idx_bookings_status ON bookings(status);
CREATE INDEX idx_bookings_event_date ON bookings(event_date);

-- Notifications indexes
CREATE INDEX idx_notifications_user ON notifications(user_id);
CREATE INDEX idx_notifications_is_read ON notifications(is_read);

-- Conversations indexes
CREATE INDEX idx_conversations_user ON conversations(user_id);
CREATE INDEX idx_conversations_owner ON conversations(owner_id);
CREATE INDEX idx_conversations_admin ON conversations(admin_id);
