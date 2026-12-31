// The page. It only shows things: all the agent's work happens on the server.

const $ = id => document.getElementById(id);

// What each station on the map means, and which file to open to see it.
const PHASES = {
  remember: ['Remember', 'Collect this conversation and any saved notes about the customer.', 'app/main.py'],
  think:    ['Think', 'The LLM reads everything and decides: answer now, or ask for a tool?', 'app/llm.py'],
  act:      ['Act', 'Our code runs the tool the LLM asked for. The LLM cannot run it itself.', 'app/tools/'],
  observe:  ['Observe', 'The tool results are added to the conversation, and the LLM thinks again.', 'app/agent/loop.py'],
  answer:   ['Answer', 'The LLM needs no more tools, so it replies to the customer.', 'app/agent/loop.py'],
  save:     ['Save', 'The conversation is summarised into one long-term note.', 'app/memory/summarizer.py'],
};
const MAP_HINT = 'Click a station to see what it does and where its code is.';

const COMMON_QUESTIONS = ['What is my wallet balance?', 'What did I contact you about last time?'];

const STEP_DELAY = matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 600;

let sessionId = crypto.randomUUID();
let customer = '';
let sampleQuestions = {};  // customer name -> question, from the database
let playing = 0;        // increases with every replay, so an older one knows to stop
let shownNotes = null;  // to notice which notes changed

// ---------------------------------------------------------------- helpers

function escapeHtml(text) {
  return String(text).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
}

function make(tag, className, html = '') {
  const el = document.createElement(tag);
  el.className = className;
  el.innerHTML = html;
  return el;
}

const plural = (count, word) => `${count} ${word}${count === 1 ? '' : 's'}`;

async function api(method, path, body) {
  const response = await fetch(path, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: body && JSON.stringify(body),
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : `Server error ${response.status}`);
  return data;
}

function setBusy(busy) {
  document.querySelectorAll('#msg-input, #send-btn, #customer-select, #new-session-btn, #suggestions button')
    .forEach(el => { el.disabled = busy; });
}

function setBadge(id, count) {
  const badge = $(id);
  if (badge.textContent === String(count)) return;
  badge.textContent = count;
  badge.classList.remove('changed');
  void badge.offsetWidth;  // restart the animation
  badge.classList.add('changed');
}

// ------------------------------------------------------------------- chat

function addMessage(text, kind) {
  const el = make('div', `msg ${kind}`, escapeHtml(text));
  $('messages').append(el);
  $('messages').scrollTop = $('messages').scrollHeight;
  return el;
}

function showSuggestions() {
  $('suggestions').replaceChildren(...[sampleQuestions[customer], ...COMMON_QUESTIONS].map(question => {
    const button = make('button', '', escapeHtml(question));
    button.onclick = () => send(question);
    return button;
  }));
}

async function send(text) {
  text = text.trim();
  if (!text || $('send-btn').disabled) return;

  $('msg-input').value = '';
  setBusy(true);
  addMessage(text, 'user');
  const typing = addMessage('', 'agent typing');
  typing.innerHTML = '<span></span><span></span><span></span>';
  typing.setAttribute('aria-label', 'The agent is working');
  const useMemory = $('memory-toggle').checked;

  try {
    const data = await api('POST', '/chat', {
      session_id: sessionId, customer_name: customer, message: text, use_memory: useMemory,
    });
    typing.remove();
    const bubble = addMessage(data.answer, 'agent');
    const run = addRun(text, data.trace, useMemory);
    addTurns(text, data);

    const link = make('button', 'show-steps', 'Show how it got this answer');
    link.onclick = () => { showTab('loop'); run.open = true; run.scrollIntoView({ block: 'start' }); play(run); };
    bubble.append(link);
    $('messages').scrollTop = $('messages').scrollHeight;

    showTab('loop');
    play(run);
    if (useMemory) autoSave(run);  // not awaited: the customer can keep typing
  } catch (error) {
    typing.remove();
    addMessage(`No answer: ${error.message}`, 'error');
  }
  setBusy(false);
  $('msg-input').focus();
}

// ------------------------------------------------------------- agent loop

function buildMap() {
  for (const [phase, [name]] of Object.entries(PHASES)) {
    const station = make('button', 'station', name);
    station.dataset.phase = phase;
    station.setAttribute('aria-pressed', 'false');
    station.onclick = () => explain(station.getAttribute('aria-pressed') === 'true' ? null : phase);
    $('map').append(station);
  }
  explain(null);
}

function explain(phase) {
  document.querySelectorAll('.station').forEach(s => s.setAttribute('aria-pressed', s.dataset.phase === phase));
  if (!phase) { $('station-info').textContent = MAP_HINT; return; }
  const [name, meaning, file] = PHASES[phase];
  $('station-info').innerHTML = `<b>${name}.</b> ${meaning} See <code>${file}</code>.`;
}

