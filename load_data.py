import pandas as pd
from opensearchpy import OpenSearch, helpers
import numpy as np


client = OpenSearch(hosts=[{"host": "localhost", "port": 9200}])

# name index
index_name = "wands-products"

mapping = {
    "settings": {
        "index": {
            "knn":True,
            "default_pipeline": "wands-embedding-pipeline"
        },
        "analysis": {
            "filter": {
                "plural_stemmer": {
                    "type": "stemmer",
                    "language": "minimal_english"
                },
                "my_synonyms":{
                    "type": "synonym_graph",
                    "synonyms": [
                        "cutlery, flatware, silverware",
                        "bookshelf, bookcase",
                        "privacy wall, privacy screen, outdoor screen",
                        "infant, baby",
                        "love seat, loveseat",
                    ]
                },
            },
            "analyzer": {
                "my_analyzer": {
                    "type": "custom",
                    "tokenizer": "standard",
                    "filter": ["lowercase", "stop", "plural_stemmer"]
                },
            "my_search_analyzer": {
                "type": "custom",
                "tokenizer": "standard",
                "filter": ["lowercase", "stop", "my_synonyms", "plural_stemmer"]
                }
            }
        }
    },
    "mappings": {
        "properties": {
            "product_name": {"type": "text", "analyzer": "my_analyzer","search_analyzer": "my_search_analyzer"},
            "product_description": {"type": "text", "analyzer": "my_analyzer","search_analyzer": "my_search_analyzer"},
            "product_class": {
                "type": "text",
                "analyzer": "my_analyzer",
                "search_analyzer": "my_search_analyzer",
                "fields": {"keyword": {"type": "keyword"}}
            },
            "category_hierarchy": {
                "type": "text",
                "analyzer": "my_analyzer",
                "fields": {"keyword": {"type": "keyword"}}
            },
            "features_parsed": {"type": "text", "analyzer": "my_analyzer", "search_analyzer": "my_search_analyzer"},
            "rating_count": {"type": "integer"},
            "review_count": {"type": "integer"},
            "average_rating": {"type": "float"},
            "name_class_text": {"type": "text"},
            "name_class_vector": {
            "type": "knn_vector",
            "dimension": 384,
            "method": {"name": "hnsw", "engine": "lucene", "space_type": "cosinesimil"}},
            "name_class_sparse": {"type": "rank_features"},
        }
    }
}

# deletes index if it already exists and creates a new one with the specified mapping
if client.indices.exists(index=index_name):
    client.indices.delete(index=index_name)

client.indices.create(index=index_name, body=mapping)

# read dataset
df = pd.read_csv("WANDS/dataset/product.csv", sep="\t")
# df = df.head(200)

def parse_features(raw_features):
    if pd.isna(raw_features):
        return {}
    pairs = raw_features.split("|")
    features = {}
    for pair in pairs:
        if ":" in pair:
            key, value = pair.split(":", 1)
            key = key.strip()
            value = value.strip()
            if key not in features:
                features[key] = []
            features[key].append(value)
    return features

def clean_features(raw_features):
    features = parse_features(raw_features)
    tokens = []
    for k, values in features.items():
        for v in values:
            v_lower = v.lower().strip()
            # dropping no features
            if v_lower in ("no", "") or v_lower.startswith("no "):
                continue
            elif v_lower == "yes":
                tokens.append(k)
            else:
                tokens.append(f"{k} {v}")
    return tokens

def features_to_text(raw_features):
    tokens = clean_features(raw_features)
    return ", ".join(tokens)

df["features_parsed"] = df["product_features"].apply(features_to_text)

#Fill missing values for text columns with empty string and for numeric columns with None
text_cols = ['product_class', 'category hierarchy', 'product_description', 'features_parsed']
num_cols = ['rating_count', 'average_rating', 'review_count']

df[text_cols] = df[text_cols].fillna("")
df[num_cols] = df[num_cols].where(df[num_cols].notnull(), None)

df['category_hierarchy'] = df['category hierarchy'].apply(
    lambda x: [level.strip() for level in x.split('/')] if x else []
)

def clean_num(value):
    return None if pd.isna(value) else value


def generate_docs():
    for _, row in df.iterrows():
        # creating extra fields (redundant?) # NEED TO FIX
        name_clean = row["product_name"] if pd.notna(row["product_name"]) else ""
        class_clean = row["product_class"] if pd.notna(row["product_class"]) else ""

        yield {
            "_index": "wands-products",
            "_id": row["product_id"],
            "_source": {
                 "product_name": row["product_name"],
                "product_class": row["product_class"],
                "category_hierarchy": row["category hierarchy"],
                "product_description": row["product_description"],
                #"product_features": row["product_features"],
                "features_parsed": row["features_parsed"],
                "rating_count": clean_num(row["rating_count"]),
                "average_rating": clean_num(row["average_rating"]),
                "review_count": clean_num(row["review_count"]),
                "name_class_text": f"{name_clean}. {class_clean}", #REVISIT THIS CHOICE
            },
        }

# helpers.bulk(client, generate_docs())
helpers.bulk(client, generate_docs(), chunk_size=100, request_timeout=300)
print(f"Loaded {len(df)} products")
