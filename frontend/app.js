const uploadDropzone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const uploadStatus = document.getElementById('upload-status');
const guardrailsContainer = document.getElementById('guardrails-container');
const addGuardrailBtn = document.getElementById('add-rule-btn');
const deleteAllBtn = document.getElementById('delete-all-btn');
const searchBar = document.getElementById('search-bar');
const exportAllBtn = document.getElementById('export-all-btn');
const importAllBtn = document.getElementById('import-all-btn');
const importJsonFile = document.getElementById('import-json-file');

const API_BASE = '/api';

['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
    uploadDropzone.addEventListener(eventName, preventDefaults, false);
    document.body.addEventListener(eventName, preventDefaults, false);
});

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

['dragenter', 'dragover'].forEach(eventName => {
    uploadDropzone.addEventListener(eventName, highlight, false);
});

['dragleave', 'drop'].forEach(eventName => {
    uploadDropzone.addEventListener(eventName, unhighlight, false);
});

function highlight(e) {
    uploadDropzone.classList.add('dragover');
}

function unhighlight(e) {
    uploadDropzone.classList.remove('dragover');
}

uploadDropzone.addEventListener('drop', handleDrop, false);
uploadDropzone.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', function() {
    handleFiles(this.files);
});

function handleDrop(e) {
    let dt = e.dataTransfer;
    let files = dt.files;
    handleFiles(files);
}

function handleFiles(files) {
    if (files.length > 0) {
        uploadDocument(files[0]);
    }
}

