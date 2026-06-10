import datetime as dt
from pydoc import doc
from typing import List, Dict
import json
import os
import unicodedata
import pypdf
import fitz
import re
import pathlib
from google.cloud import storage
from arxiv._utils import get_data_path

AFFILIATION_KEYWORDS = [
    "university", "institute", "department", "lab", "college", "laboratory", "faculty",
    "université", "università", "universidad", "universidade", "universität",
    "institut", "departamento", "dipartimento", "laboratoire",
    "faculté", "facoltà", "facultad", "faculdade", "centre", "center"
]


def download_arxiv_files(
    blob_paths: List[str],
    bucket_name: str = "arxiv-dataset"
):
    client = storage.Client.create_anonymous_client()
    bucket = client.bucket(bucket_name)
    
    for blob_path in blob_paths:
        blob = bucket.blob(blob_path)
        file_path = pathlib.Path(get_data_path("data"), blob_path)
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        if not os.path.exists(file_path):
            try:
                blob.download_to_filename(file_path)
            except Exception as e:
                print(f"Failed to download {blob_path}: {e}")