function markStation(phase) {
  if (phase === 'give_up') phase = 'answer';
  document.querySelectorAll('.station').forEach(s => s.classList.toggle('here', s.dataset.phase === phase));
}

/** Add one question and all its steps to the Agent Loop tab. */
function addRun(question, trace, willSave) {
  $('runs').querySelector('.empty')?.remove();
  document.querySelectorAll('.run').forEach(run => { run.open = false; });

  const run = make('details', 'run', `<summary>${escapeHtml(question)}</summary>`);
  run.open = true;
  const thinks = trace.filter(t => t.phase === 'think' || t.phase === 'answer').length;
  const tools = trace.filter(t => t.phase === 'act').length;
  const bar = make('div', 'run-bar', `<span>${plural(thinks, 'LLM call')}, ${plural(tools, 'tool')} used</span>`);
  const replay = make('button', 'button', 'Replay');
  replay.onclick = () => play(run);
  bar.append(replay);
  run.append(bar);

  const stops = make('div', 'stops');
  trace.forEach(t => stops.append(makeStop(t.phase, describe(t))));
  if (willSave) stops.append(makeStop('save', '<p>Updating long-term memory</p>'));
  run.append(stops);
  $('runs').append(run);
  return run;
}

function makeStop(phase, html) {
  const name = phase === 'give_up' ? 'Gave up' : PHASES[phase][0];
  const stop = make('div', 'stop', `<h3>${name}</h3>${html}`);
  stop.dataset.phase = phase;
  return stop;
}

function describe(t) {
  switch (t.phase) {
    case 'remember': {
      const notes = t.notes.map(note => `<pre>${escapeHtml(note)}</pre>`).join('');
      return `<p>Short-term: ${plural(t.messages, 'earlier message')}. Long-term: ${plural(t.notes.length, 'note')}.</p>`
        + (notes && `<details><summary>Show the notes</summary><div class="tool">${notes}</div></details>`);
    }
    case 'think':
      return `<p>The LLM asked for ${t.tools.map(name => `<code>${escapeHtml(name)}</code>`).join(' and ')}</p>`;
    case 'act':
      return `<p>Our code ran <code>${escapeHtml(t.tool)}</code></p>
        <details open><summary>Input and result</summary><div class="tool">
          <b>Input, chosen by the LLM</b><pre class="code">${escapeHtml(JSON.stringify(t.args))}</pre>
          <b>Result, from our code</b><pre>${escapeHtml(t.result)}</pre>
        </div></details>`;
    case 'observe':
      return `<p>Sent ${plural(t.count, 'tool result')} back to the LLM</p>`;
    case 'answer':
      return '<p>The LLM needed no more tools and replied</p>';
    default:
      return `<p>No answer after step ${t.step}</p>`;
  }
}

/** Show the steps of a run one at a time, moving along the map. */
async function play(run) {
  const me = ++playing;
  document.querySelectorAll('.stop').forEach(stop => stop.classList.remove('waiting', 'now'));
  const stops = [...run.querySelectorAll('.stop')];
  if (STEP_DELAY) stops.forEach(stop => stop.classList.add('waiting'));

  for (const stop of stops) {
    run.querySelector('.stop.now')?.classList.remove('now');
    stop.classList.remove('waiting');
    stop.classList.add('now');
    markStation(stop.dataset.phase);
    stop.scrollIntoView({ block: 'nearest' });
    await new Promise(done => setTimeout(done, STEP_DELAY));
    if (me !== playing) return;
  }
}

// ----------------------------------------------------------------- memory

function addTurns(question, data) {
  const history = $('history');
  history.querySelector('.empty')?.remove();
  history.append(make('div', 'turn customer', `<b>Customer</b>${escapeHtml(question)}`));
  data.trace.filter(t => t.phase === 'act').forEach(t => history.append(
    make('details', 'turn tool-turn', `<summary>Tool result: ${escapeHtml(t.tool)}</summary>${escapeHtml(t.result)}`)));
  history.append(make('div', 'turn agent', `<b>Agent</b>${escapeHtml(data.answer)}`));
  setBadge('short-count', data.history_length);
}

/** After every answer the server summarises the chat so far into one note. */
async function autoSave(run) {
  const text = run.querySelector('[data-phase="save"] p');
  try {
    const { saved_note } = await api('POST', `/session/${sessionId}/save`);
    text.textContent = saved_note ? `Note for this conversation: ${saved_note}` : 'Long-term memory is already up to date';
    loadNotes();
  } catch (error) {
    text.textContent = `Not saved: ${error.message}. It will try again after the next answer.`;
  }
}

