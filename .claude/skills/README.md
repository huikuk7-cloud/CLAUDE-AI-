# Skill style animasi

Semua skill style animasi disimpan dalam folder ni: satu subfolder untuk satu skill, dengan `SKILL.md` di dalamnya.
Claude Code baca folder `.claude/skills/` secara automatik setiap kali sesi bermula, jadi skill di sini terus boleh dipakai.

## Senarai skill

| Skill | Folder | Style | Contoh projek |
|---|---|---|---|
| STICKMAN CLOSE UP | `stickman-close-up/` | 9:16, watak stickman kartun kepala besar, close-up muka yang ekstrem, kamera sentiasa push-in, caption satu perkataan dengan kata kunci kuning, infografik | `stickman-magnesium/` (branch `claude/dazzling-wozniak-9h4g16`) |
| PROMOTE VIDEO AI | `promote-video-ai/` | 9:16 reel promo AI (HyperFrames): latar krim + titik, kad terapung, tipografi kinetik (perkataan dakwat ikut suara, slot roll, huruf CTA melantun), caption satu-satu dengan chip oren, UI sebagai bukti, klip 2D canvas terang, tiada hard cut, tiada muzik, VO -14 LUFS | `claude-reel-ms/` (branch `claude/cool-tesla-smho0o`) |
| STYLE CUT MUKA SNDIRI | `style-cut-muka-sendiri/` | 9:16 tutorial langkah demi langkah (HyperFrames): gambar muka sendiri jadi sticker outline putih (boleh pakai cermin mata hitam) di bawah, prop tangan SVG (mic, clipboard, telefon, thumbs up, tunjuk), mock UI gelap dengan cursor klik dan menaip, caption kecil di atas dengan kotak biru "selection", penunjuk langkah 1–5, latar kertas di tengah video, penutup zoom ke link bio | `tokito-claude-editor/` (branch `claude/cool-tesla-smho0o`) |
| TAMBAH FOOTAGE MENARIK | `tambah-footage-menarik/` | 9:16 edit dari footage mentah (produk/UGC): baca transkrip audio, suara dibersihkan jadi kualiti studio (-14.5 LUFS), B-roll stok Pixabay disync ikut skrip (dahulu faceless), SFX whoosh/hentam/ding buatan sendiri, tiada subtitle. User hantar footage sahaja | `out/pentavite_v4.mp4`, `out/magnesium_v7_tanpa_subtitle.mp4` |
| STICKMAN SIMPLE | `stickman-simple/` | 9:16 skit HyperFrames: dua stickman lakaran di atas kertas putih (Kawan bercakap, seorang lagi cuma bereaksi), ikon doodle dilukis ikut ayat, satu babak satu ayat, caption perkataan demi perkataan dengan kata kunci kuning, footage produk hanya di hujung, VO dipakai tanpa ubah (-14 LUFS) + SFX | `vgc-mobile-vault/hf/` (branch `claude/epic-wright-c01hw2`) |

## Belum jadi skill (nota style sahaja)

| Style | Di mana | Catatan |
|---|---|---|
| Skeleton x-ray 3D | `reference-analysis/skeleton-reference-editing-dna.md` + `skeleton-shilajit/` (branch `claude/dazzling-wozniak-9h4g16`) | Rangka lutsinar, organ menyala ikut idea, cross-dissolve, caption italic warna bertukar |
| Aurabac motion ad (HyperFrames) | `aurabac-motion-ad/` | Iklan motion 9:16 guna HyperFrames + GSAP |

## Tambah skill baru

1. Buat folder `.claude/skills/<nama-skill>/` dan tulis `SKILL.md` (frontmatter `name` dan `description`, kemudian resipi style).
2. Tambah satu baris dalam jadual di atas.
3. Commit dan merge ke `main` supaya semua sesi baru ada skill tu.

## Skill alat video (dipasang dari pakej luar)

Skill ini bukan style animasi. Ia mengajar Claude guna alat video:

- **HyperFrames** (`npx skills add heygen-com/hyperframes`): `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `style-sampling`, `remotion-to-hyperframes`, `figma`, `slideshow`
- **Remotion** (`npx skills add remotion-dev/skills`): `remotion-best-practices` dan skill `remotion-*` yang lain. Projek permulaan ada di `remotion-studio/`.
- **Video toolkit** (`video-toolkit/`, buatan sendiri): voiceover percuma (Edge TTS, suara Melayu), caption ikut perkataan (Whisper), buang latar belakang (rembg), tajamkan imej 4x (Real-ESRGAN), HDRI dan tekstur CC0 (Poly Haven), model 3D (Sketchfab), kesan bunyi (Freesound), stok video dan gambar (Pexels, Pixabay).

Fail sebenar disimpan dalam `.agents/skills/`, dan `.claude/skills/` hanya symlink ke sana. Kemas kini guna `npx skills update`. (Video toolkit disimpan terus dalam `.claude/skills/video-toolkit/`.)
