// SOTE AI Dispatcher Dashboard
// API key is NEVER hardcoded. It is entered by the dispatcher and stored
// in module-level variables for the browser session only.
// Do NOT add any API key values to this file.

const SoteConfig = {
  apiBaseUrl: 'http://localhost:8000',
  apiKey: '', 
  dispatcherId: 'DISPATCHER_001',
  apiVersion: 'v1'
};

const AppState = {
  currentRecommendation: null,
  currentDecision: null,
  isLoading: false
};

// --- Initialization ---

document.addEventListener('DOMContentLoaded', initApp);

function initApp() {
  document.getElementById('configForm').addEventListener('submit', saveConfig);
  document.getElementById('btnDemoLocation').addEventListener('click', useDemoLocation);
  document.getElementById('btnDemoScenario').addEventListener('click', loadDemoScenario);
  document.getElementById('emergencyForm').addEventListener('submit', submitEmergency);
  document.getElementById('btnApprove').addEventListener('click', approveRecommendation);
  document.getElementById('btnOverride').addEventListener('click', openOverrideModal);
  
  const overrideReasonInput = document.getElementById('overrideReason');
  overrideReasonInput.addEventListener('input', () => {
    const len = overrideReasonInput.value.trim().length;
    document.getElementById('charCount').textContent = `${len}/10 min characters`;
  });
  
  document.getElementById('btnSubmitOverride').addEventListener('click', submitOverride);

  // Check health on load if config allows
  if (SoteConfig.apiBaseUrl) {
    checkApiHealth();
  }
}

async function checkApiHealth() {
  try {
    const res = await fetch(`${SoteConfig.apiBaseUrl}/api/${SoteConfig.apiVersion}/health`);
    const dot = document.getElementById('connectionDot');
    const text = document.getElementById('connectionText');
    if (res.ok) {
      dot.classList.add('connected');
      text.textContent = 'Connected';
    } else {
      dot.classList.remove('connected');
      text.textContent = 'Error';
    }
  } catch (err) {
    const dot = document.getElementById('connectionDot');
    const text = document.getElementById('connectionText');
    dot.classList.remove('connected');
    text.textContent = 'Offline';
  }
}

function saveConfig(e) {
  e.preventDefault();
  SoteConfig.apiBaseUrl = document.getElementById('apiUrl').value.trim();
  SoteConfig.apiKey = document.getElementById('apiKey').value.trim();
  SoteConfig.dispatcherId = document.getElementById('dispatcherId').value.trim() || 'DISPATCHER_001';
  
  document.getElementById('headerDispatcherId').textContent = SoteConfig.dispatcherId;
  
  // Collapse config panel
  const bsCollapse = new bootstrap.Collapse(document.getElementById('configBody'), {toggle: false});
  bsCollapse.hide();
  
  checkApiHealth();
}

function loadDemoScenario() {
  document.getElementById('f_type').value = 'CARDIAC';
  document.getElementById('f_severity').value = 'CRITICAL';
  document.getElementById('f_symptoms').value = 'chest pain, shortness of breath';
  document.getElementById('f_age').value = '65';
  document.getElementById('f_consciousness').value = 'CONSCIOUS';
  document.getElementById('f_bleeding').checked = false;
  document.getElementById('f_accident').checked = false;
  document.getElementById('f_breathing').checked = true;
  document.getElementById('f_chestpain').checked = true;
  useDemoLocation();
}

function useDemoLocation() {
  document.getElementById('f_lat').value = '-1.286389';
  document.getElementById('f_lon').value = '36.817223';
}

// --- API Helpers ---

function escapeHtml(str) {
  if (str === null || str === undefined) return '';
  const p = document.createElement('p');
  p.appendChild(document.createTextNode(str));
  return p.innerHTML;
}

function formatETA(minutes) {
  if (minutes == null) return "N/A";
  return parseFloat(minutes).toFixed(1) + " min";
}

function getPriorityColor(priorityClass) {
  switch(String(priorityClass).toUpperCase()) {
    case 'CRITICAL': return 'var(--priority-critical)';
    case 'HIGH': return 'var(--priority-high)';
    case 'MEDIUM': return 'var(--priority-medium)';
    case 'LOW': return 'var(--priority-low)';
    default: return '#6c757d';
  }
}

