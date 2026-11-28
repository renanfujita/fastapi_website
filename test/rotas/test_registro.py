import pytest
from unittest.mock import patch
from app.modelos.usuario import Usuario
from app.rotas import registro


class TestRotasRegistro:

    @pytest.mark.asyncio
    async def test_pagina_registro_renderiza_template(self, mock_request):
        with patch("app.rotas.registro.templates.TemplateResponse") as mock_template:
            mock_template.return_value = "HTML Registro"

            resultado = await registro.pagina_registro(mock_request)

            assert resultado == "HTML Registro"
            mock_template.assert_called_once_with(
                request=mock_request,
                name="registro.html",
                context={}
            )

    @pytest.mark.asyncio
    async def test_registrar_usuario_campos_faltantes_retorna_erro(self, mock_usuario_repositorio, mock_request):
        with patch("app.rotas.registro.templates.TemplateResponse") as mock_template:
            mock_template.return_value = "HTML Erro Campos"

            resultado = await registro.registrar_usuario(
                usuario_repositorio=mock_usuario_repositorio,
                request=mock_request,
                nome="",
                email="joao@test.com",
                senha="123",
                confirma_senha="123"
            )

            assert resultado == "HTML Erro Campos"
            mock_usuario_repositorio.buscar_usuario_por_email.assert_not_called()
            mock_template.assert_called_once_with(
                "registro.html",
                {
                    "request": mock_request,
                    "error": "Campos obrigatórios faltantes",
                    "nome": "",
                    "email": "joao@test.com",
                    "senha": "123",
                    "confirma_senha": "123",
                }
            )

    @pytest.mark.asyncio
    async def test_registrar_usuario_email_existente_retorna_erro(self, mock_usuario_repositorio, mock_request):
        usuario_existente = Usuario(id_=1, nome="João", email="joao@test.com")
        mock_usuario_repositorio.buscar_usuario_por_email.return_value = usuario_existente

        with patch("app.rotas.registro.templates.TemplateResponse") as mock_template:
            mock_template.return_value = "HTML Email Duplicado"

            resultado = await registro.registrar_usuario(
                usuario_repositorio=mock_usuario_repositorio,
                request=mock_request,
                nome="João",
                email="joao@test.com",
                senha="123",
                confirma_senha="123"
            )

            assert resultado == "HTML Email Duplicado"
            mock_usuario_repositorio.criar_usuario.assert_not_called()
            mock_template.assert_called_once_with(
                "registro.html",
                {
                    "request": mock_request,
                    "error": "Campos obrigatórios faltantes",
                    "nome": "João",
                    "email": "joao@test.com",
                    "senha": "123",
                    "confirma_senha": "123",
                }
            )

    @pytest.mark.asyncio
    async def test_registrar_usuario_sucesso_redireciona_para_login(self, mock_usuario_repositorio, mock_request):
        mock_usuario_repositorio.buscar_usuario_por_email.return_value = None
        mock_usuario_repositorio.criar_usuario.return_value = Usuario(
            id_=1, nome="João", email="joao@test.com", senha="123"
        )

        resultado = await registro.registrar_usuario(
            usuario_repositorio=mock_usuario_repositorio,
            request=mock_request,
            nome="João",
            email="joao@test.com",
            senha="123",
            confirma_senha="123"
        )

        assert resultado.status_code == 303
        assert resultado.headers["location"] == "/login"
        mock_usuario_repositorio.criar_usuario.assert_called_once_with(
            "João", "joao@test.com", "123"
        )