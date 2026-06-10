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

