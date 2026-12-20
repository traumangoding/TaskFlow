// Uji ujung ke ujung: backend (uvicorn :8000) dan frontend (vite :5173) harus sudah berjalan.
//   node e2e/alur.mjs [folder_tangkapan_layar]
// Memakai Playwright yang terpasang global (require('playwright')).
import { createRequire } from 'node:module'
import assert from 'node:assert/strict'
const require = createRequire(import.meta.url)
const { chromium, devices } = require('playwright')
const { AxeBuilder } = require('@axe-core/playwright')

const URL = process.env.FRONTEND_URL || 'http://localhost:5173'
const FOLDER = process.argv[2]
const p2 = (n) => String(n).padStart(2, '0')
const hari = (n) => {
  const d = new Date()
  d.setDate(d.getDate() + n)
  return `${d.getFullYear()}-${p2(d.getMonth() + 1)}-${p2(d.getDate())}`
}

const browser = await chromium.launch()
const galatKonsol = []
async function halamanBaru(opsi = {}) {
  const ctx = await browser.newContext(opsi)
  const page = await ctx.newPage()
  page.on('console', (m) => m.type() === 'error' && galatKonsol.push(m.text()))
  page.on('pageerror', (e) => galatKonsol.push(String(e)))
  return page
}
const foto = async (page, nama) => FOLDER && page.screenshot({ path: `${FOLDER}/${nama}.png`, fullPage: true })

async function tambah(page, { nama, menit, tenggat, prasyarat = [], kategori }) {
  await page.getByRole('button', { name: '+ Tambah tugas' }).first().click()
  await page.getByLabel('Nama tugas').fill(nama)
  await page.getByText('Tebakan AI').waitFor()
  await page.getByLabel('Tenggat').fill(`${tenggat}T23:59`)
  await page.getByLabel('Durasi (menit)').fill(String(menit))
  for (const p of prasyarat) await page.locator('.modal').getByRole('checkbox', { name: p }).check()
  if (kategori) {
    await page.getByRole('radio', { name: new RegExp(`^${kategori}`) }).click()
  }
  await page.getByRole('button', { name: 'Tambah tugas', exact: true }).click()
  await page.locator('.modal').waitFor({ state: 'detached' })
}

const page = await halamanBaru({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: Number(process.env.SKALA || 1) })
await page.goto(`${URL}/#/tugas`)
await page.getByText('Belum ada tugas').waitFor()
await foto(page, '01_kosong')

// 1. Tambah tugas; AI menebak kategori
await page.getByRole('button', { name: '+ Tambah tugas' }).first().click()
await page.getByLabel('Nama tugas').fill('susun bab 2 laporan PKM')
await page.getByText('Tebakan AI').waitFor()
const tebakan = await page.locator('.kolom small.redup').first().innerText()
assert.match(tebakan, /Tebakan AI: .+% yakin/, 'tebakan AI dan persentase tampil')
await page.getByLabel('Tenggat').fill(`${hari(3)}T23:59`)
await page.getByLabel('Durasi (menit)').fill('200')
await page.getByText('akan dicicil').waitFor()
await foto(page, '02_form')
await page.getByRole('button', { name: 'Tambah tugas', exact: true }).click()
await page.locator('.modal').waitFor({ state: 'detached' })

// 2. Koreksi kategori pengguna
await tambah(page, { nama: 'latihan soal kalkulus untuk kuis', menit: 60, tenggat: hari(2), kategori: 'KOM' })
const kartuKalkulus = page.locator('.kartu-tugas', { hasText: 'latihan soal kalkulus' })
assert.equal(await kartuKalkulus.locator('.chip b').innerText(), 'KOM')
assert.equal(await kartuKalkulus.locator('.chip-koreksi').count(), 1, 'tanda dikoreksi tampil')

// 3. Prasyarat
await tambah(page, { nama: 'unggah laporan PKM ke portal', menit: 15, tenggat: hari(4), prasyarat: ['susun bab 2 laporan PKM'] })
await page.locator('.kartu-tugas', { hasText: 'unggah laporan' }).getByText('Setelah: susun bab 2 laporan PKM').waitFor()

