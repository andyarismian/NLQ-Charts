from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from models import Sales
import pandas as pd
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# --- AI / INTENT ENGINE (LLM-BASED) ---
from llm_classifier import LLMIntentClassifier

# Initialize global LLM classifier (loads once at startup)
classifier = LLMIntentClassifier()

def is_gibberish(text: str) -> bool:
    """Detect if input is gibberish/random text"""
    text = text.strip().lower()
    
    # Check minimum length
    if len(text) < 2:
        return True
    
    # Check if it's just repeated characters
    if len(set(text.replace(" ", ""))) <= 2:
        return True
    
    # Check vowel-consonant ratio (gibberish usually has very few vowels)
    vowels = "aeiouäöü"
    text_alpha = ''.join(c for c in text if c.isalpha())
    if len(text_alpha) > 0:
        vowel_count = sum(1 for c in text_alpha if c in vowels)
        vowel_ratio = vowel_count / len(text_alpha)
        # Normal text has 30-50% vowels, gibberish usually <20%
        if vowel_ratio < 0.15 and len(text_alpha) > 5:
            return True
    
    # Check for common valid words (whitelist approach)
    valid_keywords = [
        # English
        "show", "list", "data", "sales", "buyer", "product", "location", "top", "chart",
        "revenue", "by", "in", "from", "to", "what", "which", "who", "how", "many",
        "group", "summary", "aggregate", "table", "report", "analysis", "pie", "bar",
        "line", "hello", "hi", "help", "thank", "thanks",
        # Indonesian
        "tampilkan", "data", "penjualan", "pembeli", "produk", "lokasi", "teratas",
        "grafik", "pendapatan", "di", "dari", "ke", "apa", "mana", "siapa", "berapa",
        "kelompok", "rangkuman", "agregat", "tabel", "laporan", "analisis", "halo",
        "tolong", "bantuan", "terima", "kasih", "laris", "terjual", "terbanyak",
        "pengelompokan", "daftar", "per", "dan", "atau"
    ]
    
    # Split into words and check if at least one valid keyword exists
    words = text.split()
    has_valid_word = any(
        any(keyword in word for keyword in valid_keywords)
        for word in words
    )
    
    # If no valid keywords and text is longer than 4 chars, likely gibberish
    if not has_valid_word and len(text_alpha) > 4:
        return True
    
    return False

async def process_chat_message(message: str, db: AsyncSession):
    # Pre-validation: Check for gibberish input
    if is_gibberish(message):
        return {
            "type": "text",
            "content": "Waduh, saya tidak mengerti maksudnya. 😅 Coba tanyakan sesuatu tentang penjualan Anda? Misalnya 'Siapa pembeli terbanyak?' atau 'Tampilkan performa produk'. Saya siap membantu!"
        }
    
    # Force list intent if explicit keywords present (override classifier)
    message_lower = message.lower()
    
    # Detect if user wants grouped/aggregated data
    is_grouped = any(keyword in message_lower for keyword in [
        "kelompok", "pengelompokan", "group", "grouping", 
        "rangkuman", "summary", "aggregat", "aggregate",
        "per lokasi", "per buyer", "per pembeli", "per produk"
    ])
    
    if any(keyword in message_lower for keyword in ["list", "daftar", "table", "tabel"]):
        intent = "query_list_grouped" if is_grouped else "query_list"
    else:
        intent = classifier.predict(message)
    
    print(f"Detected Intent: {intent} for message: '{message}' | Grouped: {is_grouped}")
    
    # Extract Entities (Dynamic from DB)
    location = await extract_location(message, db)
    buyer = await extract_buyer(message, db)
    chart_type = extract_chart_type(message)
    
    # Detect grouping dimension
    group_by = detect_group_by(message_lower)
    
    if intent == "greeting":
        return {
            "type": "text",
            "content": "Halo! 👋 Saya di sini untuk membantu Anda memahami data penjualan. Anda bisa menanyakan tentang produk, lokasi, pembeli, atau tren. Misalnya, coba tanya 'Produk apa yang paling laris?' atau 'Tampilkan penjualan per lokasi'. Ada yang bisa saya bantu?"
        }
        
    elif intent in ["query_sales", "query_location", "query_buyer"]:
        return await generate_sales_chart(db, intent, location, buyer, chart_type, message_lower)
    
    elif intent == "query_top_buyer":
        return await generate_top_buyer_chart(db, chart_type)
    
    elif intent == "query_top_product":
        return await generate_top_product_chart(db, chart_type)
    
    elif intent == "query_description":
        return await generate_data_description(db, location, buyer)
    
    elif intent == "query_list_grouped":
        return await generate_grouped_table(db, group_by, location, buyer)
    
    elif intent == "query_list":
        return await generate_table_response(db, location, buyer)
    
    elif intent == "unknown":
        return {
            "type": "text",
            "content": "Hmm, saya kurang paham apa yang Anda cari. 🤔 Bisa diulang dengan cara lain? Saya bisa bantu hal seperti 'Tampilkan pembeli teratas', 'Produk apa yang laris?', atau 'Berikan ringkasan penjualan'. Tanya saja dengan santai!"
        }
        
    else:
        return {
            "type": "text",
            "content": "Maaf, saya kurang menangkap maksudnya. 😅 Coba tanyakan tentang tren penjualan, performa terbaik, atau insight data. Saya siap membantu!"
        }

