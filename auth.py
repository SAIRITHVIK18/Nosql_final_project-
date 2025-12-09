import streamlit as st
import yaml
from yaml.loader import SafeLoader
import streamlit_authenticator as stauth
import bcrypt

def load_config():
    """Load authentication config"""
    with open('config.yaml') as file:
        config = yaml.load(file, Loader=SafeLoader)
    return config

def save_config(config):
    """Save authentication config"""
    with open('config.yaml', 'w') as file:
        yaml.dump(config, file, default_flow_style=False)

def hash_password(password):
    """Hash password using bcrypt"""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def init_authenticator():
    """Initialize authenticator"""
    config = load_config()
    
    authenticator = stauth.Authenticate(
        config['credentials'],
        config['cookie']['name'],
        config['cookie']['key'],
        config['cookie']['expiry_days']
    )
    
    # Save config callback for registration
    if 'config' not in st.session_state:
        st.session_state['config'] = config
    
    return authenticator, config

def get_user_role(username, config):
    """Get user role"""
    if username == 'admin':
        return 'admin'
    # Check if user has a role defined in config
    try:
        user_data = config['credentials']['usernames'].get(username, {})
        role = user_data.get('role', 'user')
        return role
    except:
        return 'user'
