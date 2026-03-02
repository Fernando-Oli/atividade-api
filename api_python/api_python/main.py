from datetime import datetime
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from sqlalchemy.orm import Session
from database import engine, Base, get_db
import models

# Criando as tabelas no banco de dados
models.Base.metadata.create_all(bind=engine)

app = FastAPI()



class PerfilCreate(BaseModel):
    perfil_nome: str

class PerfilModel(BaseModel):
    id: int
    perfil_nome: str

    class Config:
        from_attributes = True

class UsuarioCreate(BaseModel):
    nome: str
    email: EmailStr
    senha: str
    perfil_nome: str

class UsuarioUpdate(BaseModel):
    nome: str
    email: EmailStr
    senha: str

class UsuarioModel(BaseModel):
    id: int
    nome: str
    email: EmailStr
    created_at: datetime
    updated_at: datetime
    perfil: Optional[PerfilModel] = None

    class Config:
        from_attributes = True

class UsuarioCreateResponse(BaseModel):
    mensagem: str
    user: UsuarioModel

class UsuarioList(BaseModel):
    mensagem: str
    users: List[UsuarioModel]

class UsuarioUpdateResponse(BaseModel):
    mensagem: str
    user: UsuarioModel



@app.post("/api/usuarios", response_model=UsuarioCreateResponse, status_code=201)
def criar_usuario(usuario: UsuarioCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.Usuario).filter(models.Usuario.email == usuario.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email já cadastrado")

    novo_perfil = models.Perfil(perfil_nome=usuario.perfil_nome)
    db.add(novo_perfil)
    db.commit()
    db.refresh(novo_perfil)

    novo_usuario = models.Usuario(
        nome=usuario.nome,
        email=usuario.email,
        senha=usuario.senha,
        id_perfil=novo_perfil.id
    )
    
    db.add(novo_usuario)
    db.commit()
    db.refresh(novo_usuario)

    return {
        "mensagem": "Usuário cadastrado com sucesso",
        "user": novo_usuario
    }



@app.get("/api/usuarios", response_model=UsuarioList)
def listar_usuarios(db: Session = Depends(get_db)):
    usuarios = db.query(models.Usuario).all()

    return {
        "mensagem": "Usuários encontrados com sucesso",
        "users": usuarios
    }


@app.put("/api/usuarios/{id}", response_model=UsuarioUpdateResponse)
def atualizar_usuario(id: int, dados: UsuarioUpdate, db: Session = Depends(get_db)):
    usuario = db.query(models.Usuario).filter(models.Usuario.id == id).first()

    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    usuario.nome = dados.nome
    usuario.email = dados.email
    usuario.senha = dados.senha

    db.commit()
    db.refresh(usuario)

    return {
        "mensagem": "Usuário atualizado com sucesso",
        "user": usuario
    }



@app.delete("/api/usuarios/{id}")
def deletar_usuario(id: int, db: Session = Depends(get_db)):
    usuario = db.query(models.Usuario).filter(models.Usuario.id == id).first()

    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    if usuario.id_perfil:
        perfil = db.query(models.Perfil).filter(models.Perfil.id == usuario.id_perfil).first()
        if perfil:
            db.delete(perfil)
            
    db.delete(usuario)
    db.commit()

    return {"mensagem": "Usuário removido com sucesso"}