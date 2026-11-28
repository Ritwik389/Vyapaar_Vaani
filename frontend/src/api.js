export const rupee = n => '₹' + Number(n ?? 0).toLocaleString('en-IN', { maximumFractionDigits: 2 })

export async function api(path, body) {
  const res = await fetch(path, body === undefined ? {} : {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body)
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw Object.assign(new Error(data.message || data.detail || res.statusText), { data, status: res.status })
  return data
}
