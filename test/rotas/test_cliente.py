import pytest
from unittest.mock import MagicMock, patch
from fastapi import HTTPException, Request
from app.modelos.clientes import Cliente, ClienteCriarAtualizar
from app.rotas import clientes


class TestRotasClientesAPI:

    @pytest.mark.asyncio
    async def test_listar_clientes_retorna_lista_vazia(self, mock_cliente_repositorio):
        mock_cliente_repositorio.listar_clientes.return_value = []

        resultado = await clientes.listar_clientes(mock_cliente_repositorio)

        assert resultado == []
        mock_cliente_repositorio.listar_clientes.assert_called_once()

    @pytest.mark.asyncio
    async def test_listar_clientes_retorna_lista_com_clientes(self, mock_cliente_repositorio):
        clientes_mock = [
            Cliente(id_=1, nome="João", email="joao@test.com", telefone="11212121212"),
            Cliente(id_=2, nome="Maria", email="maria@test.com", telefone="11999999900")
        ]
        mock_cliente_repositorio.listar_clientes.return_value = clientes_mock

        resultado = await clientes.listar_clientes(mock_cliente_repositorio)

        assert len(resultado) == 2
        assert resultado[0].nome == "João"
        assert resultado[1].nome == "Maria"
        mock_cliente_repositorio.listar_clientes.assert_called_once()

    @pytest.mark.asyncio
    async def test_obter_cliente_existente(self, mock_cliente_repositorio):
        cliente_mock = Cliente(id_=1, nome="João", email="joao@test.com", telefone="11212121212")
        mock_cliente_repositorio.obter_cliente.return_value = cliente_mock

        resultado = await clientes.obter_cliente(mock_cliente_repositorio, 1)

        assert resultado.id_ == 1
        assert resultado.nome == "João"
        mock_cliente_repositorio.obter_cliente.assert_called_once_with(1)

    @pytest.mark.asyncio
    async def test_obter_cliente_inexistente_lanca_404(self, mock_cliente_repositorio):
        mock_cliente_repositorio.obter_cliente.return_value = None

        with pytest.raises(HTTPException) as exc_info:
            await clientes.obter_cliente(mock_cliente_repositorio, 999)

        assert exc_info.value.status_code == 404
        assert exc_info.value.detail == "Cliente não encontrado!"

    @pytest.mark.asyncio
    async def test_criar_cliente_sucesso(self, mock_cliente_repositorio):
        dados_entrada = ClienteCriarAtualizar(
            nome="João",
            email="joao@test.com",
            telefone="11212121212"
        )
        cliente_criado = Cliente(id_=1, nome="João", email="joao@test.com", telefone="11212121212")
        mock_cliente_repositorio.criar_cliente.return_value = cliente_criado

        resultado = await clientes.criar_cliente(mock_cliente_repositorio, dados_entrada)

        assert resultado.id_ == 1
        assert resultado.nome == "João"
        mock_cliente_repositorio.criar_cliente.assert_called_once_with(dados_entrada)

    @pytest.mark.asyncio
    async def test_atualizar_cliente_existente(self, mock_cliente_repositorio):
        dados_atualizacao = ClienteCriarAtualizar(
            nome="João Atualizado",
            email="joao@test.com",
            telefone="11212121212"
        )
        cliente_atualizado = Cliente(
            id_=1,
            nome="João Atualizado",
            email="joao@test.com",
            telefone="11212121212"
        )
        mock_cliente_repositorio.atualizar_cliente.return_value = cliente_atualizado

        resultado = await clientes.atualizar_cliente(mock_cliente_repositorio, 1, dados_atualizacao)

        assert resultado.id_ == 1
        assert resultado.nome == "João Atualizado"
        mock_cliente_repositorio.atualizar_cliente.assert_called_once_with(1, dados_atualizacao)

    @pytest.mark.asyncio
    async def test_atualizar_cliente_inexistente_lanca_404(self, mock_cliente_repositorio):
        dados_atualizacao = ClienteCriarAtualizar(
            nome="João Atualizado",
            email="joao@test.com",
            telefone="11212121212"
        )
        mock_cliente_repositorio.atualizar_cliente.return_value = None

        with pytest.raises(HTTPException) as exc_info:
            await clientes.atualizar_cliente(mock_cliente_repositorio, 999, dados_atualizacao)

        assert exc_info.value.status_code == 404
        assert exc_info.value.detail == "Cliente não encontrado!"

    @pytest.mark.asyncio
    async def test_deletar_cliente_existente(self, mock_cliente_repositorio):
        mock_cliente_repositorio.deletar_cliente.return_value = True

        resultado = await clientes.deletar_cliente(mock_cliente_repositorio, 1)

        assert resultado is None
        mock_cliente_repositorio.deletar_cliente.assert_called_once_with(1)

    @pytest.mark.asyncio
    async def test_deletar_cliente_inexistente_lanca_404(self, mock_cliente_repositorio):
        mock_cliente_repositorio.deletar_cliente.return_value = False

        with pytest.raises(HTTPException) as exc_info:
            await clientes.deletar_cliente(mock_cliente_repositorio, 999)

        assert exc_info.value.status_code == 404
        assert exc_info.value.detail == "Cliente não encontrado!"


