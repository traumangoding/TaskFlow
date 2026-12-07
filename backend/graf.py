"""Validasi graf prasyarat (fungsi murni, tanpa basis data)."""


def cari_siklus(tepi: dict[int, set[int]]) -> list[int] | None:
    """tepi[t] = himpunan prasyarat t. Kembalikan satu siklus (daftar id) atau None.

    Siklus berarti tugas bergantung (langsung atau tidak langsung) pada dirinya sendiri.
    """
    PUTIH, ABU, HITAM = 0, 1, 2
    warna = {n: PUTIH for n in tepi}
    for ps in tepi.values():
        for p in ps:
            warna.setdefault(p, PUTIH)
    induk: dict[int, int] = {}

    for awal in sorted(warna):
        if warna[awal] != PUTIH:
            continue
        tumpukan = [(awal, iter(sorted(tepi.get(awal, ()))))]
        warna[awal] = ABU
        while tumpukan:
            simpul, anak = tumpukan[-1]
            nxt = next(anak, None)
            if nxt is None:
                warna[simpul] = HITAM
                tumpukan.pop()
            elif warna[nxt] == ABU:  # tepi balik -> siklus
                siklus, s = [nxt], simpul
                while s != nxt:
                    siklus.append(s)
                    s = induk[s]
                return list(reversed(siklus))
            elif warna[nxt] == PUTIH:
                induk[nxt] = simpul
                warna[nxt] = ABU
                tumpukan.append((nxt, iter(sorted(tepi.get(nxt, ())))))
    return None
