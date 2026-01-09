from sqlalchemy import text
from models import Sales
import asyncio
from datetime import date
import random

async def init_data(db):
    # For development, we might want to clear old data to avoid schema conflicts if we didn't drop tables
    # But usually schema changes require dropping the table first.
    # We will assume the table is clean or compatible.
    
    # Check if data exists
    result = await db.execute(text("SELECT count(*) FROM sales"))
    count = result.scalar()
    
    if count == 0:
        print("Seeding rich data...")
        locations = ["Jakarta", "Surabaya", "Bandung", "Medan", "Bali"]
        products = ["Laptop", "Mouse", "Keyboard", "Monitor", "Headset"]
        buyers = ["Budi", "Siti", "Agus", "Dewi", "Rina", "Joko", "Tono"]
        
        sample_sales = []
        for i in range(50):
            # Randomize data
            loc = random.choice(locations)
            prod = random.choice(products)
            buyer = random.choice(buyers)
            # Random date in 2025
            d = date(2025, random.randint(1, 12), random.randint(1, 28))
            
            # Month string for backward comp or easy charts
            month_str = d.strftime("%b")
            
            revenue = random.randint(10, 100) * 100.0
            units = random.randint(1, 10)
            
            sample_sales.append(Sales(
                month=month_str,
                date=d,
                product=prod,
                revenue=revenue,
                units_sold=units,
                location=loc,
                buyer_name=buyer
            ))

        db.add_all(sample_sales)
        await db.commit()
        print("Data seeded.")
