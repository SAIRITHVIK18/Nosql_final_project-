import yaml
import bcrypt

# New admin password
new_password = "admin123"

# Hash the password
hashed = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt()).decode()

# Load config
with open('config.yaml', 'r') as file:
    config = yaml.safe_load(file)

# Update admin password
config['credentials']['usernames']['admin']['password'] = hashed

# Save config
with open('config.yaml', 'w') as file:
    yaml.dump(config, file, default_flow_style=False)

print("Admin password reset successfully!")
print("Username: admin")
print("Password: admin123")