async def extract_location(text, db: AsyncSession):
    """Dynamically extract location from database"""
    # Get all unique locations from database
    result = await db.execute(select(Sales.location).distinct())
    locations = [loc.lower() for loc in result.scalars().all() if loc]
    
    text_lower = text.lower()
    for loc in locations:
        if loc in text_lower:
            return loc.capitalize()
    return None

async def extract_buyer(text, db: AsyncSession):
    """Dynamically extract buyer from database"""
    # Get all unique buyers from database
    result = await db.execute(select(Sales.buyer_name).distinct())
    buyers = [buyer.lower() for buyer in result.scalars().all() if buyer]
    
    text_lower = text.lower()
    for b in buyers:
        if b in text_lower:
            return b.capitalize()
    return None

def extract_chart_type(text):
    """Extract desired chart type from user input"""
    text_lower = text.lower()
    if "pie" in text_lower:
        return "pie"
    elif "doughnut" in text_lower or "donut" in text_lower:
        return "doughnut"
    elif "line" in text_lower or "garis" in text_lower:
        return "line"
    elif "bar" in text_lower or "batang" in text_lower:
        return "bar"
    return None  # Will use default logic

def detect_group_by(text_lower):
    """Detect what dimensions user wants to group by (supports multi-dimensional grouping)"""
    dimensions = []
    
    # Check for each possible dimension
    if any(keyword in text_lower for keyword in ["lokasi", "location", "kota", "city", "per lokasi"]):
        dimensions.append("location")
    
    if any(keyword in text_lower for keyword in ["buyer", "pembeli", "customer", "pelanggan", "per buyer", "per pembeli"]):
        dimensions.append("buyer")
    
    if any(keyword in text_lower for keyword in ["produk", "product", "barang", "item", "per produk"]):
        dimensions.append("product")
    
    if any(keyword in text_lower for keyword in ["bulan", "month", "per bulan", "monthly"]):
        dimensions.append("month")
    
    # Check for "and" connectors to ensure it's multi-group request
    has_connector = any(word in text_lower for word in ["dan", "and", "&", "plus", "serta"])
    
    # If multiple dimensions detected and has connector, return all
    if len(dimensions) > 1 and has_connector:
        return dimensions  # Return list for multi-group
    
    # If only one dimension or no connector, return single dimension
    if len(dimensions) == 1:
        return dimensions[0]
    elif len(dimensions) > 1:
        # Multiple keywords but no connector - prioritize first match
        return dimensions[0]
    
    # Default: auto-detect from context
    if "user" in text_lower or "pengguna" in text_lower:
        return "buyer"
    
    return "buyer"  # Default to buyer grouping

