from db import query

print("ACCOUNTS (username, signed up, UTC)")
for row in query("SELECT username, created_at FROM users ORDER BY id"):
    print("  ", *row, sep="  ")
print("\nLOGINS (username, time, UTC)")
for row in query("SELECT username, logged_in_at FROM logins ORDER BY id"):
    print("  ", *row, sep="  ")
