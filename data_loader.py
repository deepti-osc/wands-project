import pandas as pd


def load_queries():
    """WANDS queries."""
    return pd.read_csv("WANDS/dataset/query.csv", sep="\t")


def load_products():
    """WANDS products."""
    return pd.read_csv("WANDS/dataset/product.csv", sep="\t")


def load_labels():
    """Original WANDS human labels."""
    return pd.read_csv("WANDS/dataset/label.csv", sep="\t")


def load_labels_updated():
    """Labels after adding LLM-as-judge judgments."""
    return pd.read_csv("labels_updated_v3.csv")


def load_datasets():
    """All four datasets"""
    return load_queries(), load_products(), load_labels(), load_labels_updated()