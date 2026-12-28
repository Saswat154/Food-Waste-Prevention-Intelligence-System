-- WasteWise AI - Supabase PostgreSQL Schema
-- Run automatically on initialization when SUPABASE_DB_URL is configured.

CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL UNIQUE,
    contact_email VARCHAR(150),
    phone VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS products (
    product_id VARCHAR(50) PRIMARY KEY,
    product_name VARCHAR(200) NOT NULL,
    category VARCHAR(100) NOT NULL,
    quantity NUMERIC(12, 2) NOT NULL CHECK (quantity >= 0),
    unit VARCHAR(50) NOT NULL,
    purchase_price NUMERIC(12, 2) NOT NULL CHECK (purchase_price >= 0),
    selling_price NUMERIC(12, 2) NOT NULL CHECK (selling_price >= 0),
    purchase_date DATE NOT NULL,
    expiry_date DATE NOT NULL,
    daily_sales NUMERIC(12, 2) NOT NULL DEFAULT 0 CHECK (daily_sales >= 0),
    supplier VARCHAR(150),
    storage_type VARCHAR(100) NOT NULL DEFAULT 'Ambient',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
CREATE INDEX IF NOT EXISTS idx_products_expiry ON products(expiry_date);

CREATE TABLE IF NOT EXISTS sales (
    sale_id SERIAL PRIMARY KEY,
    product_id VARCHAR(50) REFERENCES products(product_id) ON DELETE CASCADE,
    sale_date DATE NOT NULL,
    quantity_sold NUMERIC(12, 2) NOT NULL CHECK (quantity_sold >= 0),
    discount_pct NUMERIC(5, 2) DEFAULT 0,
    revenue NUMERIC(12, 2) NOT NULL DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_sales_product_date ON sales(product_id, sale_date);

CREATE TABLE IF NOT EXISTS forecasts (
    forecast_id SERIAL PRIMARY KEY,
    product_id VARCHAR(50) REFERENCES products(product_id) ON DELETE CASCADE,
    forecast_date DATE NOT NULL,
    predicted_demand NUMERIC(12, 2) NOT NULL,
    model_used VARCHAR(100) NOT NULL,
    mae NUMERIC(10, 4),
    rmse NUMERIC(10, 4),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS waste_predictions (
    prediction_id SERIAL PRIMARY KEY,
    product_id VARCHAR(50) REFERENCES products(product_id) ON DELETE CASCADE,
    remaining_shelf_life_days INTEGER NOT NULL,
    expected_demand NUMERIC(12, 2) NOT NULL,
    predicted_unsold_qty NUMERIC(12, 2) NOT NULL,
    estimated_loss NUMERIC(12, 2) NOT NULL,
    risk_level VARCHAR(20) NOT NULL,
    explanation TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS recommendations (
    recommendation_id SERIAL PRIMARY KEY,
    product_id VARCHAR(50) REFERENCES products(product_id) ON DELETE CASCADE,
    product_name VARCHAR(200) NOT NULL,
    risk_level VARCHAR(20) NOT NULL,
    reason TEXT NOT NULL,
    suggested_action TEXT NOT NULL,
    expected_impact VARCHAR(200),
    data_quality VARCHAR(50) DEFAULT 'Verified',
    approval_status VARCHAR(30) DEFAULT 'Pending Review',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS donation_records (
    donation_id SERIAL PRIMARY KEY,
    product_id VARCHAR(50) REFERENCES products(product_id) ON DELETE SET NULL,
    product_name VARCHAR(200) NOT NULL,
    quantity NUMERIC(12, 2) NOT NULL CHECK (quantity > 0),
    organization_name VARCHAR(200) NOT NULL,
    organization_contact VARCHAR(150),
    eligibility_status VARCHAR(50) NOT NULL DEFAULT 'Verified Safe',
    donation_status VARCHAR(50) NOT NULL DEFAULT 'Pending Pickup',
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS agent_execution_logs (
    log_id SERIAL PRIMARY KEY,
    run_id VARCHAR(64) NOT NULL,
    agent_name VARCHAR(100) NOT NULL,
    status VARCHAR(30) NOT NULL,
    summary TEXT,
    tool_calls TEXT,
    execution_time_ms INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS documents (
    doc_id SERIAL PRIMARY KEY,
    filename VARCHAR(255) NOT NULL UNIQUE,
    doc_type VARCHAR(100) DEFAULT 'Policy / Guideline',
    chunk_count INTEGER DEFAULT 0,
    raw_text TEXT,
    uploaded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS chat_history (
    message_id SERIAL PRIMARY KEY,
    session_id VARCHAR(100) NOT NULL,
    role VARCHAR(20) NOT NULL,
    content TEXT NOT NULL,
    sources TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS user_settings (
    setting_key VARCHAR(100) PRIMARY KEY,
    setting_value TEXT NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
