const express = require("express");
const cors = require("cors");
const prisma = require("./database");

const app = express();
app.use(cors());
app.use(express.json());

app.post("/api/usuarios", async (req, res) => {
  try {
    const { nome, email, senha, perfil_nome } = req.body;

    if (!nome || !email || !senha || !perfil_nome) {
      return res
        .status(400)
        .json({ erro: "Nome, email, senha e perfil_nome são obrigatórios." });
    }

    const existingUser = await prisma.usuario.findUnique({
      where: { email },
    });

    if (existingUser) {
      return res.status(400).json({ erro: "Email já cadastrado." });
    }

    const newUser = await prisma.usuario.create({
      data: {
        nome,
        email,
        senha,
        perfil: {
          create: {
            perfil_nome,
          },
        },
      },
      include: {
        perfil: true,
      },
    });

    return res.status(201).json({
      mensagem: "Usuário cadastrado com sucesso",
      user: newUser,
    });
  } catch (error) {
    return res.status(500).json({ erro: error.message });
  }
});

app.get("/api/usuarios", async (req, res) => {
  try {
    const users = await prisma.usuario.findMany({
      include: {
        perfil: true,
      },
    });

    return res.json({
      mensagem: "Usuários encontrados com sucesso",
      users,
    });
  } catch (error) {
    return res.status(500).json({ erro: error.message });
  }
});

app.put("/api/usuarios/:id", async (req, res) => {
  try {
    const { id } = req.params;
    const { nome, email, senha } = req.body;

    const updatedUser = await prisma.usuario.update({
      where: { id: Number(id) },
      data: { nome, email, senha },
      include: { perfil: true },
    });

    return res.json({
      mensagem: "Usuário atualizado com sucesso",
      user: updatedUser,
    });
  } catch (error) {
    if (error.code === "P2025") {
      return res.status(404).json({ mensagem: "Usuário não encontrado" });
    }
    return res.status(500).json({ erro: error.message });
  }
});

app.delete("/api/usuarios/:id", async (req, res) => {
  try {
    const { id } = req.params;

    const user = await prisma.usuario.findUnique({ where: { id: Number(id) } });

    if (!user) {
      return res.status(404).json({ mensagem: "Usuário não encontrado" });
    }

    if (user.id_perfil) {
      await prisma.perfil.delete({ where: { id: user.id_perfil } });
    }

    await prisma.usuario.delete({
      where: { id: Number(id) },
    });

    return res.json({
      mensagem: "Usuário removido com sucesso",
    });
  } catch (error) {
    return res.status(500).json({ erro: error.message });
  }
});

app.listen(3001, () => {
  console.log("Servidor Express ORM rodando na porta 3001");
});
