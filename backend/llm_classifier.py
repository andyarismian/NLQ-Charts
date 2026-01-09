from sentence_transformers import SentenceTransformer, util
import torch

class LLMIntentClassifier:
    """
    Advanced Intent Classifier using Sentence Transformers (LLM-based).
    This is much smarter than TF-IDF - it understands semantic meaning.
    """
    def __init__(self):
        # Load Indonesian-optimized model and cache locally
        print("Loading Indonesian LLM model for intent recognition...")
        
        # Set local cache directory (will be persisted in Docker volume)
        cache_dir = "/app/models"
        
        # Use Indonesian-specific model (smaller and better for Indonesian)
        # Alternative: 'indobenchmark/indobert-base-p1' for pure Indonesian
        self.model = SentenceTransformer(
            'sentence-transformers/paraphrase-multilingual-mpnet-base-v2',
            cache_folder=cache_dir
        )
        
        print(f"Model loaded and cached at: {cache_dir}")
        
        # Define MINIMAL intent templates (LLM will generalize from these)
        self.intents = {
            "query_sales": [
                "show me sales data",
                "tampilkan penjualan"
            ],
            "query_buyer": [
                "what did someone buy",
                "pembelian pembeli"
            ],
            "query_location": [
                "sales by location",
                "penjualan per kota",
                "lokasi paling banyak",
                "lokasi dengan penjualan terbanyak",
                "kota mana yang terbanyak",
                "daerah paling laku",
                "wilayah dengan pembeli terbanyak",
                "lokasi paling ramai"
            ],
            "query_top_buyer": [
                "top buyers",
                "siapa pembeli terbanyak",
                "siapa pembeli paling banyak",
                "ranking pembeli",
                "siapa buyer tertinggi",
                "pelanggan VIP",
                "customer terbaik",
                "who bought the most"
            ],
            "query_top_product": [
                "produk terlaris",
                "produk paling laku",
                "produk apa yang laris",
                "top selling products",
                "best selling products",
                "produk terjual terbanyak",
                "ranking produk",
                "produk populer"
            ],
            "query_description": [
                "describe the data",
                "deskripsikan data",
                "jelaskan data penjualan",
                "explain sales",
                "analysis of sales",
                "insight penjualan",
                "bagaimana performa",
                "give me insights",
                "summarize the data",
                "ringkasan data"
            ],
            "query_list_grouped": [
                "show grouped data",
                "tampilkan pengelompokan",
                "list pengelompokan",
                "rangkuman data",
                "aggregasi data",
                "data per buyer",
                "data per lokasi",
                "summary by location",
                "kelompokkan data"
            ],
            "query_list": [
                "show me a table",
                "tampilkan daftar",
                "show list",
                "list data"
            ],
            "greeting": [
                "hello",
                "halo"
            ]
        }
        
        # Encode all templates
        self.intent_embeddings = {}
        for intent, examples in self.intents.items():
            embeddings = self.model.encode(examples, convert_to_tensor=True)
            self.intent_embeddings[intent] = embeddings
    
    def predict(self, text):
        """
        Predict intent using semantic similarity (LLM-based).
        This works even if the user phrase is completely different from training examples.
        """
        # Encode user input
        query_embedding = self.model.encode(text, convert_to_tensor=True)
        
        # Compare with all intents
        best_intent = None
        best_score = -1
        
        for intent, embeddings in self.intent_embeddings.items():
            # Calculate cosine similarity with all examples of this intent
            similarities = util.cos_sim(query_embedding, embeddings)
            max_similarity = torch.max(similarities).item()
            
            if max_similarity > best_score:
                best_score = max_similarity
                best_intent = intent
        
        # Threshold for confidence (raised to be more strict)
        if best_score < 0.45:
            return "unknown"
        
        return best_intent
