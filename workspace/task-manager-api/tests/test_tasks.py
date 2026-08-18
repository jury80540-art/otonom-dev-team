"""tests/test_tasks.py — task-manager-api icin pytest test paketi.

docs/architecture.md icindeki "endpointler" ve "validasyon_kurallari"
alanlari esas alinarak yazilmistir. Gercek API yalnizca 4 endpoint sunar:

    POST   /tasks
    GET    /tasks
    POST   /tasks/{task_id}/complete
    DELETE /tasks/{task_id}

Ayri bir "GET /tasks/{id}" veya "PATCH /tasks/{id}" endpoint'i YOKTUR
(bkz. architecture.md - Tasarim kararlari #2, requirements.md - Kapsam
Disi #3). Bu nedenle "get" adimi mutlu yol testlerinde GET /tasks
(liste) uzerinden dogrulanir; 404/patch senaryolari da yalnizca
gercekten var olan complete/delete endpoint'lerine uygulanir.
"""

import uuid

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.store import store

# Hata govdelerinde asla gorunmemesi gereken, stack trace/ic detay sizintisina
# isaret eden metin parcalari.
STACK_TRACE_MARKERS = (
    "Traceback (most recent call last)",
    'File "',
    "  line ",
    "Exception:",
    "raise ",
)

WEIRD_IDS = [
    "1' OR '1'='1",
    "<script>alert(1)</script>",
    "../../etc/passwd",
    "0",
    "-1",
    "null",
    "undefined",
    "NaN",
    "id-with-dashes---",
    "id_with_underscores",
    "cok-uzun-id-" + "a" * 2000,
    "id;DROP TABLE tasks;",
    "😀🔥🚀",
    "12345",
]


@pytest.fixture(autouse=True)
def _reset_store():
    """Her testten once/sonra in-memory store'u temizler (test izolasyonu)."""
    store._tasks.clear()
    yield
    store._tasks.clear()


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client


def _assert_no_stack_trace_leak(response):
    body_text = response.text
    for marker in STACK_TRACE_MARKERS:
        assert marker not in body_text, (
            f"Hata govdesinde stack trace/ic detay sizintisi bulundu: "
            f"{marker!r} -- govde: {body_text!r}"
        )


def _create(client, title="Varsayilan gorev"):
    resp = client.post("/tasks", json={"title": title})
    assert resp.status_code == 201, resp.text
    return resp.json()


# ---------------------------------------------------------------------------
# 1. Mutlu yol: create -> list -> complete -> list -> delete -> list
# ---------------------------------------------------------------------------


class TestHappyPathFullCycle:
    def test_create_returns_201_with_id_title_completed_false(self, client):
        resp = client.post("/tasks", json={"title": "Ekmek al"})

        assert resp.status_code == 201
        body = resp.json()
        assert body["title"] == "Ekmek al"
        assert body["completed"] is False
        assert isinstance(body["id"], str) and body["id"]

    def test_list_after_create_contains_task(self, client):
        task = _create(client, "Sutu al")

        list_resp = client.get("/tasks")

        assert list_resp.status_code == 200
        ids = [t["id"] for t in list_resp.json()]
        assert task["id"] in ids

    def test_complete_marks_task_completed_true(self, client):
        task = _create(client, "Odev yap")

        resp = client.post(f"/tasks/{task['id']}/complete")

        assert resp.status_code == 200
        body = resp.json()
        assert body["completed"] is True
        assert body["id"] == task["id"]

    def test_list_after_complete_reflects_completed_true(self, client):
        task = _create(client, "Kitap oku")
        client.post(f"/tasks/{task['id']}/complete")

        listed = {t["id"]: t for t in client.get("/tasks").json()}

        assert listed[task["id"]]["completed"] is True

    def test_delete_returns_204_and_task_disappears_from_list(self, client):
        task = _create(client, "Copu cikar")

        delete_resp = client.delete(f"/tasks/{task['id']}")

        assert delete_resp.status_code == 204
        assert delete_resp.content == b""
        remaining_ids = [t["id"] for t in client.get("/tasks").json()]
        assert task["id"] not in remaining_ids

    def test_full_cycle_end_to_end(self, client):
        # create
        created = _create(client, "Tam dongu gorevi")
        task_id = created["id"]
        assert created["completed"] is False

        # get (bu API'de tekil get yok -> listede varligiyla dogrulanir)
        assert task_id in [t["id"] for t in client.get("/tasks").json()]

        # complete
        complete_resp = client.post(f"/tasks/{task_id}/complete")
        assert complete_resp.status_code == 200
        assert complete_resp.json()["completed"] is True

        # delete
        delete_resp = client.delete(f"/tasks/{task_id}")
        assert delete_resp.status_code == 204

        # tekrar get/list -> artik yok
        assert task_id not in [t["id"] for t in client.get("/tasks").json()]

    def test_list_empty_when_no_tasks(self, client):
        resp = client.get("/tasks")

        assert resp.status_code == 200
        assert resp.json() == []

    def test_multiple_tasks_have_unique_ids_and_are_independent(self, client):
        task_a = _create(client, "Gorev A")
        task_b = _create(client, "Gorev B")

        assert task_a["id"] != task_b["id"]

        client.post(f"/tasks/{task_a['id']}/complete")
        listed = {t["id"]: t for t in client.get("/tasks").json()}

        assert listed[task_a["id"]]["completed"] is True
        assert listed[task_b["id"]]["completed"] is False


