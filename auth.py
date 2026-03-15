import ldap3

# Toggle this to switch between local and LDAP
USE_LOCAL_AUTH = True

# Local user database for testing/demo purposes
local_users = {
    "admin": {"password": "adminpass", "role": "Admin"},
    "trainer": {"password": "trainerpass", "role": "Trainer"},
    "trainee": {"password": "traineepass", "role": "Trainee"}
}

def authenticate_user(username, password, users_db):
    if USE_LOCAL_AUTH:
        user = users_db.getByQuery({"username": username})
        return user and user[0]["password"] == password
    else:
        try:
            server = ldap3.Server('ldap://your-ldap-server')
            conn = ldap3.Connection(server, user=f'uid={username},ou=users,dc=example,dc=com', password=password, auto_bind=True)
            return conn.bound
        except Exception as e:
            print(f"LDAP authentication failed: {e}")
            return False

def get_role(username, users_db):
    if USE_LOCAL_AUTH:
        user = users_db.getByQuery({"username": username})
        return user[0]["role"] if user else "Trainee"
    else:
        # TODO: Implement LDAP role lookup if needed
        return "Trainee"
