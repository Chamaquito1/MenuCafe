"""
Acceso a la base de datos SQLite del proyecto NERO Cafetería.
Se usa sqlite3 puro (sin ORM) para mantener el proyecto simple y sin
dependencias pesadas.
"""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "nero.db"


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    conn = get_db()
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT,
            password_salt TEXT,
            face_hash TEXT,
            granos INTEGER NOT NULL DEFAULT 0,
            avatar_url TEXT,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users (id)
        );

        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            category TEXT NOT NULL,
            image_url TEXT,
            featured INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            total REAL NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users (id)
        );

        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            menu_item_id INTEGER,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            qty INTEGER NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id)
        );
        """
    )
    conn.commit()

    seeded = cur.execute("SELECT COUNT(*) AS c FROM menu_items").fetchone()["c"]
    if seeded == 0:
        seed = [
            (
                "Double Espresso",
                "Una dosis concentrada de nuestra mezcla insignia. Notas de "
                "chocolate oscuro y cereza negra.",
                3.50,
                "espresso",
                "https://lh3.googleusercontent.com/aida-public/AB6AXuA3mnRcp-PWmJhJGwTaR9EIJmL1N5noyQ82ZR9_UDRLSHxcfHry3iVHYxB2S-A2KgDM5OCTr0KjxjuYNbsKDItIXVR1GP332QBZ3T9FFSKgyVkJlgG85bmJbDKQpvabGIwyjGCOKy5KH4Gr2Lx0_QUdLttC1Q0rorwYkapsLAu_ueKdZFqE3C0o3e6Rb5G97x6nL0MNvfRmlvQsyX6_esAw9xJXhQI62tYuF8iL2XVqJYPjVREY3FFE",
                0,
            ),
            (
                "Iced Americano",
                "Doble shot de espresso diluido con agua filtrada sobre hielo.",
                4.00,
                "espresso",
                "https://lh3.googleusercontent.com/aida-public/AB6AXuC1y9ZMZA7AJTqs2BtuE_IOyXFCLgwAitL9TaPXcmEHEtxJEtEJ0ElVi5uKrXIkJ4Gt6TxzvAcVkFN9uiYxY2-ijA0cekqDnpeXQZYAiAAFaFHUT3y7sgeJhG1fcv1k2jqT1u6DfWQdv7NhNQ792VwlGXO0suDM1hWuVqchog7lM0rzUWZUxG8ZOA19h7V1MmCVx2kSm7Z-eN3d3kcu9dU56ncmgJuup46fIlAbV3TZDnboj6H51cs6",
                0,
            ),
            (
                "Flat White",
                "Shots ristretto coronados con espuma de leche microtexturizada.",
                4.50,
                "espresso",
                "https://lh3.googleusercontent.com/aida-public/AB6AXuBl6fOGPYkL5DfbVy_6y486-Vuh-I_6Sh3AA-KFdHmCBVghSESQklwCPue3Xl0MXz-DLLeA60EE9_zgIn9qG4vFyCyomFsGJROcsI2rL3vATgA2C-u9Nzlmw9T7HPSxhekssa0eRWymtc0P7KYKiIF6Fki21QkwKBolCfw0Td75Ko4l6XqQYepO1ZSsjnXy6VDI9QN4Urfrj94mna-ZlzZVX1eho-914azvLK4K6QjZ27pn27dqIiL2",
                0,
            ),
            (
                "Single Origin Pour Over",
                "Etiopía Yirgacheffe. Aroma floral con notas de jazmín, "
                "bergamota y un final cítrico brillante. Preparado a mano.",
                6.00,
                "filter",
                "https://lh3.googleusercontent.com/aida-public/AB6AXuBvzlspT4hVxzgZldheqGUL0BY0SooNl0igNZVHOPrnGZuoejTBUzklJAJ3nPeTSPPkia7igkE0TTDg5axCw5dE4Zeny9UT0S9rymnsnwlbd1jyaW2oq_pnG6BbwZho7uDxYFGQvlPAtjct_JilKcqs0JmzMDz5x62N9tlHBsIYFb_cNtOxLMVMlxFBkQqkaC76ArHp3kdT9znFejHln-AQa3GafvE-Zs5oz1cOUKZfLnphT97iiQ_y",
                1,
            ),
            (
                "Cold Brew Clásico",
                "Extracción en frío de 18 horas. Suave, dulce y con baja acidez.",
                4.20,
                "cold_brew",
                None,
                0,
            ),
            (
                "Nitro Cold Brew",
                "Cold brew infusionado con nitrógeno para una textura cremosa.",
                4.90,
                "cold_brew",
                None,
                0,
            ),
            (
                "Chemex Casa",
                "Filtro de casa, notas brillantes y limpias, ideal para "
                "acompañar la mañana.",
                5.20,
                "filter",
                None,
                0,
            ),
            (
                "Croissant de Almendra",
                "Croissant relleno de crema de almendra, horneado a diario.",
                3.80,
                "pastry",
                None,
                0,
            ),
            (
                "Banana Bread",
                "Pan de plátano casero con nueces tostadas.",
                3.20,
                "pastry",
                None,
                0,
            ),
        ]
        cur.executemany(
            "INSERT INTO menu_items (name, description, price, category, "
            "image_url, featured) VALUES (?, ?, ?, ?, ?, ?)",
            seed,
        )
        conn.commit()

    conn.close()
