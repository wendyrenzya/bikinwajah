# bikinwajah

Membuat wajah karakter 3D gaya anime sepenuhnya dengan kode, tanpa model gambar dan tanpa memahat dengan tangan. Asisten AI yang menulis kode (misalnya Claude) sering kesulitan di bagian wajah. Repo ini mencatat tahapan yang akhirnya berhasil, beserta yang gagal.

![Gaya rambut dan hasil akhir](docs/5_rambut.jpg)

## Percobaan sebelumnya

Wajah dan rambut awalnya disusun langsung dengan three.js. Urutannya begini, dan hasil akhirnya masih belum memuaskan, terutama di bentuk kepala dan rahang.

![Percobaan awal](docs/0_percobaan.jpg)

Cara yang dipakai sekarang memisahkan tiga hal: bentuk kepala, lukisan wajah, dan rambut. Kode di repo ini hanya untuk cara yang sekarang.

## 1. Bentuk kepala

Bola dan elips digabung atau dikurangkan sebagai medan jarak, lalu dijadikan mesh dengan marching cubes (`kepala.py`).

![Empat tahap bentuk kepala](docs/1_bentuk.jpg)

- Hidung kecil dan membulat. Hidung lancip membuat profil terlihat aneh.
- Dari samping, tidak ada yang melewati garis dari ujung hidung ke dagu.
- Patokan dari dagu ke puncak kepala: bibir bawah 1/8, ujung hidung 1/4, garis mata sekitar 1/3.

## 2. Lukisan wajah

Mata, alis, hidung, dan mulut tidak dipahat, tetapi dilukis dengan cairo lalu ditempel sebagai tekstur (`wajah.py`).

![Mata pertama dan yang dipakai](docs/2_lukisan.jpg)

Mata pertama terlihat melotot karena iris bulat utuh dikelilingi putih. Perbaikannya: kelopak atas menutup sekitar seperlima iris, dasar iris menyentuh kelopak bawah, dan bagian atas iris diberi teduh bertepi tegas.

## 3. Gaya mata

![Tiga gaya mata](docs/3_mata.jpg)

## 4. Raut

![Lima raut](docs/4_raut.jpg)

## 5. Rambut

Tiap helai besar adalah gumpal pipih meruncing yang mengikuti batok kepala.

- Irama lebar: besar, sedang, besar, kecil. Ukuran yang seragam terlihat seperti gerigi.
- Sebagian ujung saling mendekat dan sebagian menjauh.
- Pasang alas rambut di bawah gumpalan supaya kulit tidak tembus.

## 6. Badan

Baju, celana, sepatu, dan tangan dibuat dengan cara yang sama seperti kepala: bentuk sederhana yang digabung dan dikeruk (`badan.py`).

<img src="docs/6_badan.jpg" width="360" alt="Karakter utuh">

```sh
python langkah.py badan_utuh
```

## Jebakan

- Hitung UV wajah setelah mesh dihaluskan dan per sisi, kalau tidak muncul garis bergerigi di depan telinga.
- Daftar titik rambut yang dipakai bersama harus disalin. Kalau tidak, karakter berikutnya botak.

## Menjalankan

Perlu Python 3.11 (mengikuti paket `bpy`).

```sh
pip install -r requirements.txt
python langkah.py                  # semua langkah, hasil di folder hasil/
python langkah.py rambut_pendek    # satu langkah saja
```

## Untuk dipakai bersama asisten AI

Berikan `wajah.py`, `kepala.py`, dan `badan.py`, minta ubah satu hal saja, render, lalu lihat hasilnya sebelum lanjut. Periksa dari depan, miring, dan samping.

Referensi: [wajah samping](https://animeoutline.com/?p=11502), [rambut](https://animeoutline.com/?p=2208), [mata](https://www.animeoutline.com/?p=2947).

Lisensi: MIT