function getStatusBadgeClass(status) {
  const s = String(status).toLowerCase();
  if (s === 'available') return 'badge-status-available';
  if (s === 'dispatched') return 'badge-status-dispatched';
  if (s === 'busy') return 'badge-status-busy';
  if (s === 'maintenance') return 'badge-status-maintenance';
  if (s === 'offline') return 'badge-status-offline';
  return 'bg-secondary';
}

function showLoading(buttonId, spinnerId) {
  const btn = document.getElementById(buttonId);
  const spin = document.getElementById(spinnerId);
  if(btn) btn.disabled = true;
  if(spin) spin.classList.remove('d-none');
}

function hideLoading(buttonId, spinnerId) {
  const btn = document.getElementById(buttonId);
  const spin = document.getElementById(spinnerId);
  if(btn) btn.disabled = false;
  if(spin) spin.classList.add('d-none');
}

function showError(message) {
  const err = document.getElementById('globalError');
  err.textContent = message;
  err.classList.remove('d-none');
  window.scrollTo(0,0);
}

function hideError() {
  document.getElementById('globalError').classList.add('d-none');
}

async function apiCall(method, path, body = null, requiresAuth = true) {
  hideError();
  const url = `${SoteConfig.apiBaseUrl}${path}`;
  const headers = {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
  };
  
  if (requiresAuth) {
    if (!SoteConfig.apiKey) {
      throw new Error("API Key is missing. Please configure it in the Connection Settings.");
    }
    headers['X-API-Key'] = SoteConfig.apiKey;
  }

  const options = { method, headers };
  if (body) {
    options.body = JSON.stringify(body);
  }

  try {
    const res = await fetch(url, options);
    if (!res.ok) {
      let errorMsg = `HTTP Error ${res.status}`;
      try {
        const errData = await res.json();
        if (errData.detail) errorMsg += `: ${errData.detail}`;
      } catch (e) {}
      throw new Error(errorMsg);
    }
    return await res.json();
  } catch (err) {
    showError(err.message);
    throw err;
  }
}

// --- Main Flows ---

async function submitEmergency(e) {
  e.preventDefault();
  
  const reqBody = buildRecommendRequest();
  
  showLoading('btnRecommend', 'recommendSpinner');
  document.getElementById('recommendationPanel').classList.add('d-none');
  
  try {
    const data = await callRecommendApi(reqBody);
    AppState.currentRecommendation = data;
    AppState.currentDecision = null;
    displayRecommendation(data);
  } catch (err) {
    console.error(err);
  } finally {
    hideLoading('btnRecommend', 'recommendSpinner');
  }
}

function buildRecommendRequest() {
  const age = document.getElementById('f_age').value;
  return {
    emergency: {
      emergency_type: document.getElementById('f_type').value,
      severity: document.getElementById('f_severity').value,
      symptoms: document.getElementById('f_symptoms').value.split(',').map(s => s.trim()).filter(s=>s),
      patient_age: age ? parseInt(age) : null,
      consciousness_status: document.getElementById('f_consciousness').value,
      is_bleeding: document.getElementById('f_bleeding').checked,
      is_accident: document.getElementById('f_accident').checked,
      breathing_difficulty: document.getElementById('f_breathing').checked,
      chest_pain: document.getElementById('f_chestpain').checked,
      latitude: parseFloat(document.getElementById('f_lat').value),
      longitude: parseFloat(document.getElementById('f_lon').value),
      timestamp: new Date().toISOString()
    }
  };
}

async function callRecommendApi(requestBody) {
  return await apiCall('POST', `/api/${SoteConfig.apiVersion}/dispatch/recommend`, requestBody);
}

