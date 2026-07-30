'use strict';

let passportReceived = false;

/* ── passport toggle ── */
function togglePassport() {
  passportReceived = !passportReceived;
  const pill = document.getElementById('passport-toggle');
  const txt  = document.getElementById('status-text');
  if (passportReceived) {
    pill.classList.replace('passport-no', 'passport-ok');
    txt.textContent = 'Паспорт получен';
  } else {
    pill.classList.replace('passport-ok', 'passport-no');
    txt.textContent = 'Паспорт не получен';
  }
}

/* ── quick-reply chips ── */
function setMsg(text) {
  document.getElementById('guest-message').value = text;
  document.getElementById('guest-message').focus();
}

/* ── call backend /api/chat ── */
async function askAI() {
  const message = document.getElementById('guest-message').value.trim();
  if (!message) { alert('Введите сообщение гостя.'); return; }

  const btn  = document.getElementById('ask-btn');
  const box  = document.getElementById('response-box');
  const body = document.getElementById('response-body');

  btn.disabled = true;
  box.classList.add('visible');
  body.innerHTML = '<div class="dots"><span></span><span></span><span></span></div>';

  try {
    const resp = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: message,
        passportReceived: passportReceived,
      }),
    });

    const data = await resp.json();

    if (!resp.ok) {
      throw new Error(data.error || 'HTTP ' + resp.status);
    }

    body.innerHTML = linkify(escapeHtml(data.answer));

  } catch (e) {
    body.innerHTML = '<span class="error-text">⚠ Ошибка: ' + escapeHtml(e.message) + '</span>';
  } finally {
    btn.disabled = false;
  }
}

/* ── helpers ── */
function escapeHtml(str) {
  return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function linkify(str) {
  return str.replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" target="_blank" rel="noopener">$1</a>');
}