async def generate_sales_chart(db: AsyncSession, intent, location_filter=None, buyer_filter=None, chart_type=None, query_text=None):
    # Base Query
    query = select(Sales)
    
    # Apply Filters
    filters_applied = []
    if location_filter:
        query = query.where(Sales.location == location_filter)
        filters_applied.append(f"Location: {location_filter}")
    if buyer_filter:
        query = query.where(Sales.buyer_name == buyer_filter)
        filters_applied.append(f"Buyer: {buyer_filter}")
        
    result = await db.execute(query)
    sales_data = result.scalars().all()
    
    if not sales_data:
        return {
            "type": "text",
            "content": f"Hmm, saya tidak menemukan data untuk itu. 🔍 " + (f"Mungkin coba filter yang berbeda? (Saat ini: {', '.join(filters_applied)})" if filters_applied else "Database sepertinya kosong. Coba tambahkan data penjualan dulu!")
        }

    df = pd.DataFrame([{
        "month": s.month, 
        "product": s.product, 
        "revenue": s.revenue,
        "location": s.location,
        "buyer": s.buyer_name
    } for s in sales_data])
    
    # Dynamic Aggregation
    chart_title = "Revenue Overview"
    group_col = "month" # Default
    metric_type = "revenue"  # Default metric
    
    # Detect if user asking about buyers/customers in location context
    asking_about_buyers = False
    if query_text:
        buyer_keywords = ["pembeli", "buyer", "customer", "pelanggan", "konsumen"]
        asking_about_buyers = any(keyword in query_text for keyword in buyer_keywords)
    
    if intent == "query_location" and not location_filter:
        group_col = "location"
        if asking_about_buyers:
            # Count unique buyers per location
            metric_type = "buyer_count"
            chart_title = "Jumlah Pembeli per Lokasi"
        else:
            chart_title = "Revenue by Location"
    elif intent == "query_buyer" and not buyer_filter:
        group_col = "buyer"
        chart_title = "Revenue by Buyer"
    elif location_filter:
        chart_title = f"Revenue in {location_filter}"
    
    # Aggregation based on metric type
    if metric_type == "buyer_count":
        # Count unique buyers per location
        grouped = df.groupby(group_col)["buyer"].nunique().reset_index()
        grouped.columns = [group_col, "count"]
        data_values = grouped["count"].tolist()
    else:
        # Sum revenue (default)
        grouped = df.groupby(group_col)["revenue"].sum().reset_index()
        data_values = grouped["revenue"].tolist()
    
    labels = grouped[group_col].tolist()
    
    # Determine chart type (user preference or smart default)
    if chart_type:
        final_chart_type = chart_type
    else:
        # Smart defaults based on context
        final_chart_type = "bar" if group_col != "month" else "line"
    
    return {
        "type": "mixed",
        "chartType": final_chart_type,
        "content": f"Ini yang saya temukan! 📊 **{chart_title}**" + (f" (difilter berdasarkan {', '.join(filters_applied)})" if filters_applied else ". Mari saya jelaskan:"),
        "data": {
            "labels": labels,
            "datasets": [{
                "label": "Jumlah Pembeli" if metric_type == "buyer_count" else "Revenue",
                "backgroundColor": ["#42b983", "#35495e", "#ff6b6b", "#5c6bc0"], # Multi-color for bars
                "data": data_values
            }]
        },
        "options": {
            "responsive": True,
            "plugins": {
                "legend": {"position": "top"},
                "title": {"display": True, "text": chart_title}
            }
        }
    }

async def generate_top_buyer_chart(db: AsyncSession, chart_type=None):
    """Generate chart showing top buyers by number of orders (from highest)"""
    # Query all sales
    result = await db.execute(select(Sales))
    sales_data = result.scalars().all()
    
    if not sales_data:
        return {
            "type": "text",
            "content": "Sepertinya saya belum punya data pembeli. 📊 Tambahkan beberapa record penjualan dan saya akan tunjukkan siapa pelanggan terbaik Anda!"
        }
    
    # Create DataFrame
    df = pd.DataFrame([{
        "buyer": s.buyer_name,
        "revenue": s.revenue
    } for s in sales_data])
    
    # Count orders per buyer and calculate total revenue
    buyer_stats = df.groupby("buyer").agg({
        "buyer": "count",  # Count number of orders
        "revenue": "sum"   # Sum total revenue
    }).rename(columns={"buyer": "order_count"})
    
    # Sort by order count (highest first)
    buyer_stats = buyer_stats.sort_values("order_count", ascending=False)
    
    labels = buyer_stats.index.tolist()
    order_counts = buyer_stats["order_count"].tolist()
    revenues = buyer_stats["revenue"].tolist()
    
    # Determine chart type
    final_chart_type = chart_type if chart_type else "bar"
    
    return {
        "type": "mixed",
        "chartType": final_chart_type,
        "content": f"Pertanyaan bagus! 🌟 Berikut adalah **Pembeli Teratas** Anda berdasarkan volume pesanan. Ini adalah pelanggan VIP Anda!",
        "data": {
            "labels": labels,
            "datasets": [{
                "label": "Number of Orders",
                "backgroundColor": ["#42b983", "#35495e", "#ff6b6b", "#5c6bc0", "#ffc107"],
                "data": order_counts
            }]
        },
        "options": {
            "responsive": True,
            "plugins": {
                "legend": {"position": "top"},
                "title": {"display": True, "text": "Top Buyers by Number of Orders"}
            }
        }
    }