async function uploadDocument(file) {
    uploadStatus.textContent = "Uploading and parsing guardrails...";
    const formData = new FormData();
    formData.append("file", file);

    try {
        const res = await fetch(`${API_BASE}/upload`, {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        if (res.ok) {
            uploadStatus.textContent = `Successfully extracted ${data.guardrails_created} guardrails!`;
            fetchGuardrails();
        } else {
            uploadStatus.textContent = `Error: ${data.message}`;
        }
    } catch (e) {
        uploadStatus.textContent = "Error communicating with server.";
        console.error(e);
    }
}

async function fetchGuardrails() {
    try {
        const res = await fetch(`${API_BASE}/guardrails`);
        const guardrails = await res.json();
        renderGuardrails(guardrails);
    } catch (e) {
        console.error(e);
    }
}

function renderGuardrails(guardrails) {
    guardrailsContainer.innerHTML = '';
    guardrails.forEach(g => {
        const card = createGuardrailCard(g);
        guardrailsContainer.appendChild(card);
    });
}

function escapeHTML(str) {
    if (!str) return '';
    return str.toString().replace(/[&<>'"]/g, 
        tag => ({
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            "'": '&#39;',
            '"': '&quot;'
        }[tag])
    );
}

function createGuardrailCard(guardrail) {
    const card = document.createElement('div');
    card.className = 'rule-card flex-column';
    card.dataset.id = guardrail.id || '';

    card.innerHTML = `
        <div class="view-mode flex-column" style="flex: 1;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <span class="badge badge-${escapeHTML(guardrail.category || 'General').replace(/\s+/g, '')}">${escapeHTML(guardrail.category || 'General')}</span>
                <span class="enforcement-badge enforcement-${escapeHTML(guardrail.enforcement_level || 'Audit')}">${escapeHTML(guardrail.enforcement_level || 'Audit')}</span>
            </div>
            
            <h3 style="margin-top: 0.5rem; margin-bottom: 0.2rem;">${escapeHTML(guardrail.name || 'New Guardrail')}</h3>
            <p style="font-style: italic; color: #cbd5e1; font-size: 0.85rem; margin-bottom: 1rem;">${escapeHTML(guardrail.intent || 'No intent provided')}</p>
            
            <p style="font-size: 0.9rem;"><strong>Definition:</strong></p>
            <pre style="background: rgba(0,0,0,0.3); padding: 0.5rem; border-radius: 4px; font-size: 0.8rem; margin: 0.2rem 0 1rem 0; color: #a5b4fc; white-space: pre-wrap;">${escapeHTML(guardrail.definition || 'None')}</pre>
            
            <p style="font-size: 0.9rem;"><strong>Business Rules:</strong><br/>${escapeHTML(guardrail.business_rules || 'None')}</p>
            
            <div style="margin-top: auto; padding-top: 1rem;">
                <div style="display: flex; gap: 0.5rem; margin-bottom: 0.5rem;">
                    <span class="scope-badge">🎯 Scope: ${escapeHTML(guardrail.scope || 'Global')}</span>
                </div>
                <div class="source-tag">📄 ${escapeHTML(guardrail.originating_policy_document || 'Manual Entry')}</div>
            </div>
            
            <div class="rule-actions">
                <button class="export-btn">Export</button>
                <button class="edit-btn">Edit</button>
                <button class="delete-btn btn-danger">Delete</button>
            </div>
        </div>
        <div class="edit-mode flex-column" style="display: none; gap: 0.5rem;">
            <div class="edit-form flex-column" style="gap: 0.5rem;">
                <div>
                    <label>Category</label>
                    <input type="text" class="edit-cat" value="${escapeHTML(guardrail.category || '')}" />
                </div>
                <div>
                    <label>Enforcement Level</label>
                    <select class="edit-enf" style="width: 100%; padding: 0.5rem; border-radius: 4px; border: 1px solid var(--border); background: rgba(0,0,0,0.2); color: white;">
                        <option value="Block" ${(guardrail.enforcement_level == 'Block') ? 'selected' : ''}>Block</option>
                        <option value="Warn" ${(guardrail.enforcement_level == 'Warn') ? 'selected' : ''}>Warn</option>
                        <option value="Audit" ${(guardrail.enforcement_level == 'Audit' || !guardrail.enforcement_level) ? 'selected' : ''}>Audit</option>
                    </select>
                </div>
                <div>
                    <label>Scope</label>
                    <input type="text" class="edit-scope" value="${escapeHTML(guardrail.scope || '')}" />
                </div>
                <div>
                    <label>Name</label>
                    <input type="text" class="edit-name" value="${escapeHTML(guardrail.name || '')}" />
                </div>
                <div>
                    <label>Intent</label>
                    <textarea class="edit-intent" rows="2" style="width:100%;">${escapeHTML(guardrail.intent || '')}</textarea>
                </div>
                <div>
                    <label>Definition</label>
                    <textarea class="edit-def" rows="3" style="width:100%;">${escapeHTML(guardrail.definition || '')}</textarea>
                </div>
                <div>
                    <label>Business Rules</label>
                    <textarea class="edit-rules" rows="3" style="width:100%;">${escapeHTML(guardrail.business_rules || '')}</textarea>
                </div>
                <div>
                    <label>Originating Policy Document</label>
                    <input type="text" class="edit-src" value="${escapeHTML(guardrail.originating_policy_document || '')}" />
                </div>
            </div>
            <div class="rule-actions mt-auto" style="margin-top: 1rem;">
                <button class="save-btn btn-primary">Save</button>
                <button class="cancel-btn">Cancel</button>
            </div>
        </div>
    `;

    card.querySelector('.edit-btn').addEventListener('click', () => {
        card.querySelector('.view-mode').style.display = 'none';
        card.querySelector('.edit-mode').style.display = 'flex';
    });

    card.querySelector('.export-btn').addEventListener('click', () => {
        if (guardrail.id) {
            exportSingleGuardrail(guardrail.id, guardrail.name);
        } else {
            alert("Please save this guardrail before exporting.");
        }
    });

    card.querySelector('.cancel-btn').addEventListener('click', () => {
        if (!guardrail.id) {
            card.remove(); 
        } else {
            card.querySelector('.edit-mode').style.display = 'none';
            card.querySelector('.view-mode').style.display = 'flex';
        }
    });

    card.querySelector('.save-btn').addEventListener('click', async () => {
        const payload = {
            category: card.querySelector('.edit-cat').value,
            enforcement_level: card.querySelector('.edit-enf').value,
            scope: card.querySelector('.edit-scope').value,
            name: card.querySelector('.edit-name').value,
            intent: card.querySelector('.edit-intent').value,
            definition: card.querySelector('.edit-def').value,
            business_rules: card.querySelector('.edit-rules').value,
            originating_policy_document: card.querySelector('.edit-src').value
        };

        try {
            let res;
            if (guardrail.id) {
                res = await fetch(`${API_BASE}/guardrails/${guardrail.id}`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
            } else {
                res = await fetch(`${API_BASE}/guardrails`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });
            }
            if (res.ok) {
                fetchGuardrails();
            } else {
                alert("Failed to save.");
            }
        } catch(e) {
            console.error(e);
            alert("Error saving guardrail.");
        }
    });

    card.querySelector('.delete-btn').addEventListener('click', async () => {
        if (!guardrail.id) {
            card.remove(); return;
        }
        if (!confirm("Delete this guardrail?")) return;
        try {
            const res = await fetch(`${API_BASE}/guardrails/${guardrail.id}`, { method: 'DELETE' });
            if(res.ok) {
                fetchGuardrails();
            }
        } catch(e) {
            console.error(e);
        }
    });

    return card;
}

addGuardrailBtn.addEventListener('click', () => {
    const emptyG = createGuardrailCard({ category: 'General', enforcement_level: 'Audit', originating_policy_document: 'Manual', scope: 'Global' });
    guardrailsContainer.appendChild(emptyG);
    emptyG.querySelector('.edit-btn').click(); 
});

deleteAllBtn.addEventListener('click', async () => {
    if (!confirm("Are you absolutely sure you want to delete ALL guardrails? This cannot be undone.")) return;
    try {
        await fetch(`${API_BASE}/guardrails`, { method: 'DELETE' });
        fetchGuardrails();
    } catch(e) {
        console.error(e);
        alert("Failed to delete all guardrails.");
    }
});

searchBar.addEventListener('input', (e) => {
    const query = e.target.value.toLowerCase();
    const cards = guardrailsContainer.querySelectorAll('.rule-card');
    cards.forEach(card => {
        const textToSearch = card.querySelector('.view-mode').innerText.toLowerCase();
        if (textToSearch.includes(query)) {
            card.style.display = 'flex';
        } else {
            card.style.display = 'none';
        }
    });
});

// Export/Import Event Listeners
exportAllBtn.addEventListener('click', exportAllGuardrails);
importAllBtn.addEventListener('click', () => importJsonFile.click());
importJsonFile.addEventListener('change', handleImportFile);

// Export Functions
async function exportSingleGuardrail(guardrailId, guardrailName) {
    try {
        const res = await fetch(`${API_BASE}/guardrails/${guardrailId}/export`);
        if (res.ok) {
            const blob = await res.blob();
            downloadFile(blob, `guardrail_${guardrailName.replace(/\s+/g, '_')}.json`);
        } else {
            alert("Failed to export guardrail.");
        }
    } catch (e) {
        console.error(e);
        alert("Error exporting guardrail.");
    }
}

async function exportAllGuardrails() {
    try {
        const res = await fetch(`${API_BASE}/guardrails/export`);
        if (res.ok) {
            const blob = await res.blob();
            const timestamp = new Date().toISOString().slice(0, 10);
            downloadFile(blob, `guardrails_export_${timestamp}.json`);
        } else {
            alert("Failed to export guardrails.");
        }
    } catch (e) {
        console.error(e);
        alert("Error exporting guardrails.");
    }
}

function downloadFile(blob, filename) {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
}

// Import Functions
async function handleImportFile(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    try {
        // First validate the import
        const formData = new FormData();
        formData.append('file', file);
        
        uploadStatus.textContent = "Validating import file...";
        
        const validationRes = await fetch(`${API_BASE}/guardrails/import/validate`, {
            method: 'POST',
            body: formData
        });
        
        if (!validationRes.ok) {
            const errData = await validationRes.json();
            uploadStatus.textContent = `Validation error: ${errData.message}`;
            importJsonFile.value = '';
            return;
        }
        
        const validationResult = await validationRes.json();
        
        if (validationResult.invalid_count > 0) {
            uploadStatus.textContent = `${validationResult.invalid_count} items failed validation.`;
            showValidationErrors(validationResult.invalid_items);
            importJsonFile.value = '';
            return;
        }
        
        if (validationResult.conflict_count > 0) {
            // Show conflict resolution UI
            showConflictResolutionDialog(validationResult.valid_items, validationResult.conflicts, file);
        } else {
            // No conflicts, proceed with import
            await performImport(validationResult.valid_items, []);
        }
    } catch (e) {
        console.error(e);
        uploadStatus.textContent = "Error during import validation.";
        importJsonFile.value = '';
    }
}

function showValidationErrors(invalidItems) {
    let errorMsg = "The following items have validation errors:\n\n";
    invalidItems.forEach(item => {
        errorMsg += `Item ${item.index + 1}:\n`;
        errorMsg += item.errors.join('\n');
        errorMsg += '\n\n';
    });
    alert(errorMsg);
}

function showConflictResolutionDialog(validItems, conflicts, file) {
    // Create modal
    const modal = document.createElement('div');
    modal.className = 'import-modal-overlay';
    
    let conflictHTML = '<div class="import-modal"><h2>Conflict Resolution</h2>';
    conflictHTML += '<p>The following guardrails already exist. Choose how to handle them:</p>';
    conflictHTML += '<div class="conflict-list">';
    
    conflicts.forEach(conflict => {
        const item = validItems[conflict.index];
        if (!item) return;
        
        conflictHTML += `
            <div class="conflict-item">
                <div class="conflict-name">${escapeHTML(item.item.name)}</div>
                <div class="conflict-actions">
                    <label>
                        <input type="radio" name="decision_${conflict.index}" value="skip" checked />
                        <span>Skip (keep existing)</span>
                    </label>
                    <label>
                        <input type="radio" name="decision_${conflict.index}" value="update" />
                        <span>Update (overwrite)</span>
                    </label>
                </div>
            </div>
        `;
    });
    
    conflictHTML += '</div>';
    conflictHTML += `
        <div class="conflict-actions-bottom">
            <button class="btn-primary" id="confirm-import">Import</button>
            <button class="btn-secondary" id="cancel-import">Cancel</button>
        </div>
    `;
    conflictHTML += '</div>';
    
    modal.innerHTML = conflictHTML;
    document.body.appendChild(modal);
    
    document.getElementById('confirm-import').addEventListener('click', async () => {
        const decisions = conflicts.map(conflict => ({
            index: conflict.index,
            decision: document.querySelector(`input[name="decision_${conflict.index}"]:checked`).value
        }));
        
        document.body.removeChild(modal);
        await performImport(validItems, decisions);
    });
    
    document.getElementById('cancel-import').addEventListener('click', () => {
        document.body.removeChild(modal);
        importJsonFile.value = '';
    });
}

async function performImport(validItems, decisions) {
    try {
        uploadStatus.textContent = "Importing guardrails...";
        
        const requestData = {
            items: validItems.map(v => v.item),
            resolution_decisions: decisions
        };
        
        const endpoint = decisions.length > 0 ? 
            `${API_BASE}/guardrails/import/with-resolution` : 
            `${API_BASE}/guardrails/import`;
        
        const res = await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(requestData)
        });
        
        if (res.ok) {
            const result = await res.json();
            let message = `Import completed! `;
            if (result.created_count > 0) message += `Created: ${result.created_count}. `;
            if (result.updated_count > 0) message += `Updated: ${result.updated_count}. `;
            if (result.skipped_count > 0) message += `Skipped: ${result.skipped_count}. `;
            if (result.error_count > 0) message += `Errors: ${result.error_count}.`;
            
            uploadStatus.textContent = message;
            fetchGuardrails();
        } else {
            uploadStatus.textContent = "Failed to import guardrails.";
        }
    } catch (e) {
        console.error(e);
        uploadStatus.textContent = "Error during import.";
    } finally {
        importJsonFile.value = '';
    }
}

// Run
fetchGuardrails();
