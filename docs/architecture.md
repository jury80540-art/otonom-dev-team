# Mimari Tasarım — Görev Yönetimi REST API'si

**Proje:** task-manager-api
**Girdi:** `docs/requirements.md` (Product Owner)
**Hazırlayan:** Sistem Mimarı
**Tarih:** 2026-08-18

## Teknik kısıtlar (verilen, değiştirilemez)

- Python 3.11 + FastAPI, Pydantic v2 (`pydantic==2.9.2`) modelleri.
- Depolama: in-memory (process içi `dict`), kalıcı veritabanı yok.
- Bağımlılıklar sabit (`workspace/task-manager-api/requirements.txt`): fastapi, uvicorn, pydantic, pytest, httpx, ruff. Yeni bağımlılık eklenmeyecek.
- Uygulama `uvicorn app.main:app --host 0.0.0.0 --port 8000` ile, Docker container içinde çalıştırılır (bkz. `docker/Dockerfile`, `docker-compose.yml`). Tek process, tek worker — eşzamanlı yazım için kilitleme (lock) gerekmez.
- Kimlik doğrulama yok, tek kullanıcılı. Sayfalama/filtreleme/sıralama/arama yok. Görev güncelleme (title değiştirme), geri alma (undo complete), geri yükleme (undo delete) kapsam dışı — bu mimaride bilerek YOK.

## Tasarım kararları

