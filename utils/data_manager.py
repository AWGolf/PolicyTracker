import json
import os

DATA_DIR = 'data'
USERS_FILE = os.path.join(DATA_DIR, 'users.json')
POLICIES_FILE = os.path.join(DATA_DIR, 'policies.json')
ACKNOWLEDGEMENTS_FILE = os.path.join(DATA_DIR, 'acknowledgements.json')

def _ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def _read_json_file(filepath):
    _ensure_data_dir()
    if not os.path.exists(filepath):
        with open(filepath, 'w') as f:
            json.dump({}, f)
        return {}
    with open(filepath, 'r') as f:
        return json.load(f)

def _write_json_file(filepath, data):
    _ensure_data_dir()
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)

def load_users():
    return _read_json_file(USERS_FILE)

def save_users(users_data):
    _write_json_file(USERS_FILE, users_data)

def load_policies():
    return _read_json_file(POLICIES_FILE)

def save_policies(policies_data):
    _write_json_file(POLICIES_FILE, policies_data)

def load_acknowledgements():
    return _read_json_file(ACKNOWLEDGEMENTS_FILE)

def save_acknowledgements(acknowledgements_data):
    _write_json_file(ACKNOWLEDGEMENTS_FILE, acknowledgements_data)

# Initialize data files with some defaults if they don't exist
def initialize_data():
    _ensure_data_dir()

    if not os.path.exists(USERS_FILE) or os.stat(USERS_FILE).st_size == 0:
        initial_users = {
            'admin': {'password': 'admin_password', 'is_admin': True},
            'john.doe': {'password': 'password123', 'is_admin': False},
            'jane.smith': {'password': 'securepwd', 'is_admin': False}
        }
        save_users(initial_users)

    if not os.path.exists(POLICIES_FILE) or os.stat(POLICIES_FILE).st_size == 0:
        initial_policies = {
            '1': {'id': '1', 'title': 'Data Privacy Policy', 'content': 'This policy outlines our commitment to protecting personal data...'},
            '2': {'id': '2', 'title': 'Responsible AI Usage Guidelines', 'content': 'Guidelines for the ethical and responsible development and deployment of AI systems...'},
            '3': {'id': '3', 'title': 'Information Security Policy', 'content': 'Comprehensive measures to ensure the confidentiality, integrity, and availability of information assets...'}
        }
        save_policies(initial_policies)

    if not os.path.exists(ACKNOWLEDGEMENTS_FILE) or os.stat(ACKNOWLEDGEMENTS_FILE).st_size == 0:
        save_acknowledgements({})

# Run this once to set up initial data
initialize_data()