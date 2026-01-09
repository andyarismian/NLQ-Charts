#!/usr/bin/env python3
"""
Pre-download LLM model during Docker build.
This ensures the model is cached and ready to use on first startup.
"""
from sentence_transformers import SentenceTransformer
import os

# Set cache directory
cache_dir = "/app/models"
os.makedirs(cache_dir, exist_ok=True)

model_name = 'sentence-transformers/paraphrase-multilingual-mpnet-base-v2'
model_path = os.path.join(cache_dir, model_name.replace('/', '_'))

# Check if model already exists
if os.path.exists(model_path) and os.listdir(model_path):
    print(f"✓ Model already exists at: {model_path}")
    print("Skipping download. Model is ready to use!")
else:
    print("Pre-downloading LLM model for faster startup...")
    print(f"Cache directory: {cache_dir}")
    print(f"Downloading model: {model_name}")
    
    model = SentenceTransformer(model_name, cache_folder=cache_dir)
    
    print("✓ Model downloaded and cached successfully!")
    print(f"Model size: ~420MB")
    print("This model will be loaded instantly on next startup.")
