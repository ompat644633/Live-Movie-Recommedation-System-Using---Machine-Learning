"""Dataframe loaders for the recommendation engine."""
import pandas as pd
from utils.db import get_db_connection


def load_movies_df():
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM movies", conn)
    conn.close()
    return df


def load_ratings_df():
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM ratings", conn)
    conn.close()
    return df
