import psycopg2

DB_PARAMS = {
    "dbname": "staging_db",
    "user": "postgres",
    "password": "password",
    "host": "localhost",
    "port": "5432"
}

CREATE_TABLE_SQL = """
DROP TABLE IF EXISTS furniture_catalog;
CREATE TABLE furniture_catalog (
    id SERIAL PRIMARY KEY,
    category VARCHAR(100) NOT NULL,
    subcategory VARCHAR(100),
    brand VARCHAR(100),
    model_name VARCHAR(255) NOT NULL,
    style VARCHAR(100) NOT NULL,
    color VARCHAR(50) NOT NULL,
    material VARCHAR(100),
    price_kzt NUMERIC(12, 2) NOT NULL,
    in_stock BOOLEAN DEFAULT TRUE,
    rating NUMERIC(3, 2) DEFAULT 4.5,
    description TEXT
);
"""

INSERT_DATA_SQL = """
INSERT INTO furniture_catalog (category, subcategory, brand, model_name, style, color, material, price_kzt, description) VALUES
-- Living Room (Modern / Neoclassic)
('Sofa', 'Modular', 'Local Mebel', 'Light Grey Modular Sofa', 'Modern', 'Light Grey', 'Fabric/Velour', 350000.00, 'A modern modular sofa with a rectangular shape without massive armrests. Light, minimalist, perfect for modern interiors.'),
('Sofa', 'Sectional', 'Luxury Home', 'Beige Sectional Sofa', 'Neoclassic', 'Beige', 'Velvet', 450000.00, 'An elegant neoclassic sectional sofa with subtle tufting and soft beige velvet. Adds a touch of luxury to the living room.'),
('Table', 'Dining', 'Local Mebel', 'White Round Table', 'Modern', 'White/Gold', 'MDF/Metal', 95000.00, 'Round dining table with a white matte top and a central metal base in gold color.'),
('Table', 'Coffee Table', 'Decor Co', 'Marble Coffee Table', 'Neoclassic', 'White/Gold', 'Marble/Metal', 120000.00, 'A luxurious coffee table featuring a genuine marble top and a gold-finished geometric metal base.'),
('Chair', 'Upholstered Dining', 'Local Mebel', 'Chair with Gold Legs', 'Modern', 'Beige', 'Velour/Metal', 32000.00, 'Soft dining chair with a rounded back, upholstered in light velour. Metal legs in gold color.'),
('Chair', 'Accent Chair', 'Comfort Plus', 'Emerald Green Accent Chair', 'Neoclassic', 'Emerald Green', 'Velvet', 150000.00, 'A stylish emerald green accent chair that perfectly complements neoclassic decors with its rich texture.'),
('Stand', 'Side/End Table', 'Luxury Home', 'Golden Side Table', 'Modern', 'Gold', 'Metal', 25000.00, 'Small side table on a golden metal frame.'),
('Bed', 'King Size', 'Sleep Well', 'Tufted Headboard Bed', 'Neoclassic', 'Cream', 'Velvet/Wood', 550000.00, 'A premium king size bed featuring a tall, cream-colored tufted headboard, perfect for a neoclassic bedroom setup.')
;
"""

def setup_db():
    print("Connecting to PostgreSQL...")
    conn = psycopg2.connect(**DB_PARAMS)
    cursor = conn.cursor()
    
    print("Creating table furniture_catalog...")
    cursor.execute(CREATE_TABLE_SQL)
    
    print("Inserting mock data...")
    cursor.execute(INSERT_DATA_SQL)
    
    conn.commit()
    cursor.close()
    conn.close()
    print("Database setup complete!")

if __name__ == "__main__":
    setup_db()
