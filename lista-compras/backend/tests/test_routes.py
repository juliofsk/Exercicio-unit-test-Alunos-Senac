from unittest.mock import patch

from app.models.item import ShoppingItem
from app.services.item_service import ItemValidationError

@patch("app.routes.items.item_service")
class TestRotasListagemEBusca:
    def test_get_lista_retorna_json_do_mock(self, mock_svc, client):
        mock_svc.list_items.return_value = [
            ShoppingItem(id=1, name="Arroz", quantity=2, purchased=False),
            ShoppingItem(id=2, name="Feijão", quantity=1, purchased=True),
        ]

        resp = client.get("/api/items")
        
        assert resp.status_code == 200
        
        assert resp.get_json() == [
            {"id": 1, "name": "Arroz", "quantity": 2, "purchased": False},
            {"id": 2, "name": "Feijão", "quantity": 1, "purchased": True},
        ]

        mock_svc.list_items.assert_called_once()

    def test_get_por_id_encontrado(self, mock_svc, client):
        mock_svc.get_item.return_value = ShoppingItem(id=1, name="Arroz", quantity=2, purchased=False)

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

@patch("app.routes.items.item_service")
class TestRotasCriacao:
    def test_post_criado_201(self, mock_svc, client):
        
        mock_svc.create_item.return_value = ShoppingItem(id=1, name="Arroz", quantity=2, purchased=False)

        resp = client.post("/api/items", json={"name": "Arroz", "quantity": 2})
        
        assert resp.status_code == 201
        data = resp.get_json()
        assert data["id"] == 1
        mock_svc.create_item.assert_called_once()

    def test_post_validacao_400(self, mock_svc, client):
        mock_svc.create_item.side_effect = ItemValidationError("Nome é obrigatório", code="name_required")

        resp = client.post("/api/items", json={"quantity": 2})
        
        assert resp.status_code == 400
        assert resp.get_json()["code"] == "name_required"

@patch("app.routes.items.item_service")
class TestRotasAtualizacao:
    def test_put_atualizado_200(self, mock_svc, client):
        mock_svc.update_item.return_value = ShoppingItem(id=1, name="Arroz", quantity=2, purchased=True)

        resp = client.put("/api/items/1", json={"title": "Arroz", "quantity": 2, "purchased": True})
        
        assert resp.status_code == 200
        assert resp.get_json()["purchased"] == True

    def test_put_nao_encontrado_404(self, mock_svc, client):
        mock_svc.update_item.return_value = None

        resp = client.put("/api/items/1", json={"title": "Arroz", "quantity": 2, "purchased": True})
        
        assert resp.status_code == 404

@patch("app.routes.items.item_service")
class TestRotasExclusao:
    def test_delete_sem_conteudo_204(self, mock_svc, client):
        mock_svc.delete_item.return_value = True
        resp = client.delete("/api/items/1")
        assert resp.status_code == 204
        mock_svc.delete_item.assert_called_once_with(1)

    def test_delete_nao_encontrado_404(self, mock_svc, client):
        mock_svc.delete_item.return_value = False
        resp = client.delete("/api/items/1")        
        assert resp.status_code == 404

def test_rota_post_payloado_invalido_tipo(client):
    with patch("app.routes.items.item_service") as mock_svc:
        mock_svc.create_item.side_effect = ValueError("Payload inválido")
        resp = client.post("/api/items", json={"name": "Arroz", "quantity": "dois"})
        
        assert resp.status_code == 400
        assert resp.get_json()["code"] == "invalid_payload"