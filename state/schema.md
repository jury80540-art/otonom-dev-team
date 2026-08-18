# state/state.json Şema Açıklaması

Bu dosya, ajanlar arası **paylaşılan durum (blackboard)**'dır. Alt ajanlar bu dosyayı hiç görmez; yalnızca koordinatör (`/dev-team`) okur/yazar ve her alt ajana yalnızca ihtiyacı olan dilimi prompt içine gömerek geçirir (Hafta 2 — devir sözleşmesi).

| Alan | Tip | Açıklama |
|---|---|---|
| `proje_id` | string | Ürünün kısa adı, örn. `task-manager-api` |
| `kullanici_istegi` | string | `/dev-team` çağrısındaki ham istek |
| `mevcut_asama` | string\|null | `po` \| `mimar` \| `coder` \| `qa` \| `review` \| `tamamlandi` \| `eskale_edildi` |
| `tur_sayisi` | int | Kaçıncı Reviewer turundayız |
| `max_tur` | int | Eskalasyon eşiği (varsayılan 5) |
| `gecmis[]` | array | Her adımın **1-3 cümlelik özeti** — ham çıktı ASLA buraya yazılmaz |
| `son_karar` | object\|null | Reviewer'ın son yapılandırılmış kararı |
| `sonraki_ajan` | string\|null | Koordinatörün bir sonraki turda çağıracağı ajan |
| `yonlendirme_gerekcesi` | string | Koordinatörün bu kararı neden verdiğinin kısa açıklaması |
| `eskalasyon` | object\|null | Eskale edildiyse dolar, `state/eskalasyon-paketi.md`'ye referans verir |

Detaylı turlar bazlı QA/Reviewer raporları `state/reports/tur-N-qa.json` ve `state/reports/tur-N-review.json` içinde tutulur — bunlar `state.json`'a otomatik yüklenmez, koordinatör gerektiğinde açar (Hafta 11 — bağlam şişirmeme).