1. **Görev kimliği (id): `str`, `uuid.uuid4()` ile üretilir.** Sıra numarası (auto-increment int) yerine UUID seçildi çünkü in-memory store'da silme sonrası id çakışmasını/yeniden kullanımını önler ve ek bir sayaç/lock gerektirmez.
2. **"Tamamlama" ayrı bir eylem endpoint'i olarak modellenmiştir:** `POST /tasks/{task_id}/complete`. Genel bir `PATCH /tasks/{id}` (görev güncelleme) endpoint'i EKLENMEMİŞTİR çünkü gereksinim belgesi görev güncellemeyi açıkça kapsam dışı bırakmıştır (bkz. `requirements.md` → Kapsam Dışı #3). Tek yapılabilen değişiklik, tamamlanma durumunu `true` yapmaktır.
3. **`title` alanı, sunucu tarafında `strip()` edilerek saklanır.** Böylece "yalnızca boşluk karakterlerinden oluşan başlık" kabul kriteri hem baştaki/sondaki boşluklu geçerli başlıklarda ("  Ekmek al  " → "Ekmek al") tutarlı, hem de tamamen boşluk olan girdilerde ("   ") reddedilecek şekilde net tanımlanmıştır.
4. **`title` için üst sınır 500 karakter** olarak belirlenmiştir (gereksinimde açıkça istenmemiştir ama "geçersiz istek gövdesine anlamlı hata dönme" kabul kriterini somutlaştırmak ve olası kötüye kullanımı önlemek için Sistem Mimarı kararıdır).
5. **Validasyon hataları için FastAPI/Pydantic'in varsayılan 422 formatı** kullanılır, özel bir hata zarfı (envelope) icat edilmemiştir — bu zaten "anlamlı hata, çökmeme" kriterini karşılar ve ek kod gerektirmez.
6. **"Bulunamadı" hataları için `HTTPException(status_code=404, detail=...)`** kullanılır, `detail` metni sabit bir Türkçe şablona uyar: `"Görev bulunamadı: {task_id}"`.
7. **Silme işlemi `204 No Content` döner** (gövde yok) — REST konvansiyonuna uygun, "silme kalıcıdır" kriteriyle uyumlu (silinen kaynağın temsili geri dönmez).
8. **Complete işlemi idempotent olacak şekilde `store.complete()` içinde modellenmiştir:** zaten `completed=True` olan bir görev tekrar complete edilirse hata fırlatılmaz, aynı görev (durumu değişmeden) `200 OK` ile döner.

## Endpoint özeti (insan-okunur)

| # | Metod | Yol | Amaç | Başarı | Hata |
|---|---|---|---|---|---|
| 1 | POST | `/tasks` | Yeni görev oluşturur | 201 + Task | 422 (geçersiz/boş title, eksik alan, bozuk JSON) |
| 2 | GET | `/tasks` | Tüm görevleri listeler | 200 + Task[] (boş olabilir) | — |
| 3 | POST | `/tasks/{task_id}/complete` | Görevi tamamlandı işaretler (idempotent) | 200 + Task | 404 (id yok) |
| 4 | DELETE | `/tasks/{task_id}` | Görevi kalıcı siler | 204 (gövde yok) | 404 (id yok) |

## Veri modeli (insan-okunur)

- **`TaskCreate`** (istek gövdesi, yalnızca `POST /tasks`): `title: str` — zorunlu.
- **`Task`** (yanıt / store'da saklanan durum): `id: str` (uuid4), `title: str`, `completed: bool` (varsayılan `False`).
- İstemci `id` veya `completed` alanlarını `POST /tasks` isteğinde göndermez/override edemez — bu alanlar `TaskCreate` şemasında yoktur.

## Klasör/dosya yapısı

```
workspace/task-manager-api/
├── requirements.txt        (mevcut, değiştirilmeyecek)
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI() app, router include
│   ├── models.py            # TaskCreate, Task (Pydantic)
│   ├── store.py             # TaskStore (in-memory dict), singleton `store`
│   └── routers/
│       ├── __init__.py
│       └── tasks.py         # APIRouter: 4 endpoint
└── tests/
    └── test_tasks.py        # QA tarafından yazılır (Coder bu dosyayı yazmaz)
```

## Dosya içerik sözleşmeleri (Coder için birebir uygulanacak)

### `app/models.py`

```python
from pydantic import BaseModel, field_validator


class TaskCreate(BaseModel):
    title: str

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("title boş veya yalnızca boşluk karakterlerinden oluşamaz")
        if len(stripped) > 500:
            raise ValueError("title 500 karakterden uzun olamaz")
        return stripped


class Task(BaseModel):
    id: str
    title: str
    completed: bool = False
```

### `app/store.py`

```python
import uuid
from typing import Dict, List, Optional

from app.models import Task


class TaskStore:
    def __init__(self) -> None:
        self._tasks: Dict[str, Task] = {}

    def create(self, title: str) -> Task:
        task_id = str(uuid.uuid4())
        task = Task(id=task_id, title=title, completed=False)
        self._tasks[task_id] = task
        return task

    def list_all(self) -> List[Task]:
        return list(self._tasks.values())

    def get(self, task_id: str) -> Optional[Task]:
        return self._tasks.get(task_id)

    def complete(self, task_id: str) -> Optional[Task]:
        task = self._tasks.get(task_id)
        if task is None:
            return None
        if not task.completed:
            task.completed = True
        return task

    def delete(self, task_id: str) -> bool:
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False


store = TaskStore()
```

### `app/routers/tasks.py`

```python
from fastapi import APIRouter, HTTPException, status

from app.models import Task, TaskCreate
from app.store import store

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate) -> Task:
    return store.create(payload.title)


@router.get("", response_model=list[Task], status_code=status.HTTP_200_OK)
def list_tasks() -> list[Task]:
    return store.list_all()


@router.post("/{task_id}/complete", response_model=Task, status_code=status.HTTP_200_OK)
def complete_task(task_id: str) -> Task:
    task = store.complete(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Görev bulunamadı: {task_id}")
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: str) -> None:
    deleted = store.delete(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Görev bulunamadı: {task_id}")
```

### `app/main.py`

```python
from fastapi import FastAPI

from app.routers.tasks import router as tasks_router

app = FastAPI(title="Task Manager API")
app.include_router(tasks_router)
```

`app/__init__.py` ve `app/routers/__init__.py` boş dosyalardır (paket işaretçisi).

---

## Makine-okunur şema

```json
{
  "endpointler": [
    {
      "id": "E1",
      "metod": "POST",
      "yol": "/tasks",
      "aciklama": "Yeni görev oluşturur",
      "istek_govdesi": {
        "content_type": "application/json",
        "sema": "TaskCreate",
        "alanlar": {
          "title": "string, zorunlu"
        }
      },
      "basarili_yanit": {
        "status_kodu": 201,
        "content_type": "application/json",
        "sema": "Task",
        "ornek": {"id": "3fa85f64-5717-4562-b3fc-2c963f66afa6", "title": "Ekmek al", "completed": false}
      },
      "hata_yanitlari": [
        {
          "status_kodu": 422,
          "kosul": "title alanı eksik, string değil, boş/yalnızca boşluk, ya da strip sonrası 500 karakterden uzun; veya istek gövdesi geçersiz/bozuk JSON",
          "kaynak": "FastAPI/Pydantic varsayılan validation error yanıtı (özel envelope yok)",
          "ornek_govde": {"detail": [{"loc": ["body", "title"], "msg": "Value error, title boş veya yalnızca boşluk karakterlerinden oluşamaz", "type": "value_error"}]}
        }
      ]
    },
    {
      "id": "E2",
      "metod": "GET",
      "yol": "/tasks",
      "aciklama": "Sistemdeki tüm görevleri (tamamlanmış + tamamlanmamış) listeler",
      "istek_govdesi": null,
      "basarili_yanit": {
        "status_kodu": 200,
        "content_type": "application/json",
        "sema": "Task[]",
        "ornek_bos": [],
        "ornek_dolu": [{"id": "3fa85f64-5717-4562-b3fc-2c963f66afa6", "title": "Ekmek al", "completed": false}]
      },
      "hata_yanitlari": []
    },
    {
      "id": "E3",
      "metod": "POST",
      "yol": "/tasks/{task_id}/complete",
      "aciklama": "Görevi tamamlandı olarak işaretler; zaten tamamlanmışsa hata vermeden aynı sonucu döner (idempotent)",
      "yol_parametreleri": {"task_id": "string (uuid4 formatında beklenir ama path'te tip kısıtı yoktur; eşleşmezse 404)"},
      "istek_govdesi": null,
      "basarili_yanit": {
        "status_kodu": 200,
        "content_type": "application/json",
        "sema": "Task",
        "ornek": {"id": "3fa85f64-5717-4562-b3fc-2c963f66afa6", "title": "Ekmek al", "completed": true}
      },
      "hata_yanitlari": [
        {
          "status_kodu": 404,
          "kosul": "task_id store'da bulunamıyor",
          "ornek_govde": {"detail": "Görev bulunamadı: {task_id}"}
        }
      ]
    },
    {
      "id": "E4",
      "metod": "DELETE",
      "yol": "/tasks/{task_id}",
      "aciklama": "Görevi kalıcı olarak siler (geri alınamaz)",
      "yol_parametreleri": {"task_id": "string"},
      "istek_govdesi": null,
      "basarili_yanit": {
        "status_kodu": 204,
        "content_type": null,
        "sema": null,
        "ornek": null
      },
      "hata_yanitlari": [
        {
          "status_kodu": 404,
          "kosul": "task_id store'da bulunamıyor",
          "ornek_govde": {"detail": "Görev bulunamadı: {task_id}"}
        }
      ]
    }
  ],
  "veri_modeli": {
    "TaskCreate": {
      "aciklama": "POST /tasks istek gövdesi şeması",
      "alanlar": {
        "title": {"tip": "str", "zorunlu": true, "varsayilan": null}
      }
    },
    "Task": {
      "aciklama": "Yanıt şeması ve store'da saklanan görev durumu",
      "alanlar": {
        "id": {"tip": "str", "aciklama": "uuid.uuid4() ile sunucu tarafında üretilir, istemci gönderemez"},
        "title": {"tip": "str", "aciklama": "TaskCreate.title'ın strip edilmiş hâli"},
        "completed": {"tip": "bool", "varsayilan": false, "aciklama": "istemci set edemez, yalnızca POST /tasks/{id}/complete ile true yapılabilir; false'a geri alma yok"}
      }
    }
  },
  "klasor_yapisi": [
    "app/__init__.py",
    "app/main.py",
    "app/models.py",
    "app/store.py",
    "app/routers/__init__.py",
    "app/routers/tasks.py",
    "tests/test_tasks.py"
  ],
  "validasyon_kurallari": [
    "title alanı POST /tasks isteğinde zorunludur; yoksa 422 döner.",
    "title alanı string tipinde olmalıdır; değilse (örn. sayı, null, liste) 422 döner (Pydantic otomatik tip kontrolü).",
    "title, sunucu tarafında strip() edilir; strip sonrası uzunluk 0 ise (boş veya yalnızca boşluk karakterlerinden oluşuyorsa) 422 döner, hata mesajı 'title boş veya yalnızca boşluk karakterlerinden oluşamaz' içerir.",
    "title, strip sonrası en fazla 500 karakter olabilir; aşarsa 422 döner, hata mesajı 'title 500 karakterden uzun olamaz' içerir.",
    "Task.title her zaman strip edilmiş hâliyle saklanır ve döndürülür (örn. '  Ekmek al  ' -> 'Ekmek al').",
    "id alanı istemci tarafından POST /tasks isteğinde gönderilemez (TaskCreate şemasında id alanı yoktur); sunucu tarafında uuid4() ile üretilir ve her görev için benzersizdir.",
    "completed alanı istemci tarafından POST /tasks isteğinde set edilemez (TaskCreate şemasında completed alanı yoktur); her yeni görev completed=false ile başlar.",
    "Bozuk/parse edilemeyen JSON gövdesi gönderildiğinde FastAPI/Pydantic varsayılan davranışıyla 422 Unprocessable Entity döner; sunucu çökmez, süreç ayakta kalır.",
    "GET /tasks hiçbir zaman hata döndürmez; hiç görev yoksa boş liste ([]) döner, 404 veya başka bir hata kodu DÖNMEZ.",
    "POST /tasks/{task_id}/complete: task_id store'da yoksa 404 döner, detail metni tam olarak 'Görev bulunamadı: {task_id}' formatındadır (gerçek id ile).",
    "POST /tasks/{task_id}/complete: task zaten completed=true ise hata dönmez; 200 OK ve completed=true ile aynı görev döner (idempotent), completed asla false'a geri dönmez.",
    "DELETE /tasks/{task_id}: task_id store'da yoksa 404 döner, detail metni tam olarak 'Görev bulunamadı: {task_id}' formatındadır.",
    "DELETE /tasks/{task_id}: başarılı silme sonrası 204 No Content döner (gövde yok); silinen görev sonraki GET /tasks çağrılarında artık listede yer almaz ve silme geri alınamaz.",
    "Her görev id'si store içinde benzersizdir; iki görev asla aynı id'yi paylaşmaz, id'ler görevler birbirine karışmayacak şekilde ayırt edicidir."
  ]
}
```
