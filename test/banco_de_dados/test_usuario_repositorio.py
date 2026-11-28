import pytest
from app.banco_de_dados.usuario_repositorio import UsuarioRepositorio


@pytest.fixture
def usuario_repositorio(mock_banco_dados):
    return UsuarioRepositorio(mock_banco_dados)


class TestUsuarioRepositorio:

    @pytest.mark.asyncio
    async def test_buscar_usuario_por_email_senha_retorna_none(self, usuario_repositorio, mock_banco_dados):
        mock_banco_dados.cursor.fetchone.return_value = None

        resultado = await usuario_repositorio.buscar_usuario_por_email_senha(
            "naoexiste@example.com",
            "senha123"
        )

        assert resultado is None
        mock_banco_dados.cursor.execute.assert_called_once_with(
            "SELECT id, nome, email FROM usuarios WHERE email = ? AND senha = ?",
            ("naoexiste@example.com", "senha123")
        )

    @pytest.mark.asyncio
    async def test_buscar_usuario_por_email_senha_sucesso(self, usuario_repositorio, mock_banco_dados):
        mock_banco_dados.cursor.fetchone.return_value = (1, "João Silva", "joao@example.com")

        resultado = await usuario_repositorio.buscar_usuario_por_email_senha(
            "joao@example.com",
            "senha123"
        )

        assert resultado is not None
        assert resultado.id_ == 1
        assert resultado.nome == "João Silva"
        assert resultado.email == "joao@example.com"
        mock_banco_dados.cursor.execute.assert_called_once_with(
            "SELECT id, nome, email FROM usuarios WHERE email = ? AND senha = ?",
            ("joao@example.com", "senha123")
        )

    @pytest.mark.asyncio
    async def test_buscar_usuario_por_email_retorna_none(self, usuario_repositorio, mock_banco_dados):
        mock_banco_dados.cursor.fetchone.return_value = None

        resultado = await usuario_repositorio.buscar_usuario_por_email("naoexiste@example.com")

        assert resultado is None
        mock_banco_dados.cursor.execute.assert_called_once_with(
            "SELECT id, nome, email FROM usuarios WHERE email = ?",
            ("naoexiste@example.com",)
        )

    @pytest.mark.asyncio
    async def test_buscar_usuario_por_email_sucesso(self, usuario_repositorio, mock_banco_dados):
        mock_banco_dados.cursor.fetchone.return_value = (1, "João Silva", "joao@example.com")

        resultado = await usuario_repositorio.buscar_usuario_por_email("joao@example.com")

        assert resultado is not None
        assert resultado.id_ == 1
        assert resultado.nome == "João Silva"
        assert resultado.email == "joao@example.com"
        mock_banco_dados.cursor.execute.assert_called_once_with(
            "SELECT id, nome, email FROM usuarios WHERE email = ?",
            ("joao@example.com",)
        )

    @pytest.mark.asyncio
    async def test_criar_usuario_sucesso(self, usuario_repositorio, mock_banco_dados):
        mock_banco_dados.cursor.lastrowid = 1

        resultado = await usuario_repositorio.criar_usuario(
            "João Silva",
            "joao@example.com",
            "senha123"
        )

        assert resultado.id_ == 1
        assert resultado.nome == "João Silva"
        assert resultado.email == "joao@example.com"
        assert resultado.senha == "senha123"
        mock_banco_dados.cursor.execute.assert_called_once_with(
            "INSERT INTO usuarios (nome, email, senha) VALUES (?,?,?)",
            ("João Silva", "joao@example.com", "senha123")
        )