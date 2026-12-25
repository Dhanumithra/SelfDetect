async function call(path, body) {
  let res
  try {
    res = await fetch(`http://127.0.0.1:8000/api${path}`, body && { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
  } catch { throw new Error('Cannot reach the API. Start the backend on port 8000.') }
  if (!res.ok) throw new Error(`Request failed (${res.status}). Check the text is under 50,000 characters.`)
  return res.json()
}
export const api = {
  analyze: (b) => call('/analyze', b), humanize: (b) => call('/humanize', b),
  samples: () => call('/samples'),
}
export const load = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d } catch { return d } }
export const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)) } catch { /* storage full or blocked */ } }
export const color = (score) => (score >= 65 ? '#F87171' : score >= 35 ? '#F59E0B' : '#34D399')
