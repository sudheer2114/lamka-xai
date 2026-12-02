import asyncio
from services.db_service_sql import sql_db_service

async def test_db():
    print("🧪 Testing SQL Database...")
    
    # 1. Get All
    schemes = await sql_db_service.get_all_schemes()
    print(f"✅ Retrieved {len(schemes)} schemes.")
    
    if len(schemes) > 0:
        s = schemes[0]
        print(f"   Sample: {s['scheme_name']} ({s['state']})")
        print(f"   Benefits (JSON): {s['benefits']}")
        
    # 2. Filter by State (Telangana)
    tg_schemes = await sql_db_service.filter_schemes(state="Telangana")
    print(f"✅ Filtered Telangana: Found {len(tg_schemes)}")
    
    # 3. Filter by Category (Agriculture)
    agri_schemes = await sql_db_service.filter_schemes(category="Agriculture")
    print(f"✅ Filtered Agriculture: Found {len(agri_schemes)}")

if __name__ == "__main__":
    asyncio.run(test_db())