# ---------------------------------------------------------------------------
# 2. 404 durumlari (yalnizca gercekten id ile calisan complete/delete icin;
#    bu API'de GET /tasks/{id} veya PATCH /tasks/{id} yok)
# ---------------------------------------------------------------------------


class TestNotFoundScenarios:
    def test_complete_nonexistent_id_returns_404(self, client):
        fake_id = str(uuid.uuid4())

        resp = client.post(f"/tasks/{fake_id}/complete")

        assert resp.status_code == 404
        assert fake_id in resp.json()["detail"]
        _assert_no_stack_trace_leak(resp)

    def test_delete_nonexistent_id_returns_404(self, client):
        fake_id = str(uuid.uuid4())

        resp = client.delete(f"/tasks/{fake_id}")

        assert resp.status_code == 404
        assert fake_id in resp.json()["detail"]
        _assert_no_stack_trace_leak(resp)

    def test_complete_404_detail_matches_expected_template(self, client):
        fake_id = "olmayan-id-123"

        resp = client.post(f"/tasks/{fake_id}/complete")

        assert resp.status_code == 404
        assert resp.json()["detail"] == f"Görev bulunamadı: {fake_id}"

    def test_delete_404_detail_matches_expected_template(self, client):
        fake_id = "olmayan-id-456"

        resp = client.delete(f"/tasks/{fake_id}")

        assert resp.status_code == 404
        assert resp.json()["detail"] == f"Görev bulunamadı: {fake_id}"

    def test_404_after_task_already_deleted(self, client):
        task = _create(client, "Silinecek gorev")
        client.delete(f"/tasks/{task['id']}")

        resp = client.post(f"/tasks/{task['id']}/complete")

        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# 3. Validasyon hatalari
# ---------------------------------------------------------------------------


class TestValidationErrors:
    def test_empty_title_returns_422(self, client):
        resp = client.post("/tasks", json={"title": ""})

        assert resp.status_code == 422
        _assert_no_stack_trace_leak(resp)

    def test_whitespace_only_title_returns_422(self, client):
        resp = client.post("/tasks", json={"title": "   \t\n  "})

        assert resp.status_code == 422

    def test_title_too_long_returns_422(self, client):
        resp = client.post("/tasks", json={"title": "a" * 501})

        assert resp.status_code == 422

    def test_title_exactly_500_chars_is_accepted(self, client):
        resp = client.post("/tasks", json={"title": "a" * 500})

        assert resp.status_code == 201
        assert len(resp.json()["title"]) == 500

    def test_title_501_chars_after_strip_is_rejected(self, client):
        # Baştaki/sondaki boşluklar strip edildikten sonra 501 karakter kalır.
        resp = client.post("/tasks", json={"title": " " + "a" * 501 + " "})

        assert resp.status_code == 422

    def test_title_stripped_in_response(self, client):
        resp = client.post("/tasks", json={"title": "  Ekmek al  "})

        assert resp.status_code == 201
        assert resp.json()["title"] == "Ekmek al"

    def test_missing_title_field_returns_422(self, client):
        resp = client.post("/tasks", json={})

        assert resp.status_code == 422
        _assert_no_stack_trace_leak(resp)

    def test_title_wrong_type_int_returns_422(self, client):
        resp = client.post("/tasks", json={"title": 123})

        assert resp.status_code == 422

    def test_title_wrong_type_null_returns_422(self, client):
        resp = client.post("/tasks", json={"title": None})

        assert resp.status_code == 422

    def test_title_wrong_type_list_returns_422(self, client):
        resp = client.post("/tasks", json={"title": ["Ekmek al"]})

        assert resp.status_code == 422

    def test_malformed_json_body_returns_422_not_500(self, client):
        resp = client.post(
            "/tasks",
            content=b'{"title": "eksik parantez"',
            headers={"Content-Type": "application/json"},
        )

        assert resp.status_code == 422
        _assert_no_stack_trace_leak(resp)

    def test_non_json_body_returns_422_not_500(self, client):
        resp = client.post(
            "/tasks",
            content=b"title=Form+Denemesi",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )

        assert resp.status_code == 422
        assert resp.status_code != 500

    def test_unknown_extra_field_is_ignored_not_500(self, client):
        resp = client.post(
            "/tasks",
            json={"title": "Bilinmeyen alanli gorev", "oncelik": "yuksek"},
        )

        assert resp.status_code == 201
        body = resp.json()
        assert set(body.keys()) == {"id", "title", "completed"}

    def test_client_cannot_override_id_via_request_body(self, client):
        resp = client.post(
            "/tasks", json={"title": "Sahte id denemesi", "id": "saldirgan-id"}
        )

        assert resp.status_code == 201
        assert resp.json()["id"] != "saldirgan-id"

    def test_client_cannot_override_completed_via_request_body(self, client):
        resp = client.post(
            "/tasks",
            json={"title": "Sahte completed denemesi", "completed": True},
        )

        assert resp.status_code == 201
        assert resp.json()["completed"] is False


