"""Append user feedback to a Google Sheet through a service account."""

from datetime import datetime, timezone

import gspread
import streamlit as st
from google.oauth2.service_account import Credentials

from src.config import get_secret

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

SPREADSHEET_ID = get_secret(
    "FEEDBACK_SPREADSHEET_ID", "1D1nw3Uk0QJ8aUmpS8oxL86FHzQSAa0xp5-DgZmWA2GQ"
)


def get_sheet():
    if "gcp_service_account" not in st.secrets:
        raise Exception("Google Sheets credentials are not configured.")
    credentials = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]), scopes=SCOPES
    )
    return gspread.authorize(credentials).open_by_key(SPREADSHEET_ID).sheet1


def save_feedback(name, email, feedback, chat_id, chat_log):
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    get_sheet().append_row([timestamp, name, email, feedback, chat_id, chat_log])
