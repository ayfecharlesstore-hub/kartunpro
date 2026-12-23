# Rumah untuk Hantu - rencana kamera

Suara terkunci: 57,82 detik, 157 kata (`words.json`). Mesin animation-engine tanpa perubahan, hanya bentuk, suara, dan huruf bawaan. Hasil akhir 720x1280.

Aturan: kamera hanya bergerak jauh bila ada tokoh yang bergerak untuk diikuti. Adegan bicara tenang, satu arah pelan. Tidak mengitari tokoh yang diam, tidak ada kamera miring.

| Detik | Kejadian | Awal kamera | Yang diikuti | Kata kunci | Akhir kamera |
|---|---|---|---|---|---|
| 0,0-5,1 | Pak Karta memanggul rumah kecil naik tangga | dekat kakinya di sawah | Pak Karta naik | "Untuk hantu" 4,3 | dekat wajahnya di puncak tiang |
| 5,1-8,0 | Padi rebah, tinggal batang | di atas petak | garis padi yang hilang | "Tinggal batangnya" 7,2 | dekat batang terpotong |
| 8,1-13,7 | Bu Lurah datang membawa sapu, Pak Karta menaruh telunjuk | setengah badan berdua | Bu Lurah melangkah masuk | "Ssst" 13,2 | dekat wajah Pak Karta |
| 13,8-19,9 | Kampung sebelah tertawa, lalu petasan | wajah warga | api di sumbu petasan | "dar!" 17,6 | langit penuh burung kabur |
| 20,0-22,6 | Seekor tikus keluar malam-malam | rendah di pematang | tikus | "tikus" 21,1 | tikus di antara padi |
| **22,6-37,6** | **Kejar-kejaran, satu gerak tanpa potongan** | rumah kecil yang gelap | mata, burung, tikus, kawanan | "terbuka" 24,1; "menukik" 26,6; "meleset" 28,0; "pematang" 29,6; "kolong" 30,4; "Kampung sebelah" 36,6 | gerbang kampung sebelah |
| 37,9-43,3 | Hantunya ternyata burung hantu, si satpam malam | setengah badan | kepala burung menoleh | "Burung hantu" 39,3 | dekat wajah burung |
| 43,4-46,7 | Telinga dan sayapnya | samping kepala | sayap membuka | "Sayapnya" 45,1 | bentang sayap penuh |
| 46,9-50,8 | Petasan mengusir satpamnya | petasan | burung kabur dari ledakan | "satpamnya" 50,0 | rumah kosong, tikus kembali |
| 51,1-57,8 | Kampung sebelah ikut membangun, Bu Lurah menagih sewa | deretan rumah hantu | Bu Lurah | "Satu ekor tikus" 56,1 | tikus di telapak tangan Bu Lurah |

## Status
- [x] Suara dan waktu per kata
- [x] Kode adegan kejar-kejaran (`scene.py`, waktu lokal 0-15 = narasi 22,6-37,6)
- [x] Gambar cek dan video uji kejar-kejaran (run 51240112604)
- [x] Sesudah video uji, belum dirender: garis telinga kawanan, ujung sayap detik 5,3
- [ ] Adegan lain
- [ ] Video utuh 720p
