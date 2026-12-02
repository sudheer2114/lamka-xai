
import asyncio
import sys
import os

# Create knowledge directory if needed (should already exist)
sys.path.append(os.path.join(os.path.dirname(__file__), "."))

from services.db_service_sql import sql_db_service
from knowledge.schemes_data import get_all_schemes

async def migrate():
    print("🚀 Starting Migration: JSON -> SQL...")
    
    # 1. Initialize Tables
    print("🔹 Initializing Database Tables...")
    await sql_db_service.init_db()
    
    # 2. Get Data
    print("🔹 Loading Schemes from JSON...")
    schemes = get_all_schemes() # Returns list of Pydantic models
    print(f"   Found {len(schemes)} schemes.")
    
    # 3. Insert Data
    print("🔹 Inserting into SQLite...")
    for scheme in schemes:
        # Pydantic v1/v2 compat
        try:
            # Manually map fields to match DB Model
            db_data = {
                "id": scheme.id,
                "scheme_name": getattr(scheme, "name", None) or getattr(scheme, "scheme_name", "Unknown"),
                "description": scheme.description,
                "state": scheme.state,
                "category": scheme.category,
                "target_group": "General", # Default
                "eligibility_criteria": scheme.eligibility, # List[str] -> JSON
                "benefits": scheme.benefits,               # List[str] -> JSON
                "application_process": {
                    "how_to_apply": scheme.how_to_apply,
                    "documents_required": scheme.documents_required
                },
                "official_link": scheme.official_link,
                "tags": []
            }
            
            await sql_db_service.insert_scheme(db_data)
            print(f"   ✅ Inserted: {db_data['scheme_name'][:30]}...")
            
        except Exception as e:
           print(f"   ❌ Failed: {scheme.id} - {e}")
           
    print("\n🎉 Migration Complete! 'schemes.db' is ready.")

if __name__ == "__main__":
    asyncio.run(migrate())
