# Myskillos Format Notu

Dersin 14. hafta slaytında geçen teslim formatı dipnotu `.claude/agents` ve `.myskillos/skill.json` şeklinde bahsediyordu. Bu proje hazırlanırken [myskillos.com/learn](https://www.myskillos.com/learn) doğrudan kontrol edildi; platformun gerçek/güncel formatı şu şekilde:

- `.claude/agents/<name>.md` — her subagent için Markdown (bu projede kullanıldı)
- `SKILL.md` — kök dizinde beceri açıklaması (bu projede `SKILL.md` olarak eklendi)
- `.claude/CLAUDE.md` — Claude'a özel konfigürasyon (bu projede `CLAUDE.md` olarak eklendi)
- Koordinasyon modeli: orchestrator (master) veya **paylaşılan dosya (blackboard)** — bu proje `state/state.json` ile tam olarak bu modeli kullanıyor.

Bu klasör (`.myskillos/`) sadece bu notu tutmak için var; asıl skill tanımı kök dizindeki `SKILL.md`'dir. Ders notundaki `skill.json` adlandırması, muhtemelen platformun eski bir sürümüne veya derse özel bir basitleştirmeye aitti — teslimden önce hocayla teyit edilmesi önerilir.