function displayRecommendation(data) {
  document.getElementById('recommendationPanel').classList.remove('d-none');
  
  // Reset Action buttons and Audit
  document.getElementById('actionButtonsGroup').classList.remove('d-none');
  document.getElementById('auditPanel').classList.add('d-none');
  document.getElementById('btnApprove').disabled = false;
  document.getElementById('btnOverride').disabled = false;
  
  displayPriorityBadge(data.priority_class);
  displayFallbackWarning(data);
  displaySelectedAmbulance(data.selected_ambulance, data.priority_class);
  displayExplanation(data.explanation);
  displayAlternatives(data.alternatives);
  displayRejected(data.rejected_candidates);
  populateOverrideModal(data.alternatives, data.selected_ambulance);
  
  // Tech Details
  const techList = document.getElementById('techList');
  techList.innerHTML = `
    <li><strong>Request ID:</strong> ${escapeHtml(data.request_id)}</li>
    <li><strong>Recommendation ID:</strong> ${escapeHtml(data.recommendation_id)}</li>
    <li><strong>Fallback Used:</strong> ${data.metadata.fallback_used}</li>
    <li><strong>Routing Status:</strong> ${escapeHtml(data.metadata.routing_status)}</li>
    <li><strong>Data Source:</strong> SYNTHETIC_DEMO_DATA</li>
    <li><strong>Models:</strong> Priority (${escapeHtml(data.metadata.model_versions.priority_model)}), ETA (${escapeHtml(data.metadata.model_versions.eta_model)})</li>
  `;
}

function displayPriorityBadge(priority) {
  const badge = document.getElementById('priorityBadge');
  badge.textContent = priority;
  badge.className = 'badge rounded-pill fs-5 px-4 py-2 text-white';
  
  const priorityColor = getPriorityColor(priority);
  badge.style.backgroundColor = priorityColor;
  
  if(priority === 'CRITICAL') {
    badge.classList.add('pulse-critical');
  }
}

function displayFallbackWarning(data) {
  const fw = document.getElementById('fallbackWarning');
  if (data.metadata && data.metadata.fallback_used) {
    fw.classList.remove('d-none');
    document.getElementById('fallbackReason').textContent = escapeHtml(data.metadata.fallback_reason || 'ML service unavailable');
  } else {
    fw.classList.add('d-none');
  }
}

function displaySelectedAmbulance(sel, priority) {
  if(!sel) return;
  const card = document.getElementById('selectedAmbulanceCard');
  card.className = 'card shadow border-0 mb-4';
  
  const priorityLower = String(priority).toLowerCase();
  card.classList.add(`priority-${priorityLower}-border`);
  
  document.getElementById('selId').textContent = escapeHtml(sel.ambulance_id);
  
  const statBadge = document.getElementById('selStatus');
  statBadge.textContent = escapeHtml(sel.status);
  statBadge.className = 'badge ' + getStatusBadgeClass(sel.status);
  
  document.getElementById('selEta').textContent = formatETA(sel.estimated_eta_minutes);
  document.getElementById('selDist').textContent = parseFloat(sel.distance_km).toFixed(2) + ' km';
  
  const caps = document.getElementById('selCapabilities');
  caps.innerHTML = sel.capabilities.map(c => `<span class="badge bg-secondary me-1">${escapeHtml(c)}</span>`).join('');
  
  const scorePercent = Math.round(sel.score * 100);
  document.getElementById('selScoreBar').style.width = scorePercent + '%';
  document.getElementById('selScoreText').textContent = scorePercent + '%';
  
  const reasons = document.getElementById('selReasons');
  reasons.innerHTML = sel.reasons_for_selection.map(r => `<li>${escapeHtml(r)}</li>`).join('');
}

