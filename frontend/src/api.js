export const rupee = n => '₹' + Number(n ?? 0).toLocaleString('en-IN', { maximumFractionDigits: 2 })

const send = (path, body) => fetch(path, body === undefined ? {} : {
  method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body)
})

// With OWNER_PIN set on the server, the first call asks for the shop's PIN once, then carries on.
// Without it (the default) nothing here ever shows.
async function login(message) {
  const pin = typeof window !== 'undefined' && window.prompt ? window.prompt(message || 'PIN') : null
  if (!pin) return false
  const res = await send('/api/login', { pin })
  return res.ok
}

export async function api(path, body) {
  let res = await send(path, body)
  let data = await res.json().catch(() => ({}))
  if (res.status === 401 && data.error === 'login' && await login(data.message)) {
    res = await send(path, body)
    data = await res.json().catch(() => ({}))
  }
  if (!res.ok) throw Object.assign(new Error(data.message || data.detail || res.statusText), { data, status: res.status })
  return data
}