# ---------------------------------------------------------------------------
# 4. Sinir durumlari
# ---------------------------------------------------------------------------


class TestBoundaryConditions:
    def test_completing_already_completed_task_is_idempotent(self, client):
        task = _create(client, "Tekrar tamamla")

        first = client.post(f"/tasks/{task['id']}/complete")
        second = client.post(f"/tasks/{task['id']}/complete")

        assert first.status_code == 200
        assert second.status_code == 200
        assert second.json()["completed"] is True
        assert second.json()["id"] == task["id"]

    def test_completing_twice_keeps_single_entry_in_list(self, client):
        task = _create(client, "Tekrar tamamla liste")
        client.post(f"/tasks/{task['id']}/complete")
        client.post(f"/tasks/{task['id']}/complete")

        ids = [t["id"] for t in client.get("/tasks").json()]

        assert ids.count(task["id"]) == 1

    def test_deleting_already_deleted_task_returns_404(self, client):
        task = _create(client, "Tekrar sil")

        first = client.delete(f"/tasks/{task['id']}")
        second = client.delete(f"/tasks/{task['id']}")

        assert first.status_code == 204
        assert second.status_code == 404
        _assert_no_stack_trace_leak(second)


# ---------------------------------------------------------------------------
# 5. Guvenlik / dayaniklilik
# ---------------------------------------------------------------------------


class TestSecurityAndRobustness:
    @pytest.mark.parametrize("weird_id", WEIRD_IDS)
    def test_complete_with_weird_id_returns_404_not_500(self, client, weird_id):
        resp = client.post(f"/tasks/{weird_id}/complete")

        assert resp.status_code == 404, (
            f"weird_id={weird_id!r} icin beklenen 404 degil: "
            f"{resp.status_code} - {resp.text!r}"
        )
        _assert_no_stack_trace_leak(resp)

    @pytest.mark.parametrize("weird_id", WEIRD_IDS)
    def test_delete_with_weird_id_returns_404_not_500(self, client, weird_id):
        resp = client.delete(f"/tasks/{weird_id}")

        assert resp.status_code == 404, (
            f"weird_id={weird_id!r} icin beklenen 404 degil: "
            f"{resp.status_code} - {resp.text!r}"
        )
        _assert_no_stack_trace_leak(resp)

    def test_422_error_body_has_no_stack_trace(self, client):
        resp = client.post("/tasks", json={"title": ""})

        _assert_no_stack_trace_leak(resp)

    def test_404_error_body_has_no_stack_trace(self, client):
        resp = client.post(f"/tasks/{uuid.uuid4()}/complete")

        _assert_no_stack_trace_leak(resp)

    def test_title_with_script_tag_is_stored_verbatim_not_executed(self, client):
        payload_title = "<script>alert('xss')</script>"

        resp = client.post("/tasks", json={"title": payload_title})

        assert resp.status_code == 201
        assert resp.json()["title"] == payload_title

    def test_server_survives_many_rapid_requests(self, client):
        # Sunucunun ardisik istekler altinda cokmedigini, her isteğe hatasiz
        # (2xx/4xx) yanit verdigini dogrular.
        for i in range(20):
            resp = client.post("/tasks", json={"title": f"Yuk testi {i}"})
            assert resp.status_code == 201

        resp = client.get("/tasks")
        assert resp.status_code == 200
        assert len(resp.json()) == 20