async def generate_top_product_chart(db: AsyncSession, chart_type=None):
    """Generate chart showing top products by sales volume and revenue"""
    # Query all sales
    result = await db.execute(select(Sales))
    sales_data = result.scalars().all()
    
    if not sales_data:
        return {
            "type": "text",
            "content": "Saya belum punya data produk untuk dianalisis. 🛍️ Setelah ada penjualan, saya akan beritahu produk mana yang paling laris!"
        }
    
    # Create DataFrame
    df = pd.DataFrame([{
        "product": s.product,
        "revenue": s.revenue
    } for s in sales_data])
    
    # Count orders per product and calculate total revenue
    product_stats = df.groupby("product").agg({
        "product": "count",  # Count number of sales
        "revenue": "sum"   # Sum total revenue
    }).rename(columns={"product": "sales_count"})
    
    # Sort by sales count (highest first)
    product_stats = product_stats.sort_values("sales_count", ascending=False)
    
    labels = product_stats.index.tolist()
    sales_counts = product_stats["sales_count"].tolist()
    revenues = product_stats["revenue"].tolist()
    
    # Determine chart type
    final_chart_type = chart_type if chart_type else "bar"
    
    return {
        "type": "mixed",
        "chartType": final_chart_type,
        "content": f"Mari saya tunjukkan bintang-bintang Anda! ⭐ Berikut **Produk Terlaris** Anda - ini yang paling laku:",
        "data": {
            "labels": labels,
            "datasets": [{
                "label": "Number of Sales",
                "backgroundColor": ["#42b983", "#35495e", "#ff6b6b", "#5c6bc0", "#ffc107", "#00bcd4"],
                "data": sales_counts
            }]
        },
        "options": {
            "responsive": True,
            "plugins": {
                "legend": {"position": "top"},
                "title": {"display": True, "text": "Top Selling Products by Sales Volume"}
            }
        }
    }

