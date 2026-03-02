import requests
import time

print("Testando API Express (Node.js/Prisma)")
try:
    res = requests.post("http://localhost:3001/api/usuarios", json={
        "nome": "User Node",
        "email": f"node{time.time()}@test.com",
        "senha": "123",
        "perfil_nome": "Admin"
    })
    print("Express POST:", res.status_code, res.json())
    
    res = requests.get("http://localhost:3001/api/usuarios")
    print("Express GET:", res.status_code, len(res.json().get('users', [])) > 0)
except Exception as e:
    print("Express Error:", e)

print("\n--------------------------\n")
print("Testando API FastAPI (Python/SQLAlchemy)")
try:
    res = requests.post("http://localhost:8001/api/usuarios", json={
        "nome": "User Python",
        "email": f"py{time.time()}@test.com",
        "senha": "123",
        "perfil_nome": "Admin"
    })
    print("FastAPI POST:", res.status_code, res.json())
    
    res = requests.get("http://localhost:8001/api/usuarios")
    print("FastAPI GET:", res.status_code, len(res.json().get('users', [])) > 0)
except Exception as e:
    print("FastAPI Error:", e)
