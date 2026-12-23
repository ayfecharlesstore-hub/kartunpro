# Rumah untuk Hantu - rencana kamera

Suara terkunci: 57,82 detik, 157 kata (`words.json`). Mesin animation-engine tanpa perubahan, hanya bentuk, suara, dan huruf bawaan. Hasil akhir 720x1280.

Aturan: kamera hanya bergerak jauh bila ada tokoh yang bergerak untuk diikuti. Adegan bicara tenang, satu arah pelan. Tidak mengitari tokoh yang diam, tidak ada kamera miring.

| Detik | Adegan | Kejadian | Gerak kamera |
|---|---|---|---|
| 0,0-5,1 | naik | Pak Karta memanjat dengan rumah kecil di atas kepala; ada mata mengintip dari dalam | naik bersamanya sampai rumah terpasang |
| 5,1-8,0 | hilang | malam: rumpun padi lenyap satu per satu, sisa satu batang | mengikuti padi yang lenyap |
| 8,0-13,7 | lurah, sst | Bu Lurah datang dengan sapu; telunjuk di bibir; mata terbuka di belakang | maju pelan |
| 13,7-15,0 | tertawa | tiga warga kampung sebelah tertawa di gerbang | maju pelan |
| 15,0-17,6 | sumbu | api merambat di sumbu petasan | mengikuti api |
| 17,6-19,9 | dar | ledakan, semua burung kabur | mundur, lalu menengadah mengikuti burung |
| 19,9-22,6 | keluar | tikus keluar dan makan bulir padi | mundur di depan tikus |
| 22,6-37,6 | kejar | kejar-kejaran, satu gerak tanpa potongan | lihat scene.py |
| 37,6-39,0 | intip | Bu Lurah mengintip lubang, ada mata terbuka | maju pelan |
| 39,0-43,3 | satpam | burung di atap, topi satpam jatuh ke kepalanya, malingnya dimakan | maju pelan |
| 43,3-45,0 | telinga | kepala miring, gelombang suara menuju telinga | bergeser pelan |
| 45,0-46,8 | sayap | burung lewat di atas Pak Karta yang tertidur | terbang bersama burung |
| 46,8-48,8 | usir | petasan meledak, tiga tikus tetap makan | maju pelan |
| 48,8-51,0 | topi | burung kabur, topinya jatuh ke kepala tikus | mengikuti topi turun |
| 51,0-53,6 | musim | empat rumah hantu ditegakkan bergantian | maju menyusuri tiang |
| 53,6-58,6 | sewa | Bu Lurah menagih; burung membayar satu ekor tikus | maju ke telapak tangan |

## Status
- [x] Suara dan waktu per kata
- [x] Video uji kejar-kejaran (run 51240112604), dua perbaikan sesudahnya belum dirender
- [x] Kode semua adegan, diperiksa tanpa menggambar
- [ ] Gambar cek semua adegan (menunggu izin render)
- [ ] Video utuh 720p (menunggu izin render)