function displayExplanation(exp) {
  if(!exp) return;
  document.getElementById('expSummary').textContent = escapeHtml(exp.summary);
  const tbody = document.getElementById('expTableBody');
  tbody.innerHTML = '';
  
  exp.factors.forEach(f => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td>${escapeHtml(f.factor)}</td>
      <td>${escapeHtml(String(f.value))}</td>
      <td>${parseFloat(f.weight).toFixed(2)}</td>
      <td>${escapeHtml(f.contribution)}</td>
    `;
    tbody.appendChild(tr);
  });
}

function displayAlternatives(alts) {
  const list = document.getElementById('altList');
  list.innerHTML = '';
  if(!alts || alts.length === 0) {
    list.innerHTML = '<li class="list-group-item text-muted small">No alternatives available.</li>';
    return;
  }
  
  alts.forEach(alt => {
    const li = document.createElement('li');
    li.className = 'list-group-item py-3';
    li.innerHTML = `
      <div class="d-flex justify-content-between align-items-center mb-1">
        <strong>#${alt.rank} - ${escapeHtml(alt.ambulance_id)}</strong>
        <span class="badge bg-info text-dark">${formatETA(alt.estimated_eta_minutes)}</span>
      </div>
      <div class="small text-muted mb-1">Score: ${Math.round(alt.score * 100)}% | Dist: ${parseFloat(alt.distance_km).toFixed(2)} km</div>
      <div class="small text-danger fst-italic">${escapeHtml(alt.reason_for_lower_ranking)}</div>
    `;
    list.appendChild(li);
  });
}

function displayRejected(rejs) {
  const list = document.getElementById('rejectedList');
  list.innerHTML = '';
  if(!rejs || rejs.length === 0) {
    list.innerHTML = '<li class="list-group-item text-muted small">No candidates were explicitly rejected.</li>';
    return;
  }
  
  rejs.forEach(rej => {
    const li = document.createElement('li');
    li.className = 'list-group-item py-2';
    li.innerHTML = `
      <div class="d-flex justify-content-between">
        <span class="fw-semibold">${escapeHtml(rej.ambulance_id)}</span>
      </div>
      <div class="small text-muted">
        ${rej.rejection_reasons.map(r => escapeHtml(r)).join(', ')}
      </div>
    `;
    list.appendChild(li);
  });
}

function populateOverrideModal(alts, selected) {
  const select = document.getElementById('overrideAmbulanceId');
  select.innerHTML = '';
  
  if (alts) {
    alts.forEach(alt => {
      const opt = document.createElement('option');
      opt.value = alt.ambulance_id;
      opt.textContent = `${alt.ambulance_id} (ETA: ${formatETA(alt.estimated_eta_minutes)})`;
      select.appendChild(opt);
    });
  }
  document.getElementById('overrideReason').value = '';
  document.getElementById('charCount').textContent = '0/10 min characters';
}

async function approveRecommendation() {
  if(!AppState.currentRecommendation) return;
  
  const recId = AppState.currentRecommendation.recommendation_id;
  
  if(!confirm("Are you sure you want to approve this dispatch?")) return;
  
  showLoading('btnApprove', 'approveSpinner');
  document.getElementById('btnOverride').disabled = true;
  
  try {
    const body = {
      recommendation_id: recId,
      dispatcher_id: SoteConfig.dispatcherId
    };
    
    const res = await apiCall('POST', `/api/${SoteConfig.apiVersion}/dispatch/approve`, body);
    displayDecisionResult(res, 'APPROVED');
  } catch(e) {
    console.error(e);
    document.getElementById('btnOverride').disabled = false;
  } finally {
    hideLoading('btnApprove', 'approveSpinner');
  }
}

function openOverrideModal() {
  const modal = new bootstrap.Modal(document.getElementById('overrideModal'));
  modal.show();
}

async function submitOverride() {
  const reason = document.getElementById('overrideReason').value.trim();
  if (reason.length < 10) {
    alert("Please provide a valid reason for the override (minimum 10 characters).");
    return;
  }
  
  const overrideAmbId = document.getElementById('overrideAmbulanceId').value;
  if (!overrideAmbId) {
    alert("Please select an alternative ambulance.");
    return;
  }
  
  const recId = AppState.currentRecommendation.recommendation_id;
  
  const btn = document.getElementById('btnSubmitOverride');
  btn.disabled = true;
  btn.textContent = 'Submitting...';
  
  try {
    const body = {
      recommendation_id: recId,
      override_ambulance_id: overrideAmbId,
      override_reason: reason,
      dispatcher_id: SoteConfig.dispatcherId
    };
    
    const res = await apiCall('POST', `/api/${SoteConfig.apiVersion}/dispatch/override`, body);
    
    bootstrap.Modal.getInstance(document.getElementById('overrideModal')).hide();
    
    displayDecisionResult(res, 'OVERRIDDEN');
  } catch(e) {
    console.error(e);
  } finally {
    btn.disabled = false;
    btn.textContent = 'Submit Override';
  }
}

function displayDecisionResult(decisionData, action) {
  document.getElementById('actionButtonsGroup').classList.add('d-none');
  
  const auditPanel = document.getElementById('auditPanel');
  auditPanel.classList.remove('d-none');
  
  const badge = document.getElementById('auditDecision');
  badge.textContent = action;
  badge.className = action === 'APPROVED' ? 'badge bg-success' : 'badge bg-warning text-dark';
  
  document.getElementById('auditTime').textContent = decisionData.action_timestamp || new Date().toISOString();
  document.getElementById('auditRecId').textContent = decisionData.recommendation_id || '-';
  document.getElementById('auditReqId').textContent = AppState.currentRecommendation.request_id || '-';
}
