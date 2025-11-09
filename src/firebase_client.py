# src/firebase_client.py
import os
import json, base64
import firebase_admin
from firebase_admin import credentials, firestore
from .config import FIREBASE_CREDENTIALS_PATH, FIREBASE_PROJECT_ID, FIREBASE_CREDENTIALS_BASE64

def initialize_firestore():
    if FIREBASE_CREDENTIALS_BASE64:
        decoded = base64.b64decode(FIREBASE_CREDENTIALS_BASE64).decode("utf-8")
        cred_info = json.loads(decoded)
        cred = credentials.Certificate(cred_info)
    else:
        cred = credentials.Certificate(FIREBASE_CREDENTIALS_PATH)

    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred, {"projectId": FIREBASE_PROJECT_ID})
    return firestore.client()

db = initialize_firestore()
