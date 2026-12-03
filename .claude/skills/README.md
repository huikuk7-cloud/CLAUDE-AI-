# Skill style animasi

Semua skill style animasi disimpan dalam folder ni: satu subfolder untuk satu skill, dengan `SKILL.md` di dalamnya.
Claude Code baca folder `.claude/skills/` secara automatik setiap kali sesi bermula, jadi skill di sini terus boleh dipakai.

## Senarai skill

| Skill | Folder | Style | Contoh projek |
|---|---|---|---|
| STICKMAN CLOSE UP | `stickman-close-up/` | 9:16, watak stickman kartun kepala besar, close-up muka yang ekstrem, kamera sentiasa push-in, caption satu perkataan dengan kata kunci kuning, infografik | `stickman-magnesium/` (branch `claude/dazzling-wozniak-9h4g16`) |

## Belum jadi skill (nota style sahaja)

| Style | Di mana | Catatan |
|---|---|---|
| Skeleton x-ray 3D | `reference-analysis/skeleton-reference-editing-dna.md` + `skeleton-shilajit/` (branch `claude/dazzling-wozniak-9h4g16`) | Rangka lutsinar, organ menyala ikut idea, cross-dissolve, caption italic warna bertukar |
| Aurabac motion ad (HyperFrames) | `aurabac-motion-ad/` | Iklan motion 9:16 guna HyperFrames + GSAP |

## Tambah skill baru

1. Buat folder `.claude/skills/<nama-skill>/` dan tulis `SKILL.md` (frontmatter `name` dan `description`, kemudian resipi style).
2. Tambah satu baris dalam jadual di atas.
3. Commit dan merge ke `main` supaya semua sesi baru ada skill tu.
