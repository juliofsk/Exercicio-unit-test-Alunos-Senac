from unittest.mock import patch

from app.models.item import Item
from app.services.item_service import ItemValidationError

@patch("app.routes.items.item_service")
class TestRotasListagemEBusca:
    def test_get_lista_retorna_json_do_mock(self, mock_svc, client):
        mock_svc.list_items.return_value = [
            Item(id=1, name="Arroz", quantity=2, purchased=False),
            Item(id=2, name="Feijão", quantity=1, purchased=True),
        ]

        resp = client.get("/api/items")
        
        assert resp.status_code == 200
        
        assert resp.get_json() == [
            {"id": 1, "name": "Arroz", "quantity": 2, "purchased": False},
            {"id": 2, "name": "Feijão", "quantity": 1, "purchased": True},
        ]

        mock_svc.list_items.assert_called_once()

    def test_get_por_id_encontrado(self, mock_svc, client):
        mock_svc.get_item.return_value = Item(id=1, name="Arroz", quantity=2, purchased=False)

        resp = client.get("/api/items/1")
        
        assert resp.status_code == 200
        
        assert resp.get_json()["name"] == "Arroz"

        mock_svc.get_item.assert_called_once_with(1)

    def test_get_por_id_nao_encontrado(self, mock_svc, client):
        mock_svc.get_item.return_value = None

        resp = client.get("/api/items/999")
        
        assert resp.status_code == 404
        body = resp.get_json()
        assert body["code"] == "not_found"