async def generate_data_description(db: AsyncSession, location_filter=None, buyer_filter=None):
    """Generate RAG-based narrative description of sales data"""
    # Query all sales data
    query = select(Sales)
    
    filters_applied = []
    if location_filter:
        query = query.where(Sales.location == location_filter)
        filters_applied.append(f"Location: {location_filter}")
    if buyer_filter:
        query = query.where(Sales.buyer_name == buyer_filter)
        filters_applied.append(f"Buyer: {buyer_filter}")
    
    result = await db.execute(query)
    sales_data = result.scalars().all()
    
    if not sales_data:
        return {
            "type": "text",
            "content": f"Saya belum punya cukup data untuk dianalisis saat ini. 📈 " + (f"(Filter diterapkan: {', '.join(filters_applied)})" if filters_applied else "Coba tambahkan data penjualan dulu!")
        }
    
    # Convert to DataFrame for analysis
    df = pd.DataFrame([{
        "buyer": s.buyer_name,
        "location": s.location,
        "product": s.product,
        "revenue": s.revenue,
        "month": s.month,
        "date": s.date
    } for s in sales_data])
    
    # === RETRIEVE & ANALYZE DATA (RAG Retrieval Phase) ===
    
    # Overall statistics
    total_revenue = df["revenue"].sum()
    total_transactions = len(df)
    avg_transaction = df["revenue"].mean()
    
    # Top performers
    top_buyer = df.groupby("buyer")["revenue"].sum().idxmax()
    top_buyer_revenue = df.groupby("buyer")["revenue"].sum().max()
    
    top_location = df.groupby("location")["revenue"].sum().idxmax()
    top_location_revenue = df.groupby("location")["revenue"].sum().max()
    
    top_product = df.groupby("product")["revenue"].sum().idxmax()
    top_product_revenue = df.groupby("product")["revenue"].sum().max()
    top_product_sales = df[df["product"] == top_product].shape[0]
    
    # Diversity metrics
    unique_buyers = df["buyer"].nunique()
    unique_locations = df["location"].nunique()
    unique_products = df["product"].nunique()
    
    # Monthly trend (if available)
    monthly_revenue = df.groupby("month")["revenue"].sum().to_dict()
    months_sorted = sorted(monthly_revenue.keys())
    
    trend = "stable"
    if len(months_sorted) >= 2:
        first_month_rev = monthly_revenue[months_sorted[0]]
        last_month_rev = monthly_revenue[months_sorted[-1]]
        change_pct = ((last_month_rev - first_month_rev) / first_month_rev) * 100
        
        if change_pct > 10:
            trend = f"berkembang (meningkat {change_pct:.1f}%)"
        elif change_pct < -10:
            trend = f"menurun (turun {abs(change_pct):.1f}%)"
        else:
            trend = f"stabil (perubahan {change_pct:.1f}%)"
    
    # Product performance distribution
    product_performance = df.groupby("product").agg({
        "revenue": "sum",
        "product": "count"
    }).rename(columns={"product": "sales_count"})
    product_performance = product_performance.sort_values("revenue", ascending=False)
    
    # === GENERATE NARRATIVE (RAG Generation Phase) ===
    
    description = f"""📊 **Analisis Data Penjualan**
    
**Performa Keseluruhan:**
- Total Pendapatan: **${total_revenue:,.2f}**
- Total Transaksi: **{total_transactions}**
- Nilai Rata-rata Transaksi: **${avg_transaction:,.2f}**
- Tren: **{trend}**

**Performa Terbaik:**
- **Pembeli Terbaik:** {top_buyer} dengan total pendapatan ${top_buyer_revenue:,.2f}
- **Lokasi Terbaik:** {top_location} menghasilkan ${top_location_revenue:,.2f}
- **Produk Terbaik:** {top_product} dengan {top_product_sales} penjualan dan pendapatan ${top_product_revenue:,.2f}

**Diversifikasi Pasar:**
- Pembeli Aktif: **{unique_buyers}**
- Lokasi Beroperasi: **{unique_locations}**
- Produk Terjual: **{unique_products}**

**Rincian Performa Produk:**
"""
    
    # Add top 3 products detail
    for idx, (product, row) in enumerate(product_performance.head(3).iterrows(), 1):
        revenue_pct = (row["revenue"] / total_revenue) * 100
        description += f"{idx}. **{product}**: {int(row['sales_count'])} penjualan, ${row['revenue']:,.2f} ({revenue_pct:.1f}% dari total)\n"
    
    # Add monthly breakdown if available
    if len(months_sorted) > 1:
        description += f"\n**Tren Pendapatan Bulanan:**\n"
        for month in months_sorted:
            revenue = monthly_revenue[month]
            pct = (revenue / total_revenue) * 100
            description += f"- {month}: ${revenue:,.2f} ({pct:.1f}%)\n"
    
    # Add insights
    description += f"\n**Insight Kunci:**\n"
    
    # Insight 1: Concentration analysis
    top_3_revenue = product_performance.head(3)["revenue"].sum()
    concentration_pct = (top_3_revenue / total_revenue) * 100
    if concentration_pct > 70:
        description += f"- Konsentrasi tinggi: 3 produk teratas menyumbang {concentration_pct:.1f}% dari pendapatan\n"
    else:
        description += f"- Portofolio terdiversifikasi: 3 produk teratas menyumbang {concentration_pct:.1f}% dari pendapatan\n"
    
    # Insight 2: Buyer behavior
    avg_orders_per_buyer = total_transactions / unique_buyers
    if avg_orders_per_buyer > 2:
        description += f"- Loyalitas pelanggan kuat: rata-rata {avg_orders_per_buyer:.1f} transaksi per pembeli\n"
    else:
        description += f"- Tingkat repeat rendah: rata-rata {avg_orders_per_buyer:.1f} transaksi per pembeli\n"
    
    # Insight 3: Geographic spread
    location_rev = df.groupby("location")["revenue"].sum()
    location_concentration = (location_rev.max() / location_rev.sum()) * 100
    if location_concentration > 60:
        description += f"- Konsentrasi geografis: {top_location} mendominasi dengan {location_concentration:.1f}% dari pendapatan\n"
    else:
        description += f"- Distribusi geografis seimbang di {unique_locations} lokasi\n"
    
    if filters_applied:
        description = f"**Difilter berdasarkan:** {', '.join(filters_applied)}\n\n" + description
    
    # Prepare chart data for visual representation
    chart_labels = product_performance.head(5).index.tolist()
    chart_data = product_performance.head(5)["revenue"].tolist()
    
    return {
        "type": "mixed",
        "chartType": "bar",
        "content": description,
        "data": {
            "labels": chart_labels,
            "datasets": [{
                "label": "Pendapatan per Produk",
                "backgroundColor": ["#42b983", "#35495e", "#ff6b6b", "#5c6bc0", "#ffc107"],
                "data": chart_data
            }]
        },
        "options": {
            "responsive": True,
            "plugins": {
                "legend": {"position": "top"},
                "title": {"display": True, "text": "5 Produk Teratas berdasarkan Pendapatan"}
            }
        }
    }

