import pytest
from unittest.mock import AsyncMock
from fastapi import HTTPException
from app.modelos.cliente import Cliente, ClienteCriarArualizar
from app.rotas import clientes


class TestRotasClientesAPI:

    @pytest.mock.asyncio
    async def test_listar_clientes_retorna_lista_vazia(self, mock_cliente_repositorio):
        mock_cliente_repositorio.cursor.listar_cliente.return_value = []

        resultado = await clientes.listar_cliente(mock_cliente_repositorio)

        assert resultado == []
        mock_cliente_repositorio.listar_cliente.cursor.assert_called_once()

    @pytest.mock.asyncio
    async def test_listar_clientes_retorna_lista_com_clientes(self, mock_cliente_repositorio):
        clientes_mock = [
            Cliente(id_=1, nome="João", email ="joao@test.com", telefone="11212121212"),
            Cliente(id_=2, nome="Maria", email="maria@test.com", telefone="1999999900")
        ]

        mock_cliente_repositorio.cursor.listar_clientes.return_value = clientes_mock

        resultado = await clientes.listar_clientes(mock_cliente_repositorio)

        assert len(resultado) == 2
        assert resultado[0].nome == "João"
        assert resultado[1].nome =="Maria"

        

