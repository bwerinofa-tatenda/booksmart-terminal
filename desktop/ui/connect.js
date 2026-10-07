'use strict'

// The page the window opens on. It asks the shell for the server address, waits until
// the server answers, and then the shell replaces this page with the terminal.

const RETRY_MS = 3000

const invoke = window.__TAURI_INTERNALS__.invoke
const form = document.getElementById('form')
const address = document.getElementById('address')
const error = document.getElementById('error')
const cancel = document.getElementById('cancel')

let server = null
let retry = null

function show(state) {
  document.body.dataset.state = state
}

function setServer(value) {
  server = value
  let host = value
  try {
    host = new URL(value).host
  } catch {
    // An address the shell saved always parses; the raw text is the fallback.
  }
  for (const el of document.querySelectorAll('[data-host]')) el.textContent = host
}

async function connect() {
  clearTimeout(retry)
  try {
    await invoke('connect')
  } catch {
    show('waiting')
    retry = setTimeout(connect, RETRY_MS)
  }
}

function openForm() {
  clearTimeout(retry)
  error.textContent = ''
  address.value = server ? server.replace(/\/$/, '') : ''
  cancel.hidden = !server
  show('form')
  address.focus()
  address.select()
}

function startConnecting() {
  show('connecting')
  connect()
}

form.addEventListener('submit', async (event) => {
  event.preventDefault()
  error.textContent = ''
  try {
    setServer(await invoke('set_server', { address: address.value }))
  } catch (message) {
    error.textContent = String(message)
    return
  }
  startConnecting()
})

cancel.addEventListener('click', startConnecting)
document.getElementById('change').addEventListener('click', openForm)
document.getElementById('retry').addEventListener('click', connect)

async function start() {
  const saved = await invoke('get_server')
  if (saved) setServer(saved)
  if (!saved || new URLSearchParams(location.search).has('change')) openForm()
  else startConnecting()
}

start()