class TestRotasClientesFront:

    @pytest.mark.asyncio
    async def test_pagina_listar_clientes(self, mock_cliente_repositorio):
        mock_request = MagicMock(spec=Request)
        clientes_mock = [
            Cliente(id_=1, nome="João", email="joao@test.com", telefone="11212121212")
        ]
        mock_cliente_repositorio.listar_clientes.return_value = clientes_mock

        with patch("app.rotas.clientes.templates.TemplateResponse") as mock_template:
            mock_template.return_value = "HTML Lista"
            resultado = await clientes.pagina_listar_clientes(mock_request, mock_cliente_repositorio)

            assert resultado == "HTML Lista"
            mock_template.assert_called_once_with(
                request=mock_request,
                name="clientes.html",
                context={"clientes": clientes_mock, "titulo": "Lista de Clientes"}
            )

    @pytest.mark.asyncio
    async def test_pagina_criar_cliente(self):
        mock_request = MagicMock(spec=Request)

        with patch("app.rotas.clientes.templates.TemplateResponse") as mock_template:
            mock_template.return_value = "HTML Novo Cliente"
            resultado = await clientes.pagina_criar_cliente(mock_request)

            assert resultado == "HTML Novo Cliente"
            mock_template.assert_called_once_with(
                request=mock_request,
                name="clientes-form.html",
                context={"cliente": None, "titulo": "Novo Cliente"}
            )

    @pytest.mark.asyncio
    async def test_pagina_editar_cliente_existente(self, mock_cliente_repositorio):
        mock_request = MagicMock(spec=Request)
        cliente_mock = Cliente(id_=1, nome="João", email="joao@test.com", telefone="11212121212")
        mock_cliente_repositorio.obter_cliente.return_value = cliente_mock

        with patch("app.rotas.clientes.templates.TemplateResponse") as mock_template:
            mock_template.return_value = "HTML Editar Cliente"
            resultado = await clientes.pagina_editar_cliente(mock_request, 1, mock_cliente_repositorio)

            assert resultado == "HTML Editar Cliente"
            mock_template.assert_called_once_with(
                request=mock_request,
                name="clientes-form.html",
                context={"cliente": cliente_mock, "titulo": "Editar Cliente"}
            )

    @pytest.mark.asyncio
    async def test_pagina_editar_cliente_inexistente_lanca_404(self, mock_cliente_repositorio):
        mock_request = MagicMock(spec=Request)
        mock_cliente_repositorio.obter_cliente.return_value = None

        with pytest.raises(HTTPException) as exc_info:
            await clientes.pagina_editar_cliente(mock_request, 999, mock_cliente_repositorio)

        assert exc_info.value.status_code == 404
        assert exc_info.value.detail == "Cliente não encontrado!"