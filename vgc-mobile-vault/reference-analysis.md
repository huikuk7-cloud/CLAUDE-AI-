# Analisis video reference (Fasa 1)

Fail: `f0c74fed-export_1796573889426.mp4` · 464x848 (9:16) · 30 fps · 22.57 s · H.264 + AAC · -22.3 LUFS, puncak -5.7 dBTP.
Kaedah: transkrip Whisper (small, vad), 45 frame pada 2 fps, 16 frame pada 10 fps (kawasan kapsyen), pengesan potongan ffmpeg (scene > 0.25), RMS audio setiap 0.5 s.
Hanya sample frame dibaca. Gerakan antara frame tak dapat disahkan.

## Dikesahkan (diperhatikan)

### Struktur
| Masa | Apa berlaku | Bukti |
|---|---|---|
| 0.0–0.5 | Syot lebar dua watak mengangkat peti sejuk di tangga | frame 0.0 |
| 0.5–2.9 | Two-shot sederhana, kapsyen "I have good news and bad news." | frame 0.5–2.5, ucapan 0.2–2.5 |
| 2.9–4.9 | Close-up watak baju hijau (berpeluh, cemas), kapsyen "Good news first." | ucapan 3.2–4.2 |
| 4.9–8.0 | Syot lebar bangunan dengan tangga kecemasan, watak kecil, kapsyen "We are on the 16th floor." | ucapan 5.0–6.7 |
| 8.0–13.5 | Two-shot di balkoni. "Okay, what's the bad news?" (7.8–9.8) kemudian "We are on the wrong building." (10.4–12.4) | transkrip |
| 13.5–15.4 | Close-up hijau terkejut, mulut luas, kapsyen "HUAT?!" besar dengan garis impak, kemudian potong ke watak biru angkat bahu | frame 13.5–15.0 |
| 15.4–18.6 | Klip orang sebenar ketawa (emoji 🤣 di atas kiri), potongan pada ~15.8 dan ~16.6 | frame 15.5–18.0, RMS kuat |
| 18.6–22.6 | Kad penutup TikTok, senyap | frame 18.5–22.0 |

- Potongan dikesan pada 0.47, 2.93, 4.9, 8.0, 13.47, 15.4, 15.77, 16.6, 18.57 s. Ada 9 potongan dalam ~18.6 s kandungan, purata ~2 s setiap syot.
- Syot dialog tahan 2–5 s. Potongan laju (0.4–1 s) hanya pada bahagian reaksi hujung.

### Teks dan tipografi
- Kapsyen muncul sebagai SATU FRASA PENUH, bukan perkataan demi perkataan. Pada 10 fps, "I have good news / and bad news." sudah penuh sejak frame pertama.
- Fon sans-serif tebal, isi putih, garisan hitam tebal, 2 baris tengah.
- Kedudukan: bawah (~80–90% tinggi) untuk kebanyakan syot. Atas (~15–35%) bila dua watak di balkoni (8.0–9.5 dan ~11.5–13.0).
- "HUAT?!" ialah huruf besar, lebih besar daripada kapsyen biasa, dengan garis impak di belakang kepala.
- Teks pada 11.5–13.0 tak boleh dibaca dengan pasti pada resolusi ini.

### Visual
- Watak stickman berwarna (baju biru dan hijau), kepala bulat putih, garisan hitam tebal, latar bandar berwarna dan lembut.
- Ekspresi dilebih-lebihkan pada close-up: peluh, mulut ternganga, mata terbeliak.
- Pemisah: label "AI-generated" di bawah kiri, watermark TikTok dan nama akaun. TIDAK ditiru.

### Audio
- Dialog sahaja, tiada muzik berterusan: antara ayat RMS jatuh ke -50 hingga -60 dB (senyap).
- 15.4–18.6 audio ketawa kuat (-12 hingga -26 dB RMS), kemudian senyap ketika kad penutup.
- SFX diskret tak dapat disahkan dengan kaedah ini kerana bertindih dengan ucapan.

## Tak dapat disahkan
- Sama ada ada zoom atau pan perlahan pada syot (hanya 2 fps).
- Sama ada ada SFX kecil di bawah suara.
- Teks tepat di 11.5–13.0 s.

## Peraturan boleh guna semula (BEHAVIOUR sahaja)
1. Setiap baris dialog dapat satu syot sendiri yang tahan 2–5 s. Tukar syot ikut ayat.
2. Letak close-up muka pada perkataan emosi (kejutan, malu), syot lebar pada maklumat latar.
3. Satu kata kejutan ditaip besar dengan garis impak.
4. Kapsyen putih tebal dengan garisan hitam, dua baris, jauh daripada muka.
5. Penutup dengan syot reaksi, bukan ayat penutup.

## Percanggahan dengan tema stickman whiteboard
- Reference berwarna dengan latar bandar, bukan kertas putih. Cadangan: kekalkan stickman bulat tapi atas kertas putih.
- Reference guna klip orang sebenar ketawa dan kad TikTok. Jangan guna. Ganti dengan doodle stickman ketawa atau terkejut.
- Kapsyen reference frasa penuh, tapi arahan awak mahu perkataan demi perkataan. Ikut arahan awak kecuali awak tukar.

## Voiceover
- Google AI Studio TTS tak boleh dicapai dari sesi ini. Endpoint asal (`generateContent`) pulang 401 `API_KEY_SERVICE_BLOCKED`. Lapisan OpenAI: `gemini-2.5-flash-preview-tts` pulang 200 tapi tiada audio, `gemini-3.1-flash-tts-preview` dan `gemini-3.8-flash-tts` pulang 400 (mime audio tak disokong), `gemini-2.5-pro-preview-tts` pulang 429 (kuota).
