export const load = (key, def) => {
  try {
    const v = localStorage.getItem(key)
    return v == null ? def : JSON.parse(v)
  } catch {
    return def
  }
}

export const save = (key, val) => {
  try {
    localStorage.setItem(key, JSON.stringify(val))
  } catch {
    // penyimpanan penuh/diblokir: progres hanya hilang saat halaman ditutup
  }
}

export const remove = (key) => localStorage.removeItem(key)