async def generate_table_response(db: AsyncSession, location_filter=None, buyer_filter=None):
    """Generate a table response showing buyer details by location (RAW DATA - NOT GROUPED)"""
    query = select(Sales)
    
    filters_applied = []
    if location_filter:
        query = query.where(Sales.location == location_filter)
        filters_applied.append(f"Location: {location_filter}")
    if buyer_filter:
        query = query.where(Sales.buyer_name == buyer_filter)
        filters_applied.append(f"Buyer: {buyer_filter}")
    
    result = await db.execute(query)
    sales_data = result.scalars().all()
    
    if not sales_data:
        return {
            "type": "text",
            "content": f"No data found matching filters: {', '.join(filters_applied)}" if filters_applied else "No data found."
        }
    
    # Convert to list of dicts for table
    table_data = []
    for s in sales_data:
        table_data.append({
            "Buyer": s.buyer_name,
            "Location": s.location,
            "Product": s.product,
            "Revenue": f"${s.revenue:,.2f}",
            "Date": s.date.strftime("%Y-%m-%d") if s.date else "N/A"
        })
    
    # Get unique buyers per location for summary
    df = pd.DataFrame([{
        "location": s.location,
        "buyer": s.buyer_name
    } for s in sales_data])
    
    summary = df.groupby("location")["buyer"].nunique().reset_index()
    summary_text = ", ".join([f"{row['location']}: {row['buyer']} buyers" for _, row in summary.iterrows()])
    
    return {
        "type": "table",
        "content": f"Ini yang saya temukan! 📋 {summary_text}. Lihat detailnya di bawah:",
        "tableData": table_data,
        "columns": ["Buyer", "Location", "Product", "Revenue", "Date"]
    }

