const Operations={dupResults:[],junkResults:[],corrResults:[],orgResults:[],selectedDupFiles:new Set(),selectedJunkFiles:new Set(),selectedCorrFiles:new Set(),

// ===== DUPLICATES =====
async scanDuplicates(){
    const p=document.getElementById('dup-path').value.trim();
    if(!p){Utils.showToast('Enter a path','warning');return}
    const rec=document.getElementById('dup-recursive').checked;
    Utils.showLoading('Scanning for duplicates...');
    try{
        const d=await API.scanDuplicates(p,rec);
        Utils.hideLoading();
        this.dupResults=d.groups||[];
        this.renderDupStats(d.stats);
        this.renderDupResults(d.groups);
        Utils.showToast(`Found ${d.stats.groups} duplicate groups`,'info');
    }catch(e){Utils.hideLoading();Utils.showToast('Scan failed','error')}
},

renderDupStats(s){
    const el=document.getElementById('dup-stats');
    el.style.display='grid';
    el.innerHTML=`
        <div class="scan-stat"><span class="material-icons-round" style="color:var(--blue)">content_copy</span><div class="scan-stat-info"><span class="scan-stat-value">${s.groups}</span><span class="scan-stat-label">Duplicate Groups</span></div></div>
        <div class="scan-stat"><span class="material-icons-round" style="color:var(--orange)">file_copy</span><div class="scan-stat-info"><span class="scan-stat-value">${s.duplicate_files}</span><span class="scan-stat-label">Duplicate Files</span></div></div>
        <div class="scan-stat"><span class="material-icons-round" style="color:var(--red)">disc_full</span><div class="scan-stat-info"><span class="scan-stat-value">${Utils.formatSize(s.wasted_space)}</span><span class="scan-stat-label">Wasted Space</span></div></div>`;
},

/** Sort files in a group: oldest first (original), newest last (copies). */
_sortDupGroup(files){
    return [...files].sort((a,b)=>{
        const da=a.created||a.modified||'';
        const db=b.created||b.modified||'';
        return new Date(da)-new Date(db); // oldest first
    });
},

renderDupResults(groups){
    const c=document.getElementById('dup-results');
    if(!groups.length){
        c.innerHTML='<div class="empty-state"><span class="material-icons-round">check_circle</span><p>No duplicates found!</p></div>';
        return;
    }

    // Action bar with Select All Duplicates
    let h=`<div class="action-bar">
        <div class="action-bar-left">
            <button class="btn btn-primary btn-sm" onclick="Operations.selectAllDupCopies()" id="btn-select-all-dups" title="Auto-select all newer copies, keeping the oldest original">
                <span class="material-icons-round">select_all</span> Select All Copies
            </button>
            <button class="btn btn-outline btn-sm" onclick="Operations.clearDupSelection()">
                <span class="material-icons-round">deselect</span> Clear Selection
            </button>
            <span class="selected-count" id="dup-selected-count">0 selected</span>
        </div>
        <div class="action-bar-right">
            <button class="btn btn-danger btn-sm" onclick="Operations.deleteSelectedDups()">
                <span class="material-icons-round">delete</span> Delete Selected
            </button>
        </div>
    </div>`;

    // Render each group with sorted files and ORIGINAL/COPY labels
    h+=groups.map((g,gi)=>{
        const sorted=this._sortDupGroup(g.files);
        return `<div class="result-group" id="dup-group-${gi}">
            <div class="result-group-header">
                <div class="result-group-title">
                    <span class="material-icons-round" style="color:var(--orange)">file_copy</span>
                    ${g.count} identical files
                    <span class="tag tag-red">${Utils.formatSize(g.wasted_space)} wasted</span>
                </div>
                <div style="display:flex;gap:8px;align-items:center">
                    <button class="btn btn-outline btn-sm" onclick="Operations.selectGroupCopies(${gi})" title="Select copies in this group (keep original)">
                        <span class="material-icons-round">checklist</span> Select Copies
                    </button>
                    <div class="result-group-meta">Hash: ${g.hash.substring(0,12)}...</div>
                </div>
            </div>
            <div class="result-group-files">
                ${sorted.map((f,fi)=>{
                    const isOriginal = fi === 0;
                    const escapedPath = f.path.replace(/\\/g,'\\\\').replace(/'/g,"\\'");
                    const tagClass = isOriginal ? 'tag-green' : 'tag-orange';
                    const tagLabel = isOriginal ? 'ORIGINAL' : 'COPY';
                    const dateInfo = f.created ? Utils.formatDate(f.created) : (f.modified ? Utils.formatDate(f.modified) : '');
                    return `<div class="result-file ${isOriginal ? 'dup-original' : 'dup-copy'}" data-group="${gi}" data-is-copy="${!isOriginal}">
                        <input type="checkbox" data-dup-path="${f.path}" data-group-idx="${gi}" data-is-original="${isOriginal}" onchange="Operations.toggleDupFile('${escapedPath}')">
                        <div class="result-file-info">
                            <div class="result-file-name">
                                ${f.name}
                                <span class="tag ${tagClass}">${tagLabel}</span>
                            </div>
                            <div class="result-file-path" title="${f.path}">${f.path}</div>
                            <div class="result-file-path" style="color:var(--text-dim)">${dateInfo ? 'Created: ' + dateInfo : ''}</div>
                        </div>
                        <div class="result-file-size">${Utils.formatSize(f.size||0)}</div>
                    </div>`;
                }).join('')}
            </div>
        </div>`;
    }).join('');

    h+=`<div style="padding:12px 16px;background:var(--bg-glass);border:1px solid var(--border);border-radius:var(--radius-sm);margin-top:12px;font-size:0.8rem;color:var(--text-muted);display:flex;align-items:center;gap:8px">
        <span class="material-icons-round" style="font-size:16px;color:var(--accent)">info</span>
        <strong>Tip:</strong> "Select All Copies" auto-picks newer duplicate copies for deletion while keeping the oldest original in each group.
    </div>`;

    c.innerHTML=h;
},

/** Select all COPY files across all groups (keep originals). */
selectAllDupCopies(){
    this.selectedDupFiles.clear();
    document.querySelectorAll('[data-dup-path]').forEach(cb=>{
        const isOriginal = cb.dataset.isOriginal === 'true';
        if(!isOriginal){
            cb.checked=true;
            this.selectedDupFiles.add(cb.dataset.dupPath);
        } else {
            cb.checked=false;
        }
    });
    this._updateDupCount();
    Utils.showToast(`Selected ${this.selectedDupFiles.size} duplicate copies (originals preserved)`, 'info');
},

/** Select copies within a single group. */
selectGroupCopies(groupIdx){
    document.querySelectorAll(`[data-group-idx="${groupIdx}"]`).forEach(cb=>{
        const isOriginal = cb.dataset.isOriginal === 'true';
        if(!isOriginal){
            cb.checked=true;
            this.selectedDupFiles.add(cb.dataset.dupPath);
        } else {
            cb.checked=false;
            this.selectedDupFiles.delete(cb.dataset.dupPath);
        }
    });
    this._updateDupCount();
},

/** Clear all duplicate selections. */
clearDupSelection(){
    this.selectedDupFiles.clear();
    document.querySelectorAll('[data-dup-path]').forEach(cb=>cb.checked=false);
    this._updateDupCount();
},

toggleDupFile(p){
    if(this.selectedDupFiles.has(p)) this.selectedDupFiles.delete(p);
    else this.selectedDupFiles.add(p);
    this._updateDupCount();
},

_updateDupCount(){
    const el=document.getElementById('dup-selected-count');
    if(el) el.textContent=this.selectedDupFiles.size+' selected';
},

async deleteSelectedDups(){
    if(!this.selectedDupFiles.size){Utils.showToast('Select files to delete','warning');return}
    const f=Array.from(this.selectedDupFiles);
    if(!confirm(`Delete ${f.length} duplicate copy/copies? Originals will be preserved.`)) return;
    Utils.showLoading('Deleting duplicates...');
    try{
        const r=await API.deleteFiles(f);
        Utils.hideLoading();
        Utils.showToast(`Deleted ${r.deleted_count} duplicate copies`,'success');
        this.selectedDupFiles.clear();
        this.scanDuplicates();
    }catch(e){Utils.hideLoading();Utils.showToast('Delete failed','error')}
},

// ===== JUNK FILES =====
async scanJunk(){
    const p=document.getElementById('junk-path').value.trim();
    if(!p){Utils.showToast('Enter a path','warning');return}
    const days=parseInt(document.getElementById('junk-days').value)||90;
    Utils.showLoading('Scanning for junk...');
    try{
        const d=await API.scanJunk(p,days);
        Utils.hideLoading();
        this.junkResults=d.files||[];
        this.renderJunkStats(d.stats);
        this.renderJunkResults(d.files);
        Utils.showToast(`Found ${d.stats.total_files} junk files`,'info');
    }catch(e){Utils.hideLoading();Utils.showToast('Scan failed','error')}
},

renderJunkStats(s){
    const el=document.getElementById('junk-stats');
    el.style.display='grid';
    const cats=s.by_category||{};
    el.innerHTML=`
        <div class="scan-stat"><span class="material-icons-round" style="color:var(--orange)">delete_sweep</span><div class="scan-stat-info"><span class="scan-stat-value">${s.total_files}</span><span class="scan-stat-label">Junk Files</span></div></div>
        <div class="scan-stat"><span class="material-icons-round" style="color:var(--red)">disc_full</span><div class="scan-stat-info"><span class="scan-stat-value">${Utils.formatSize(s.total_size)}</span><span class="scan-stat-label">Recoverable Space</span></div></div>
        <div class="scan-stat"><span class="material-icons-round" style="color:var(--purple)">schedule</span><div class="scan-stat-info"><span class="scan-stat-value">${(cats.stale||{}).count||0}</span><span class="scan-stat-label">Stale Files</span></div></div>
        <div class="scan-stat"><span class="material-icons-round" style="color:var(--blue)">temp_preferences_custom</span><div class="scan-stat-info"><span class="scan-stat-value">${(cats.temp||{}).count||0}</span><span class="scan-stat-label">Temp Files</span></div></div>`;
},

renderJunkResults(files){
    const c=document.getElementById('junk-results');
    if(!files.length){c.innerHTML='<div class="empty-state"><span class="material-icons-round">check_circle</span><p>No junk files found!</p></div>';return}
    let h=`<div class="action-bar"><div class="action-bar-left"><label class="checkbox-label"><input type="checkbox" onchange="Operations.selectAllJunk(this.checked)"><span>Select All</span></label><span class="selected-count" id="junk-selected-count">0 selected</span></div><div class="action-bar-right"><button class="btn btn-danger btn-sm" onclick="Operations.deleteSelectedJunk()"><span class="material-icons-round">delete</span> Delete Selected</button></div></div>`;
    h+=files.slice(0,200).map(f=>{
        const ct=f.category==='stale'?'tag-orange':f.category==='temp'?'tag-blue':f.category==='empty'?'tag-red':'tag-purple';
        return `<div class="result-file" style="border-bottom:1px solid var(--border)"><input type="checkbox" data-junk-path="${f.path}" onchange="Operations.toggleJunkFile('${f.path.replace(/\\/g,'\\\\').replace(/'/g,"\\'")}')"><div class="result-file-info"><div class="result-file-name">${f.name} <span class="tag ${ct}">${f.category}</span></div><div class="result-file-path" title="${f.path}">${f.path}</div><div class="result-file-path">${(f.reasons||[]).join(' · ')}</div></div><div class="result-file-size">${Utils.formatSize(f.size||0)}</div></div>`;
    }).join('');
    if(files.length>200) h+=`<div style="padding:12px;color:var(--text-muted);text-align:center">...and ${files.length-200} more files</div>`;
    c.innerHTML=h;
},

toggleJunkFile(p){this.selectedJunkFiles.has(p)?this.selectedJunkFiles.delete(p):this.selectedJunkFiles.add(p);const el=document.getElementById('junk-selected-count');if(el)el.textContent=this.selectedJunkFiles.size+' selected'},

selectAllJunk(ch){this.selectedJunkFiles.clear();document.querySelectorAll('[data-junk-path]').forEach(cb=>{cb.checked=ch;if(ch)this.selectedJunkFiles.add(cb.dataset.junkPath)});const el=document.getElementById('junk-selected-count');if(el)el.textContent=this.selectedJunkFiles.size+' selected'},

async deleteSelectedJunk(){
    if(!this.selectedJunkFiles.size){Utils.showToast('Select files','warning');return}
    const f=Array.from(this.selectedJunkFiles);
    if(!confirm(`Delete ${f.length} junk file(s)?`))return;
    Utils.showLoading('Cleaning...');
    try{const r=await API.deleteFiles(f);Utils.hideLoading();Utils.showToast(`Deleted ${r.deleted_count} files`,'success');this.selectedJunkFiles.clear();this.scanJunk()}catch(e){Utils.hideLoading();Utils.showToast('Delete failed','error')}
},

// ===== CORRUPTED FILES =====
async scanCorrupted(){
    const p=document.getElementById('corr-path').value.trim();
    if(!p){Utils.showToast('Enter a path','warning');return}
    Utils.showLoading('Scanning for corrupted files...');
    try{
        const d=await API.scanCorrupted(p);
        Utils.hideLoading();
        this.corrResults=d.files||[];
        this.renderCorrStats(d.stats);
        this.renderCorrResults(d.files);
        Utils.showToast(`Found ${d.stats.total_files} corrupted files`,'info');
    }catch(e){Utils.hideLoading();Utils.showToast('Scan failed','error')}
},

renderCorrStats(s){
    const el=document.getElementById('corr-stats');
    el.style.display='grid';
    el.innerHTML=`
        <div class="scan-stat"><span class="material-icons-round" style="color:var(--red)">broken_image</span><div class="scan-stat-info"><span class="scan-stat-value">${s.total_files}</span><span class="scan-stat-label">Corrupted Files</span></div></div>
        <div class="scan-stat"><span class="material-icons-round" style="color:var(--orange)">warning</span><div class="scan-stat-info"><span class="scan-stat-value">${s.high_severity}</span><span class="scan-stat-label">High Severity</span></div></div>
        <div class="scan-stat"><span class="material-icons-round" style="color:var(--blue)">info</span><div class="scan-stat-info"><span class="scan-stat-value">${s.medium_severity}</span><span class="scan-stat-label">Medium Severity</span></div></div>`;
},

renderCorrResults(files){
    const c=document.getElementById('corr-results');
    if(!files.length){c.innerHTML='<div class="empty-state"><span class="material-icons-round">check_circle</span><p>No corrupted files found!</p></div>';return}
    let h=`<div class="action-bar"><div class="action-bar-left"><label class="checkbox-label"><input type="checkbox" onchange="Operations.selectAllCorr(this.checked)"><span>Select All</span></label><span class="selected-count" id="corr-selected-count">0 selected</span></div><div class="action-bar-right"><button class="btn btn-danger btn-sm" onclick="Operations.deleteSelectedCorr()"><span class="material-icons-round">delete</span> Delete Selected</button></div></div>`;
    h+=files.slice(0,200).map(f=>{
        const st=f.severity==='high'?'tag-red':'tag-orange';
        return `<div class="result-file" style="border-bottom:1px solid var(--border)"><input type="checkbox" data-corr-path="${f.path}" onchange="Operations.toggleCorrFile('${f.path.replace(/\\/g,'\\\\').replace(/'/g,"\\'")}')"><div class="result-file-info"><div class="result-file-name">${f.name} <span class="tag ${st}">${f.severity}</span></div><div class="result-file-path" title="${f.path}">${f.path}</div><div class="result-file-path">${(f.corruption_reasons||[]).join(' · ')}</div></div><div class="result-file-size">${Utils.formatSize(f.size||0)}</div></div>`;
    }).join('');
    c.innerHTML=h;
},

toggleCorrFile(p){this.selectedCorrFiles.has(p)?this.selectedCorrFiles.delete(p):this.selectedCorrFiles.add(p);const el=document.getElementById('corr-selected-count');if(el)el.textContent=this.selectedCorrFiles.size+' selected'},

selectAllCorr(ch){this.selectedCorrFiles.clear();document.querySelectorAll('[data-corr-path]').forEach(cb=>{cb.checked=ch;if(ch)this.selectedCorrFiles.add(cb.dataset.corrPath)});const el=document.getElementById('corr-selected-count');if(el)el.textContent=this.selectedCorrFiles.size+' selected'},

async deleteSelectedCorr(){
    if(!this.selectedCorrFiles.size){Utils.showToast('Select files','warning');return}
    const f=Array.from(this.selectedCorrFiles);
    if(!confirm(`Delete ${f.length} corrupted file(s)?`))return;
    Utils.showLoading('Deleting...');
    try{const r=await API.deleteFiles(f);Utils.hideLoading();Utils.showToast(`Deleted ${r.deleted_count} files`,'success');this.selectedCorrFiles.clear();this.scanCorrupted()}catch(e){Utils.hideLoading();Utils.showToast('Delete failed','error')}
},

// ===== ORGANIZE =====
async previewOrganize(){
    const p=document.getElementById('org-path').value.trim();
    if(!p){Utils.showToast('Enter a folder path','warning');return}
    const m=document.getElementById('org-method').value;
    Utils.showLoading('Generating preview...');
    try{
        const d=await API.organize(p,m,true);
        Utils.hideLoading();
        this.orgResults=d.actions||[];
        this.renderOrgResults(d);
        if(d.total>0) document.getElementById('btn-exec-org').style.display='inline-flex';
        Utils.showToast(`Preview: ${d.total} files`,'info');
    }catch(e){Utils.hideLoading();Utils.showToast('Preview failed','error')}
},

async executeOrganize(){
    const p=document.getElementById('org-path').value.trim(),m=document.getElementById('org-method').value;
    if(!p)return;
    if(!confirm(`Organize files in ${p} by ${m}?`))return;
    Utils.showLoading('Organizing...');
    try{
        const d=await API.organize(p,m,false);
        Utils.hideLoading();
        this.renderOrgResults(d);
        document.getElementById('btn-exec-org').style.display='none';
        Utils.showToast(`Organized ${d.completed} files`,'success');
    }catch(e){Utils.hideLoading();Utils.showToast('Organization failed','error')}
},

renderOrgResults(d){
    const c=document.getElementById('org-results');
    if(!d.actions||!d.actions.length){c.innerHTML='<div class="empty-state"><span class="material-icons-round">check_circle</span><p>No files to organize</p></div>';return}
    const ml=d.dry_run?'Preview':'Completed';
    let h=`<div style="padding:8px 16px;color:var(--text-muted);font-size:.85rem;border-bottom:1px solid var(--border)"><strong>${ml}</strong> — ${d.total} files, method: ${d.method}</div>`;
    h+=d.actions.map(a=>{
        const st=a.status==='completed'?'tag-green':a.status==='preview'?'tag-blue':'tag-orange';
        return `<div class="organize-item"><div class="organize-from">${a.file||a.original_name||''}</div><span class="material-icons-round organize-arrow">arrow_forward</span><div class="organize-to">${a.category||''}/</div><span class="tag ${st}">${a.status}</span></div>`;
    }).join('');
    c.innerHTML=h;
}};
