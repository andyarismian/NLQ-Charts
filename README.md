# 📊 Vue Python Chat to Chart

Aplikasi chat interaktif berbasis AI yang mengubah pertanyaan natural language menjadi visualisasi data penjualan secara real-time. Dibangun dengan Vue 3, FastAPI, dan Sentence Transformers untuk pemahaman bahasa Indonesia dan Inggris.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11-blue.svg)
![Vue](https://img.shields.io/badge/vue-3.5-green.svg)
![FastAPI](https://img.shields.io/badge/fastapi-latest-teal.svg)

## ✨ Fitur Utama

### 🤖 AI-Powered Chat Interface
- **Natural Language Processing** dengan Sentence Transformers (paraphrase-multilingual-mpnet-base-v2)
- **Bilingual Support**: Bahasa Indonesia & English
- **Voice Input**: Integrasi Speech Recognition API untuk input suara
- **Intent Classification**: 10+ intent types dengan semantic similarity matching

### 📈 Data Visualization
- **Dynamic Charts**: Bar, Line, dan Pie charts dengan Chart.js
- **Mixed Format**: Kombinasi chart + narrative insights
- **RAG-Based Description**: Retrieval Augmented Generation untuk analisis data mendalam
- **Multi-dimensional Grouping**: Support agregasi multi-kolom (buyer+location, product+month, dll)

### 🛡️ Input Validation
- **Gibberish Detection**: Vowel-consonant ratio analysis
- **Keyword Whitelist**: 50+ valid Indonesian/English terms
- **Smart Filtering**: Otomatis filter input yang tidak relevan

### 💬 Conversational UX
- **Humanized Responses**: Tone ramah dengan emoji yang natural
- **Contextual Understanding**: Deteksi entitas (lokasi, pembeli, produk)
- **Indonesian Localization**: Semua response dalam Bahasa Indonesia

## 🏗️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - Async ORM untuk PostgreSQL
- **Sentence Transformers** - LLM untuk intent classification
- **Pandas** - Data manipulation & analysis
- **PyTorch** - ML framework untuk embeddings

### Frontend
- **Vue 3** - Progressive JavaScript framework
- **Vite** - Next generation build tool
- **Chart.js** - Data visualization library
- **Axios** - HTTP client
- **Bootstrap 5** - UI framework

### Database & Deployment
- **PostgreSQL 15** - Relational database
- **Docker Compose** - Container orchestration
- **asyncpg** - Async PostgreSQL driver

## 📋 Prerequisites

- Docker & Docker Compose
- Git
- 4GB+ RAM (untuk ML model)
- Port tersedia: 5173 (frontend), 8000 (backend), 5432 (database)

## 🚀 Quick Start

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/vue_python_chat_to_chart.git
cd vue_python_chat_to_chart
```

### 2. Start dengan Docker Compose
```bash
docker-compose up --build
```

Ini akan:
- Build dan start 3 containers (PostgreSQL, FastAPI, Vue)
- Download ML model (~500MB) pada first run
- Initialize database dengan sample data
- Start aplikasi di http://localhost:5173

### 3. Akses Aplikasi
- **Frontend**: http://localhost:5173
- **API Docs**: http://localhost:8000/docs
- **Database**: postgresql://user:password@localhost:5432/app_db

## 📁 Struktur Proyek

```
vue_python_chat_to_chart/
├── backend/
│   ├── main.py                 # FastAPI application entry point
│   ├── models.py               # SQLAlchemy models
│   ├── database.py             # Database connection & session
│   ├── logic.py                # Business logic & intent handlers
│   ├── llm_classifier.py       # LLM-based intent classification
│   ├── init_db.py              # Database initialization script
│   ├── download_model.py       # ML model downloader
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Backend container config
│   └── models/                 # Cached ML models
│       └── paraphrase-multilingual-mpnet-base-v2/
├── frontend/
│   ├── src/
│   │   ├── App.vue            # Root component
│   │   ├── main.js            # Vue app entry point
│   │   └── components/
│   │       ├── ChatContainer.vue    # Main chat interface
│   │       ├── MessageBubble.vue    # Chat message component
│   │       └── ChartRenderer.vue    # Chart visualization component
│   ├── package.json           # Node dependencies
│   ├── vite.config.js         # Vite configuration
│   ├── Dockerfile             # Frontend container config
│   └── public/                # Static assets
├── docker-compose.yml         # Multi-container orchestration
└── README.md                  # This file
```

## 🎯 Cara Penggunaan

### Contoh Query

#### 1️⃣ **Analisis Penjualan**
```
"deskripsikan data penjualan"
"bagaimana performa penjualan?"
"jelaskan insight penjualan"
```
→ RAG-based analysis dengan statistik, top performers, dan trends

#### 2️⃣ **Top Performers**
```
"siapa pembeli terbanyak?"
"produk apa yang paling laris?"
"tampilkan pembeli teratas"
```
→ Bar chart dengan top 5 buyers atau products

#### 3️⃣ **Lokasi & Geografis**
```
"penjualan per lokasi"
"lokasi paling banyak pembeli"
"daerah mana yang terbanyak?"
```
→ Chart dengan grouping per lokasi (revenue atau buyer count)

#### 4️⃣ **Data Terkelompok**
```
"list pengelompokan per buyer"
"tampilkan data per lokasi"
"kelompokkan berdasarkan buyer dan lokasi"
```
→ Tabel dengan multi-dimensional grouping

#### 5️⃣ **Filter Spesifik**
```
"penjualan di Jakarta"
"pembelian dari Budi"
"revenue bulan ini untuk lokasi Bandung"
```
→ Chart dengan filter otomatis

### 🎤 Voice Input
1. Klik icon microphone di chat input
2. Izinkan browser access microphone
3. Bicara dalam Bahasa Indonesia
4. Sistem akan transcribe dan process query

## 🔧 Development

### Backend Development

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# atau
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Download ML model
python download_model.py

# Run development server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build
```

### Database Management

```bash
# Access PostgreSQL container
docker exec -it postgres-db psql -U user -d app_db

# View tables
\dt

# Query sales data
SELECT * FROM sales LIMIT 10;

# Re-initialize database
docker exec -it fastapi-backend python init_db.py
```

## 🧪 Testing API

### Menggunakan cURL

```bash
# Health check
curl http://localhost:8000/

# Chat endpoint
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "siapa pembeli terbanyak?"}'

# Get all sales
curl http://localhost:8000/sales
```

### Menggunakan FastAPI Docs
Buka http://localhost:8000/docs untuk interactive API documentation

## 🎨 Intent Types

| Intent | Deskripsi | Contoh Query |
|--------|-----------|--------------|
| `greeting` | Sapaan awal | "halo", "hi" |
| `query_sales` | Query penjualan umum | "tampilkan penjualan" |
| `query_location` | Analisis per lokasi | "penjualan per kota" |
| `query_buyer` | Analisis per pembeli | "pembelian dari Budi" |
| `query_top_buyer` | Top buyers ranking | "siapa pembeli terbanyak?" |
| `query_top_product` | Top products ranking | "produk terlaris" |
| `query_description` | RAG-based analysis | "deskripsikan data" |
| `query_list_grouped` | Grouped table view | "list pengelompokan" |
| `query_list` | Simple table view | "tampilkan daftar" |
| `unknown` | Intent tidak dikenali | - |

## 🔒 Environment Variables

### Backend (.env)
```env
DATABASE_URL=postgresql+asyncpg://user:password@db/app_db
MODEL_CACHE_DIR=/app/models
```

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000
```

## 📊 Database Schema

### Sales Table
```sql
CREATE TABLE sales (
    id SERIAL PRIMARY KEY,
    month VARCHAR(20) NOT NULL,
    product VARCHAR(100) NOT NULL,
    revenue DECIMAL(10, 2) NOT NULL,
    location VARCHAR(100) NOT NULL,
    buyer_name VARCHAR(100) NOT NULL
);
```

### Sample Data
```sql
INSERT INTO sales (month, product, revenue, location, buyer_name) VALUES
('January', 'Laptop', 15000.00, 'Jakarta', 'Budi'),
('January', 'Mouse', 500.00, 'Bandung', 'Ani'),
('February', 'Keyboard', 1200.00, 'Surabaya', 'Citra');
```

## 🐛 Troubleshooting

### Port sudah digunakan
```bash
# Stop semua containers
docker-compose down

# Kill process di port 8000
# Windows PowerShell
Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess | Stop-Process -Force
```

### ML Model tidak terdownload
```bash
# Manual download
docker exec -it fastapi-backend python download_model.py
```

### Database connection error
```bash
# Check PostgreSQL status
docker logs postgres-db

# Restart database
docker restart postgres-db
```

### Frontend tidak connect ke backend
- Periksa VITE_API_URL di environment
- Pastikan backend running di port 8000
- Check CORS settings di main.py

## 📈 Performance Tips

1. **First Load**: Download model (~500MB) bisa 5-10 menit
2. **Warm-up**: First request bisa lambat (loading model ke memory)
3. **Caching**: ML model di-cache di Docker volume untuk reuse
4. **Memory**: Backend butuh ~2GB RAM untuk ML model

## 🤝 Contributing

1. Fork repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📝 License

Distributed under the MIT License. See `LICENSE` for more information.

## 👥 Authors

- **Your Name** - Initial work

## 🙏 Acknowledgments

- [Sentence Transformers](https://www.sbert.net/) untuk multilingual embeddings
- [FastAPI](https://fastapi.tiangolo.com/) untuk modern Python API
- [Vue.js](https://vuejs.org/) untuk reactive frontend
- [Chart.js](https://www.chartjs.org/) untuk beautiful charts

## 📞 Support

Untuk pertanyaan atau issue, silakan buka [GitHub Issues](https://github.com/yourusername/vue_python_chat_to_chart/issues)

---

⭐ Star project ini jika membantu!