async function loadNotes() {
  const name = customer;
  try {
    const { notes } = await api('GET', `/memory/${name}`);
    if (name !== customer) return;  // the customer changed while we were waiting
    $('notes').replaceChildren(...notes.map(note => {
      const isNew = shownNotes && !shownNotes.includes(note);
      return make('div', `note ${isNew ? 'changed' : ''}`, escapeHtml(note));
    }));
    if (!notes.length) $('notes').append(make('p', 'empty', `No notes about ${name} yet. Send a message and one is saved automatically.`));
    shownNotes = notes;
    setBadge('long-count', notes.length);
    $('clear-notes').disabled = !notes.length;
    disarmClear();
  } catch (error) {
    $('notes').replaceChildren(make('p', 'empty', `Could not load the notes: ${escapeHtml(error.message)}`));
  }
}

function disarmClear() {
  $('clear-notes').classList.remove('armed');
  $('clear-notes').textContent = 'Clear all notes';
}

// --------------------------------------------------------------- sessions

function showEmptySession(message) {
  playing++;  // stops any replay
  markStation(null);
  $('messages').replaceChildren();
  addMessage(message, 'system');
  $('runs').replaceChildren(make('p', 'empty', 'Send a message to follow the agent along the route above.'));
  $('history').replaceChildren(make('p', 'empty', 'Empty. It fills up as you chat, and is forgotten when the session ends.'));
  setBadge('short-count', 0);
}

/** End the session on the server. If that fails we stay in it, so nothing is lost. */
async function startNewSession(nextCustomer) {
  setBusy(true);
  try {
    await api('POST', `/session/${sessionId}/end`, { save_memory: $('memory-toggle').checked });
    sessionId = crypto.randomUUID();
    if (nextCustomer !== customer) shownNotes = null;
    customer = nextCustomer;
    showEmptySession(`New session with ${customer}. Short-term memory is empty; long-term notes are kept.`);
    showSuggestions();
    loadNotes();
  } catch (error) {
    $('customer-select').value = customer;
    addMessage(`The session is still open: ${error.message}`, 'error');
  }
  setBusy(false);
}

// ------------------------------------------------------- tabs and divider

function showTab(name) {
  for (const tab of ['loop', 'short', 'long']) {
    $(`tab-${tab}`).setAttribute('aria-selected', tab === name);
    $(`panel-${tab}`).hidden = tab !== name;
  }
}

function setPanelWidth(percent) {
  percent = Math.min(70, Math.max(35, percent));
  document.documentElement.style.setProperty('--inside-width', `${percent}%`);
  localStorage.setItem('panelWidth', percent);
}

const panelWidth = () => Number(localStorage.getItem('panelWidth')) || 54;

// ----------------------------------------------------------------- events

$('chat-form').onsubmit = event => { event.preventDefault(); send($('msg-input').value); };
$('customer-select').onchange = event => startNewSession(event.target.value);
$('new-session-btn').onclick = () => startNewSession(customer);
for (const tab of ['loop', 'short', 'long']) $(`tab-${tab}`).onclick = () => showTab(tab);

$('note-form').onsubmit = async event => {
  event.preventDefault();
  const note = $('note-input').value.trim();
  if (!note) return;
  try {
    await api('POST', `/memory/${customer}`, { note });
    $('note-input').value = '';
    loadNotes();
  } catch (error) { addMessage(`Note not saved: ${error.message}`, 'error'); }
};

$('clear-notes').onclick = async event => {
  if (!event.target.classList.contains('armed')) {  // first click only asks
    event.target.classList.add('armed');
    event.target.textContent = `Click again to delete ${plural(shownNotes.length, 'note')}`;
    return;
  }
  try {
    await api('DELETE', `/memory/${customer}`);
    loadNotes();
  } catch (error) { addMessage(`Notes not cleared: ${error.message}`, 'error'); }
};
$('clear-notes').onblur = disarmClear;

$('divider').onpointerdown = event => {
  event.target.setPointerCapture(event.pointerId);
  event.target.classList.add('dragging');
};
$('divider').onpointermove = event => {
  if (!event.target.classList.contains('dragging')) return;
  const box = $('main').getBoundingClientRect();
  setPanelWidth((box.right - event.clientX) / box.width * 100);
};
$('divider').onpointerup = $('divider').onpointercancel = event => event.target.classList.remove('dragging');
$('divider').ondblclick = () => setPanelWidth(54);
$('divider').onkeydown = event => {
  const step = { ArrowLeft: 3, ArrowRight: -3 }[event.key];
  if (step) { event.preventDefault(); setPanelWidth(panelWidth() + step); }
};

// ------------------------------------------------------------------ start

async function start() {
  buildMap();
  setPanelWidth(panelWidth());
  showEmptySession('Pick a question below or type your own. The panel on the right shows how the agent finds the answer.');
  setBusy(true);
  try {
    for (const { name, sample_question } of await api('GET', '/customers')) {
      $('customer-select').add(new Option(name, name));
      sampleQuestions[name] = sample_question;
    }
  } catch (error) {
    addMessage(`Could not load the customers: ${error.message}. Check the server, then refresh.`, 'error');
    return;
  }
  customer = $('customer-select').value;
  showSuggestions();
  loadNotes();
  setBusy(false);
}

start();
