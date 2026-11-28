import pytest
from unittest.mock import patch
from app.modelos.usuario import Usuario
from app.rotas import login


class TestRotasLogin:

    @pytest.mark.asyncio
    async def test_pagina_login_renderiza_template(self, mock_request):
        with patch("app.rotas.login.templates.TemplateResponse") as mock_template:
            mock_template.return_value = "HTML Login"

            resultado = await login.pagina_login(mock_request)

            assert resultado == "HTML Login"
            mock_template.assert_called_once_with(
                request=mock_request,
                name="login.html",
                context={}
            )

    @pytest.mark.asyncio
    async def test_login_sucesso_redireciona_e_define_cookie(self, mock_usuario_repositorio, mock_request):
        usuario_mock = Usuario(id_=1, nome="João", email="joao@test.com")
        mock_usuario_repositorio.buscar_usuario_por_email_senha.return_value = usuario_mock

        resultado = await login.login(
            usuario_repositorio=mock_usuario_repositorio,
            request=mock_request,
            email="joao@test.com",
            senha="123"
        )

        assert resultado.status_code == 303
        assert resultado.headers["location"] == "/"
        assert "session_token=token-senha" in resultado.headers["set-cookie"]
        mock_usuario_repositorio.buscar_usuario_por_email_senha.assert_called_once_with(
            "joao@test.com", "123"
        )

    @pytest.mark.asyncio
    async def test_login_credenciais_invalidas_retorna_erro(self, mock_usuario_repositorio, mock_request):
        mock_usuario_repositorio.buscar_usuario_por_email_senha.return_value = None

        with patch("app.rotas.login.templates.TemplateResponse") as mock_template:
            mock_template.return_value = "HTML Erro Login"

            resultado = await login.login(
                usuario_repositorio=mock_usuario_repositorio,
                request=mock_request,
                email="joao@test.com",
                senha="errada"
            )

            assert resultado == "HTML Erro Login"
            mock_template.assert_called_once_with(
                request=mock_request,
                name="login.html",
                context={
                    "email": "joao@test.com",
                    "senha": "errada",
                    "error": "Credenciais inválidas"
                }
            )

    @pytest.mark.asyncio
    async def test_logout_redireciona_e_remove_cookie(self):
        resultado = await login.logout()

        assert resultado.status_code == 303
        assert resultado.headers["location"] == "/login"
        assert 'session_token=""' in resultado.headers["set-cookie"]