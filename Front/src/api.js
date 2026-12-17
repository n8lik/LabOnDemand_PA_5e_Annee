export async function request(path, method = 'GET', body) {
  const response = await fetch('/vms/' + path, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: JSON.stringify(body),
  })
  if (response.status === 204) return
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    const detail = data?.detail
    const message = Array.isArray(detail) ? detail.map(item => item.msg).join(' · ') : detail
    throw new Error(message || 'Erreur HTTP ' + response.status)
  }
  if (!data) throw new Error('Réponse API illisible.')
  return data
}
