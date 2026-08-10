/**
 * Agentic AI Studio — app.js
 * Handles: theme toggle, tab switching, API calls, graph animation, HITL modal, inspector.
 */

(() => {
  'use strict';

  /* ── DOM refs ─────────────────────────────────────────────── */
  const html       = document.documentElement;
  const btnTheme   = document.getElementById('btn-theme');
  const themeIcon  = document.getElementById('theme-icon');

  const taskInput  = document.getElementById('task-input');
  const btnRun     = document.getElementById('btn-run');
  const btnReset   = document.getElementById('btn-reset');

  const threadLabel = document.getElementById('thread-label');
  const statusDot  = document.getElementById('status-dot');
  const statusText = document.getElementById('status-text');

  const mStatus    = document.getElementById('m-status');
  const mIters     = document.getElementById('m-iters');
  const mScore     = document.getElementById('m-score');

  const logStream  = document.getElementById('log-stream');
  const codeOut    = document.getElementById('code-out');
  const researchOut = document.getElementById('research-out');

  const btnClearLogs = document.getElementById('btn-clear-logs');
  const btnInspector = document.getElementById('btn-inspector');
  const btnCloseInsp = document.getElementById('btn-close-inspector');

  const hitlModal    = document.getElementById('hitl-modal');
  const hitlPreview  = document.getElementById('hitl-preview');
  const hitlFeedback = document.getElementById('hitl-feedback');

  const btnCopyCode  = document.getElementById('btn-copy-code');
  const btnApprove   = document.getElementById('btn-approve');
  const btnReject    = document.getElementById('btn-reject');

  const inspModal    = document.getElementById('inspector-modal');
  const cpList       = document.getElementById('cp-list');
  const cpJson       = document.getElementById('cp-json');

  const artifactTabs = document.getElementById('artifact-tabs');
  const btnPreview   = document.getElementById('btn-preview');
  const previewModal = document.getElementById('preview-modal');
  const btnClosePrev = document.getElementById('btn-close-preview');
  const previewFrame = document.getElementById('preview-frame');

  /* ── App State ────────────────────────────────────────────── */
  let threadId         = null;
  let isRunning        = false;
  let checkpoints      = [];
  let currentArtifacts = null;

  /* ─────────────────────────────────────────────────────────────
     THEME TOGGLE
  ───────────────────────────────────────────────────────────── */
  function initTheme() {
    const saved = localStorage.getItem('ag-theme') || 'dark';
    applyTheme(saved);
  }

  function applyTheme(t) {
    html.setAttribute('data-theme', t);
    themeIcon.className = t === 'dark' ? 'fa-solid fa-moon' : 'fa-solid fa-sun';
    localStorage.setItem('ag-theme', t);
  }

  btnTheme.addEventListener('click', () => {
    const next = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    applyTheme(next);
  });

  /* ─────────────────────────────────────────────────────────────
     TAB SWITCHER
  ───────────────────────────────────────────────────────────── */
  document.querySelectorAll('.tab').forEach(tab => {
    tab.addEventListener('click', () => {
      const paneId = tab.dataset.pane;
      document.querySelectorAll('.tab').forEach(t => {
        t.classList.toggle('active', t === tab);
        t.setAttribute('aria-selected', t === tab ? 'true' : 'false');
      });
      document.querySelectorAll('.tab-pane').forEach(p => {
        p.classList.toggle('active', p.id === paneId);
      });
    });
  });

  /* ─────────────────────────────────────────────────────────────
     PRESET TASKS
  ───────────────────────────────────────────────────────────── */
  document.querySelectorAll('.preset-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      taskInput.value = btn.dataset.task;
      taskInput.focus();
    });
  });

  /* ─────────────────────────────────────────────────────────────
     HEADER STATUS HELPERS
  ───────────────────────────────────────────────────────────── */
  function setStatus(type, label) {
    statusDot.className = `status-dot ${type}`;
    statusText.textContent = label;
  }

  /* ─────────────────────────────────────────────────────────────
     LOG HELPERS
  ───────────────────────────────────────────────────────────── */
  function appendLog(type, message, timeStr) {
    const ts = timeStr || new Date().toLocaleTimeString('en-US', { hour12: false });
    const div = document.createElement('div');
    div.className = `log-entry ${type}`;
    div.innerHTML = `<span class="log-time">${ts}</span><span class="log-msg">${esc(message)}</span>`;
    logStream.appendChild(div);
    logStream.scrollTop = logStream.scrollHeight;
  }

  function clearLogs() {
    logStream.innerHTML = '';
  }

  btnClearLogs.addEventListener('click', clearLogs);

  /* ─────────────────────────────────────────────────────────────
     RUN WORKFLOW
  ───────────────────────────────────────────────────────────── */
  btnRun.addEventListener('click', () => {
    const prompt = taskInput.value.trim();
    if (!prompt) { 
        alert("Please enter a task before running the workflow.");
        taskInput.focus(); 
        return; 
    }
    runWorkflow(prompt);
  });

  taskInput.addEventListener('keydown', e => {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) btnRun.click();
  });

  async function runWorkflow(prompt) {
    if (isRunning) return;
    isRunning = true;

    // UI: loading state
    btnRun.disabled = true;
    btnRun.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Running…';
    setStatus('running', 'Executing…');
    clearLogs();
    resetGraph();
    
    // Clear old outputs to prevent stale preview
    currentArtifacts = null;
    codeOut.textContent = '# Generating...';
    artifactTabs.classList.add('hidden');
    btnPreview.classList.add('hidden');
    btnCopyCode.classList.add('hidden');
    previewFrame.srcdoc = '';

    appendLog('sys', 'Initiating LangGraph StateGraph execution…');

    try {
      const res  = await postJSON('/api/run', { task: prompt, thread_id: threadId });
      threadId   = res.thread_id;
      threadLabel.textContent = threadId;
      renderState(res.state);
    } catch (err) {
      appendLog('sys', `[ERROR] ${err.message}`);
      setStatus('', 'Error');
    } finally {
      isRunning = false;
      btnRun.disabled = false;
      btnRun.innerHTML = '<i class="fa-solid fa-play"></i> Run Workflow';
    }
  }

  /* ─────────────────────────────────────────────────────────────
     RESET
  ───────────────────────────────────────────────────────────── */
  btnReset.addEventListener('click', () => {
    threadId = null;
    threadLabel.textContent = 'No thread';
    clearLogs();
    appendLog('sys', 'State reset — ready for a new workflow.');
    codeOut.textContent     = '# Generated code will appear here…';
    researchOut.textContent = 'Research context will appear here once the Research Agent runs.';
    artifactTabs.classList.add('hidden');
    btnPreview.classList.add('hidden');
    btnCopyCode.classList.add('hidden');
    currentArtifacts = null;
    resetGraph();
    mStatus.textContent = 'IDLE';
    mIters.textContent  = '0 / 3';
    mScore.textContent  = '—';
    setStatus('', 'Ready');
  });

  /* ─────────────────────────────────────────────────────────────
     RENDER STATE
  ───────────────────────────────────────────────────────────── */
  function renderState(state) {
    if (!state) return;

    // Metrics
    mStatus.textContent = (state.status || 'running').toUpperCase();
    mIters.textContent  = `${state.iteration_count ?? 0} / ${state.max_iterations ?? 3}`;
    mScore.textContent  = state.review_score != null ? `${state.review_score}/100` : '—';

    // Outputs
    if (state.research_data)  researchOut.textContent  = state.research_data;

    if (state.artifacts) {
      currentArtifacts = state.artifacts;
      artifactTabs.classList.remove('hidden');
      btnPreview.classList.remove('hidden');
      btnCopyCode.classList.remove('hidden');
      // Render active tab (default index.html)
      const activeTab = artifactTabs.querySelector('.code-tab.active');
      const file = activeTab ? activeTab.dataset.file : 'index.html';
      codeOut.textContent = state.artifacts[file] || '';
    } else if (state.code_output) {
      currentArtifacts = null;
      artifactTabs.classList.add('hidden');
      btnPreview.classList.add('hidden');
      btnCopyCode.classList.remove('hidden');
      codeOut.textContent = state.code_output;
    }

    // Logs from step_history
    if (state.step_history?.length) {
      clearLogs();
      state.step_history.forEach(s =>
        appendLog(s.node, `[${s.node.toUpperCase()}] ${s.summary}`, s.timestamp)
      );
    }

    // Graph highlights
    highlightGraph(state);

    // Header status
    if (state.status === 'waiting_for_approval' || state.status === 'paused') {
      setStatus('paused', 'Awaiting approval');
    } else if (state.status === 'completed') {
      setStatus('', 'Completed');
    } else if (state.status === 'error' || state.status === 'failed') {
      setStatus('', 'Failed');
    } else {
      setStatus('running', 'Running');
    }

    // HITL modal
    if (state.requires_approval || state.status === 'waiting_for_approval' || state.status === 'paused') {
      hitlPreview.textContent = `Reviewer score: ${state.review_score ?? 85}/100. ${state.review_feedback || 'Output meets quality threshold. Confirm to finalise.'}`;
      hitlFeedback.value = '';
      hitlModal.classList.remove('hidden');
      hitlModal.querySelector('#btn-approve').focus();
    }
  }

  /* ─────────────────────────────────────────────────────────────
     GRAPH HIGHLIGHTING
  ───────────────────────────────────────────────────────────── */
  const NODE_IDS = ['node-start', 'node-supervisor', 'node-researcher', 'node-coder', 'node-reviewer', 'node-approval', 'node-end'];

  function resetGraph() {
    NODE_IDS.forEach(id => {
      const el = document.getElementById(id);
      if (el) el.className.baseVal = el.className.baseVal
        .replace(/\bnode-active\b|\bnode-done\b|\bnode-paused\b/g, '').trim();
    });
  }

  function setNodeClass(id, cls) {
    const el = document.getElementById(id);
    if (!el) return;
    const base = el.className.baseVal
      .replace(/\bnode-active\b|\bnode-done\b|\bnode-paused\b/g, '').trim();
    el.className.baseVal = `${base} ${cls}`.trim();
  }

  function highlightGraph(state) {
    resetGraph();

    // Mark completed nodes
    (state.step_history || []).forEach(s => {
      setNodeClass(`node-${s.node}`, 'node-done');
    });

    if (state.status === 'waiting_for_approval' || state.status === 'paused' || state.requires_approval) {
      setNodeClass('node-approval', 'node-paused');
    } else if (state.status === 'completed') {
      setNodeClass('node-end', 'node-done');
    } else {
      const active = state.next_node;
      if (active && active !== 'END') {
        setNodeClass(`node-${active.toLowerCase()}`, 'node-active');
      }
    }
  }

  /* ─────────────────────────────────────────────────────────────
     HITL MODAL
  ───────────────────────────────────────────────────────────── */
  btnApprove.addEventListener('click', () => submitHITL(true));
  btnReject.addEventListener('click',  () => submitHITL(false));

  // Close on backdrop click
  hitlModal.addEventListener('click', e => { if (e.target === hitlModal) { /* keep open intentionally */ } });

  async function submitHITL(approved) {
    if (!threadId) return;
    const feedback = hitlFeedback.value.trim();
    hitlModal.classList.add('hidden');

    appendLog('approval', `Human decision: ${approved ? 'APPROVED' : 'REJECTED'}${feedback ? ` — "${feedback}"` : ''}`);
    setStatus('running', 'Resuming graph…');

    try {
      const res = await postJSON('/api/approve', {
        thread_id: threadId,
        approved,
        human_feedback: feedback || null
      });
      renderState(res.state);
    } catch (err) {
      appendLog('sys', `[ERROR] Resume failed: ${err.message}`);
      setStatus('', 'Error');
    }
  }

  /* ─────────────────────────────────────────────────────────────
     STATE INSPECTOR MODAL
  ───────────────────────────────────────────────────────────── */
  btnInspector.addEventListener('click', async () => {
    if (!threadId) {
      appendLog('sys', 'Run a workflow first to use the State Inspector.');
      return;
    }
    await loadHistory();
    inspModal.classList.remove('hidden');
  });

  btnCloseInsp.addEventListener('click', () => inspModal.classList.add('hidden'));

  inspModal.addEventListener('click', e => {
    if (e.target === inspModal) inspModal.classList.add('hidden');
  });

  async function loadHistory() {
    try {
      const data = await getJSON(`/api/history/${threadId}`);
      checkpoints = data.checkpoints || [];
      cpList.innerHTML = '';

      if (!checkpoints.length) {
        cpList.innerHTML = '<li class="cp-item" style="cursor:default;pointer-events:none">No checkpoints yet</li>';
        cpJson.textContent = '{}';
        return;
      }

      checkpoints.forEach((cp, i) => {
        const li = document.createElement('li');
        li.className = `cp-item${i === 0 ? ' active' : ''}`;
        li.textContent = `Step ${i + 1}: ${cp.values?.current_step || '—'}`;
        li.addEventListener('click', () => {
          cpList.querySelectorAll('.cp-item').forEach(x => x.classList.remove('active'));
          li.classList.add('active');
          cpJson.textContent = JSON.stringify(cp.values, null, 2);
        });
        cpList.appendChild(li);
      });

      cpJson.textContent = JSON.stringify(checkpoints[0].values, null, 2);
    } catch (err) {
      cpJson.textContent = `Error loading history: ${err.message}`;
    }
  }

  /* ─────────────────────────────────────────────────────────────
     UTILS
  ───────────────────────────────────────────────────────────── */
  async function postJSON(url, body) {
    const res = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
    return data;
  }

  async function getJSON(url) {
    const res = await fetch(url);
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
    return data;
  }

  function esc(s) {
    return String(s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  /* ─────────────────────────────────────────────────────────────
     ARTIFACT & PREVIEW MODAL
  ───────────────────────────────────────────────────────────── */
  document.querySelectorAll('.code-tab').forEach(tab => {
    tab.addEventListener('click', () => {
      document.querySelectorAll('.code-tab').forEach(t => t.classList.remove('active'));
      tab.classList.add('active');
      if (currentArtifacts) {
        codeOut.textContent = currentArtifacts[tab.dataset.file] || '';
      }
    });
  });

  btnPreview.addEventListener('click', () => {
    if (!currentArtifacts) return;
    
    // Safety check - require html/css/js
    const html = currentArtifacts['index.html'] || '';
    const css = currentArtifacts['style.css'] || '';
    const js = currentArtifacts['script.js'] || '';
    
    // Safely inject CSS and JS while preserving the original HTML structure (especially <meta name="viewport">)
    let combined = html;
    
    if (/<\/head>/i.test(combined)) {
      combined = combined.replace(/<\/head>/i, () => `\n<style>\n${css}\n</style>\n</head>`);
    } else {
      combined = `<style>\n${css}\n</style>\n` + combined;
    }
    
    if (/<\/body>/i.test(combined)) {
      combined = combined.replace(/<\/body>/i, () => `\n<script>\n${js}\n<\/script>\n</body>`);
    } else {
      combined += `\n<script>\n${js}\n<\/script>\n`;
    }
    
    previewFrame.srcdoc = combined;
    previewModal.classList.remove('hidden');
  });

  btnClosePrev.addEventListener('click', () => {
    previewModal.classList.add('hidden');
    previewFrame.srcdoc = ''; // Clear for security
  });

  // COPY CODE
  btnCopyCode.addEventListener('click', () => {
    const text = codeOut.textContent;
    if (text) {
      navigator.clipboard.writeText(text).then(() => {
        const orig = btnCopyCode.innerHTML;
        btnCopyCode.innerHTML = '<i class="fa-solid fa-check"></i> Copied!';
        setTimeout(() => { btnCopyCode.innerHTML = orig; }, 2000);
      });
    }
  });

  previewModal.addEventListener('click', e => {
    if (e.target === previewModal) previewModal.classList.add('hidden');
  });

  /* ─────────────────────────────────────────────────────────────
     INIT
  ───────────────────────────────────────────────────────────── */
  initTheme();

})();