async def generate_grouped_table(db: AsyncSession, group_by="buyer", location_filter=None, buyer_filter=None):
    """Generate a GROUPED/AGGREGATED table showing statistics by dimension(s) - supports multi-dimensional grouping"""
    query = select(Sales)
    
    filters_applied = []
    if location_filter:
        query = query.where(Sales.location == location_filter)
        filters_applied.append(f"Location: {location_filter}")
    if buyer_filter:
        query = query.where(Sales.buyer_name == buyer_filter)
        filters_applied.append(f"Buyer: {buyer_filter}")
    
    result = await db.execute(query)
    sales_data = result.scalars().all()
    
    if not sales_data:
        return {
            "type": "text",
            "content": f"No data found matching filters: {', '.join(filters_applied)}" if filters_applied else "No data found."
        }
    
    # Convert to DataFrame for easy grouping
    df = pd.DataFrame([{
        "buyer": s.buyer_name,
        "location": s.location,
        "product": s.product,
        "revenue": s.revenue,
        "month": s.month
    } for s in sales_data])
    
    # Group data based on detected dimension(s)
    table_data = []
    columns = []
    content_text = ""
    
    # Check if multi-dimensional grouping
    is_multi_group = isinstance(group_by, list) and len(group_by) > 1
    
    if is_multi_group:
        # MULTI-DIMENSIONAL GROUPING
        group_cols = []
        dimension_names = []
        
        for dim in group_by:
            if dim == "buyer":
                group_cols.append("buyer")
                dimension_names.append("Buyer")
            elif dim == "location":
                group_cols.append("location")
                dimension_names.append("Location")
            elif dim == "product":
                group_cols.append("product")
                dimension_names.append("Product")
            elif dim == "month":
                group_cols.append("month")
                dimension_names.append("Month")
        
        # Perform multi-dimensional grouping
        grouped = df.groupby(group_cols).agg({
            "revenue": ["sum", "count"]
        }).reset_index()
        
        # Flatten column names
        grouped.columns = group_cols + ["Total Revenue", "Order Count"]
        
        # Build table data
        for _, row in grouped.iterrows():
            row_data = {}
            for i, col in enumerate(group_cols):
                row_data[dimension_names[i]] = row[col]
            row_data["Total Revenue"] = f"${row['Total Revenue']:,.2f}"
            row_data["Order Count"] = int(row["Order Count"])
            table_data.append(row_data)
        
        columns = dimension_names + ["Total Revenue", "Order Count"]
        dimension_str = " & ".join(dimension_names)
        content_text = f"**Pengelompokan Multi-Dimensi: {dimension_str}** - Total: {len(grouped)} kombinasi"
    
    elif group_by == "buyer":
        grouped = df.groupby("buyer").agg({
            "location": lambda x: ", ".join(sorted(set(x))),  # Unique locations
            "revenue": ["sum", "count"],
            "product": lambda x: ", ".join(sorted(set(x)))  # Unique products
        }).reset_index()
        
        grouped.columns = ["Buyer", "Locations", "Total Revenue", "Order Count", "Products"]
        
        for _, row in grouped.iterrows():
            table_data.append({
                "Buyer": row["Buyer"],
                "Locations": row["Locations"],
                "Total Revenue": f"${row['Total Revenue']:,.2f}",
                "Order Count": int(row["Order Count"]),
                "Products": row["Products"]
            })
        
        columns = ["Buyer", "Locations", "Total Revenue", "Order Count", "Products"]
        content_text = f"**Pengelompokan Data berdasarkan Buyer** - Total: {len(grouped)} buyers"
        
    elif group_by == "location":
        grouped = df.groupby("location").agg({
            "buyer": lambda x: len(set(x)),  # Unique buyer count
            "revenue": "sum",
            "product": lambda x: ", ".join(sorted(set(x)))
        }).reset_index()
        
        grouped.columns = ["Location", "Buyer Count", "Total Revenue", "Products"]
        
        for _, row in grouped.iterrows():
            table_data.append({
                "Location": row["Location"],
                "Buyer Count": int(row["Buyer Count"]),
                "Total Revenue": f"${row['Total Revenue']:,.2f}",
                "Products": row["Products"]
            })
        
        columns = ["Location", "Buyer Count", "Total Revenue", "Products"]
        content_text = f"**Pengelompokan Data berdasarkan Lokasi** - Total: {len(grouped)} locations"
        
    elif group_by == "product":
        grouped = df.groupby("product").agg({
            "buyer": lambda x: len(set(x)),
            "location": lambda x: ", ".join(sorted(set(x))),
            "revenue": ["sum", "count"]
        }).reset_index()
        
        grouped.columns = ["Product", "Buyer Count", "Locations", "Total Revenue", "Order Count"]
        
        for _, row in grouped.iterrows():
            table_data.append({
                "Product": row["Product"],
                "Buyer Count": int(row["Buyer Count"]),
                "Locations": row["Locations"],
                "Total Revenue": f"${row['Total Revenue']:,.2f}",
                "Order Count": int(row["Order Count"])
            })
        
        columns = ["Product", "Buyer Count", "Locations", "Total Revenue", "Order Count"]
        content_text = f"**Pengelompokan Data berdasarkan Produk** - Total: {len(grouped)} products"
    
    elif group_by == "month":
        grouped = df.groupby("month").agg({
            "buyer": lambda x: len(set(x)),
            "revenue": "sum",
            "location": lambda x: len(set(x))
        }).reset_index()
        
        grouped.columns = ["Month", "Buyer Count", "Total Revenue", "Location Count"]
        
        for _, row in grouped.iterrows():
            table_data.append({
                "Month": row["Month"],
                "Buyer Count": int(row["Buyer Count"]),
                "Total Revenue": f"${row['Total Revenue']:,.2f}",
                "Location Count": int(row["Location Count"])
            })
        
        columns = ["Month", "Buyer Count", "Total Revenue", "Location Count"]
        content_text = f"**Pengelompokan Data berdasarkan Bulan** - Total: {len(grouped)} months"
    
    if filters_applied:
        content_text += f" (Filter: {', '.join(filters_applied)})"
    
    return {
        "type": "table",
        "content": content_text,
        "tableData": table_data,
        "columns": columns
    }
