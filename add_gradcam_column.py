"""
Ajouter la colonne image_gradcam à la table examens
"""
import psycopg2
from config import settings

try:
    conn = psycopg2.connect(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        dbname=settings.DB_NAME
    )
    cursor = conn.cursor()
    
    # Vérifier si la colonne existe déjà
    cursor.execute("""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name='examens' AND column_name='image_gradcam'
    """)
    
    if cursor.fetchone() is None:
        print("⚙️  Ajout de la colonne image_gradcam...")
        cursor.execute("""
            ALTER TABLE examens 
            ADD COLUMN image_gradcam TEXT
        """)
        conn.commit()
        print("✅ Colonne image_gradcam ajoutée!")
    else:
        print("✅ Colonne image_gradcam existe déjà!")
    
    cursor.close()
    conn.close()
    
except Exception as e:
    print(f"❌ Erreur: {e}")