// 4. Siklus dicegah: tugas yang bergantung tidak bisa dipilih jadi prasyarat
await page.getByRole('button', { name: 'Ubah "susun bab 2 laporan PKM"' }).click()
assert.equal(await page.locator('.modal').getByRole('checkbox', { name: /unggah laporan PKM/ }).isDisabled(), true, 'siklus dicegah')
await page.keyboard.press('Escape')
await page.locator('.modal').waitFor({ state: 'detached' })

// 5. Tugas lewat tenggat -> peringatan di jadwal
await tambah(page, { nama: 'bayar ukt semester genap', menit: 20, tenggat: hari(-1) })
await page.locator('.kartu-tugas', { hasText: 'bayar ukt' }).getByText(/lewat 1 hari/).waitFor()

// 6. Tandai selesai
await page.getByRole('checkbox', { name: /Tandai "latihan soal kalkulus/ }).click()
await page.locator('.kartu-tugas', { hasText: 'latihan soal kalkulus' }).waitFor({ state: 'detached' })
await page.getByLabel('Status').selectOption('semua')
await page.locator('.kartu-tugas.selesai', { hasText: 'latihan soal kalkulus' }).waitFor()
await foto(page, '03_daftar')

// 7. Jadwal
await page.getByRole('navigation').getByRole('link', { name: 'Jadwal' }).click()
await page.locator('.kartu-hari').first().waitFor()
assert.ok(await page.getByText('sesi 1 dari 3').isVisible(), 'tugas 200 menit dicicil 3 sesi')
assert.ok(await page.getByText(/tugas berisiko terlambat/).isVisible(), 'peringatan terlambat tampil')
assert.equal(await page.getByText('latihan soal kalkulus').count(), 0, 'tugas selesai tidak dijadwalkan')
await foto(page, '04_jadwal')

// 8. Pengaturan: validasi dan simpan
await page.getByRole('navigation').getByRole('link', { name: 'Pengaturan' }).click()
const kap = page.getByLabel('Menit per hari')
await kap.waitFor()
await kap.fill('60')
await page.getByText('Isi bilangan bulat antara 90 dan 1440').waitFor()
assert.equal(await page.getByRole('button', { name: 'Simpan' }).isDisabled(), true)
await kap.fill('120')
await page.getByRole('button', { name: 'Simpan' }).click()
await page.getByText('Tersimpan').waitFor()
await foto(page, '05_pengaturan')
await page.getByRole('navigation').getByRole('link', { name: 'Jadwal' }).click()
await page.getByText(/kapasitas 2 jam per hari/).waitFor()

// 8b. Aksesibilitas (axe-core, WCAG 2.2 AA) di tiap halaman dengan data
for (const h of ['jadwal', 'tugas', 'pengaturan']) {
  await page.goto(`${URL}/#/${h}`)
  await page.locator('h1').waitFor()
  await page.waitForTimeout(600)
  // .merek-ai = huruf "AI" pada logo; WCAG 1.4.3 mengecualikan teks yang menjadi bagian dari logo.
  const hasil = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'])
    .exclude('.merek-ai')
    .analyze()
  const daftar = hasil.violations.map((v) => `${v.id} (${v.nodes.length}): ${v.help}`)
  assert.deepEqual(daftar, [], `pelanggaran aksesibilitas di ${h}`)
}

// 9. Isolasi sesi: peramban lain tidak melihat tugas ini
const lain = await halamanBaru()
await lain.goto(`${URL}/#/tugas`)
await lain.getByText('Belum ada tugas').waitFor()

// 10. Tampilan HP
const hp = await halamanBaru({ ...devices['Pixel 7'] })
await hp.goto(`${URL}/#/tugas`)
await hp.getByRole('button', { name: '+ Tambah tugas' }).first().click()
await hp.getByLabel('Nama tugas').fill('diskusi kelompok proyek basis data')
await hp.getByText('Tebakan AI').waitFor()
await foto(hp, '06_hp_form')

await browser.close()
assert.deepEqual(galatKonsol, [], `galat konsol: ${galatKonsol.join('\n')}`)
console.log('Semua langkah uji ujung ke ujung lulus.')
