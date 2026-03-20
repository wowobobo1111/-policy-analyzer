/**
 * 政策文件分析系统 - 前端脚本
 */

const API_BASE = '/api';
let files = [];
let analysisResults = [];
let pendingExport = null;

// 初始化
document.addEventListener('DOMContentLoaded', function() {
    initNavigation();
    initUploadZone();
    loadFiles();
});

function initNavigation() {
    const navBtns = document.querySelectorAll('.nav-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    
    navBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const tabId = this.dataset.tab;
            
            navBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            this.classList.add('active');
            document.getElementById('tab-' + tabId).classList.add('active');
            
            if (tabId === 'analyze') {
                renderAnalyzeFileList();
            } else if (tabId === 'compare') {
                renderCompareFileList();
            } else if (tabId === 'trend') {
                renderTrendFileList();
            }
        });
    });
}

function initUploadZone() {
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    
    dropZone.addEventListener('click', () => fileInput.click());
    
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });
    
    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });
    
    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        handleFiles(e.dataTransfer.files);
    });
    
    fileInput.addEventListener('change', (e) => {
        handleFiles(e.target.files);
    });
}

async function loadFiles() {
    try {
        const res = await fetch(API_BASE + '/files');
        const data = await res.json();
        if (data.success) {
            files = data.files;
            renderFileList();
        }
    } catch (err) {
        console.error('加载文件失败:', err);
    }
}

async function handleFiles(fileList) {
    showLoading('正在上传文件...');
    
    for (const file of fileList) {
        const formData = new FormData();
        formData.append('file', file);
        
        try {
            const res = await fetch(API_BASE + '/upload', {
                method: 'POST',
                body: formData
            });
            const data = await res.json();
            
            if (data.success) {
                showToast('success', `上传成功: ${data.filename}`);
            } else {
                showToast('error', data.error);
            }
        } catch (err) {
            showToast('error', `上传失败: ${file.name}`);
        }
    }
    
    hideLoading();
    loadFiles();
}

function renderFileList() {
    const fileList = document.getElementById('fileList');
    
    if (files.length === 0) {
        fileList.innerHTML = '<div class="empty-state"><p>暂无上传文件</p></div>';
        return;
    }
    
    fileList.innerHTML = files.map(file => `
        <div class="file-item" data-id="${file.id}">
            <div class="file-info">
                <span class="file-icon">${getFileIcon(file.type)}</span>
                <div class="file-details">
                    <div class="file-name">${file.filename}</div>
                    <div class="file-meta">
                        ${file.type} · ${formatFileSize(file.size)} · ${file.char_count}字符
                        ${file.analyzed ? '· 已分析' : ''}
                    </div>
                </div>
            </div>
            <div class="file-actions">
                <button class="btn btn-small btn-secondary" onclick="previewFile('${file.id}')">预览</button>
                <button class="btn btn-small btn-danger" onclick="deleteFile('${file.id}')">删除</button>
            </div>
        </div>
    `).join('');
}

function getFileIcon(type) {
    const icons = {
        '.pdf': '📄',
        '.docx': '📝',
        '.doc': '📝',
        '.xlsx': '📊',
        '.xls': '📊',
        '.txt': '📃',
        '.md': '📃',
        '.jpg': '🖼️',
        '.jpeg': '🖼️',
        '.png': '🖼️',
        '.gif': '🖼️',
        '.svg': '🖼️',
        '.bmp': '🖼️',
        '.tiff': '🖼️',
        '.tif': '🖼️',
        '.url': '🌐'
    };
    return icons[type] || '📁';
}

function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

async function previewFile(fileId) {
    try {
        const res = await fetch(API_BASE + '/file/' + fileId);
        const data = await res.json();
        
        if (data.success) {
            const preview = document.getElementById('previewContainer');
            const content = document.getElementById('previewContent');
            
            content.textContent = data.file.text;
            preview.style.display = 'block';
        }
    } catch (err) {
        showToast('error', '预览失败');
    }
}

function closePreview() {
    document.getElementById('previewContainer').style.display = 'none';
}

async function deleteFile(fileId) {
    if (!confirm('确定要删除这个文件吗？')) return;
    
    try {
        const res = await fetch(API_BASE + '/file/' + fileId, {
            method: 'DELETE'
        });
        const data = await res.json();
        
        if (data.success) {
            showToast('success', '删除成功');
            loadFiles();
        }
    } catch (err) {
        showToast('error', '删除失败');
    }
}

function clearAllFiles() {
    if (!confirm('确定要清空所有文件吗？')) return;
    
    Promise.all(files.map(f => 
        fetch(API_BASE + '/file/' + f.id, { method: 'DELETE' })
    )).then(() => {
        showToast('success', '已清空所有文件');
        loadFiles();
    });
}

function selectUrl() {
    document.getElementById('urlModal').classList.add('show');
    document.getElementById('urlInput').focus();
}

function closeUrlModal() {
    document.getElementById('urlModal').classList.remove('show');
    document.getElementById('urlInput').value = '';
}

async function importFromUrl() {
    const url = document.getElementById('urlInput').value.trim();
    if (!url) {
        showToast('warning', '请输入URL');
        return;
    }
    
    closeUrlModal();
    showLoading('正在获取网页内容...');
    
    try {
        const formData = new FormData();
        formData.append('url', url);
        
        const res = await fetch(API_BASE + '/upload', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        
        if (data.success) {
            showToast('success', '导入成功');
            loadFiles();
        } else {
            showToast('error', data.error);
        }
    } catch (err) {
        showToast('error', '导入失败');
    }
    
    hideLoading();
}

function renderAnalyzeFileList() {
    const list = document.getElementById('analyzeFileList');
    
    if (files.length === 0) {
        list.innerHTML = '<p style="color: var(--text-muted);">暂无可分析的文件</p>';
        return;
    }
    
    list.innerHTML = files.map(file => `
        <div class="checkbox-item">
            <input type="checkbox" id="analyze-${file.id}" value="${file.id}">
            <label for="analyze-${file.id}">
                ${getFileIcon(file.type)} ${file.filename}
                ${file.analyzed ? '<span class="tag success">已分析</span>' : ''}
            </label>
        </div>
    `).join('');
}

function renderCompareFileList() {
    const list = document.getElementById('compareFileList');
    
    if (files.length < 2) {
        list.innerHTML = '<p style="color: var(--text-muted);">需要至少2个文件才能比对</p>';
        return;
    }
    
    list.innerHTML = files.map(file => `
        <div class="checkbox-item">
            <input type="checkbox" id="compare-${file.id}" value="${file.id}">
            <label for="compare-${file.id}">
                ${getFileIcon(file.type)} ${file.filename}
            </label>
        </div>
    `).join('');
}

function renderTrendFileList() {
    const list = document.getElementById('trendFileList');
    
    if (files.length === 0) {
        list.innerHTML = '<p style="color: var(--text-muted);">暂无可分析的文件</p>';
        return;
    }
    
    list.innerHTML = files.map(file => `
        <div class="checkbox-item">
            <input type="checkbox" id="trend-${file.id}" value="${file.id}">
            <label for="trend-${file.id}">
                ${getFileIcon(file.type)} ${file.filename}
            </label>
        </div>
    `).join('');
}

function getSelectedFiles(prefix) {
    const checkboxes = document.querySelectorAll(`#${prefix}FileList input[type="checkbox"]:checked`);
    return Array.from(checkboxes).map(cb => cb.value);
}

async function startAnalysis() {
    const fileIds = getSelectedFiles('analyze');
    
    if (fileIds.length === 0) {
        showToast('warning', '请选择要分析的文件');
        return;
    }
    
    showLoading('正在分析文件...');
    
    try {
        const res = await fetch(API_BASE + '/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ file_ids: fileIds })
        });
        const data = await res.json();
        
        if (data.success) {
            analysisResults = data.results;
            renderAnalysisResults();
            showToast('success', `成功分析 ${data.results.length} 个文件`);
            loadFiles();
        } else {
            showToast('error', data.error);
        }
    } catch (err) {
        showToast('error', '分析失败');
    }
    
    hideLoading();
}

function renderAnalysisResults() {
    const container = document.getElementById('analysisResults');
    
    if (analysisResults.length === 0) {
        container.innerHTML = '<div class="empty-state"><p>暂无分析结果</p></div>';
        return;
    }
    
    container.innerHTML = analysisResults.map((result, index) => {
        const analysis = result.analysis;
        const metadata = analysis.metadata || {};
        const risks = analysis.risks || {};
        
        return `
        <div class="analysis-card">
            <div class="analysis-card-header">
                <h3>${index + 1}. ${metadata.title || result.filename}</h3>
                <div class="meta">
                    ${metadata.date || ''} · ${metadata.source || ''} · ${analysis.policy_type || ''}
                </div>
            </div>
            <div class="analysis-card-body">
                <div class="analysis-section">
                    <h4>📋 摘要</h4>
                    <p>${analysis.summary || '暂无'}</p>
                </div>
                
                <div class="analysis-section">
                    <h4>🏷️ 涉及领域</h4>
                    <div class="tags">
                        ${(analysis.domains || []).map(d => 
                            `<span class="tag">${d.name} (${d.score})</span>`
                        ).join('')}
                    </div>
                </div>
                
                <div class="analysis-section">
                    <h4>🔑 关键词</h4>
                    <div class="tags">
                        ${(analysis.keywords || []).slice(0, 15).map(k => 
                            `<span class="tag">${k.word}</span>`
                        ).join('')}
                    </div>
                </div>
                
                <div class="analysis-section">
                    <h4>📝 核心措施</h4>
                    <ul class="measures-list">
                        ${(analysis.core_measures || []).slice(0, 5).map(m => `
                            <li>
                                <span class="tag ${m.type === '禁止类' ? 'danger' : m.type === '义务类' ? 'warning' : ''}">${m.type}</span>
                                ${m.text.substring(0, 100)}...
                            </li>
                        `).join('')}
                    </ul>
                </div>
                
                <div class="analysis-section">
                    <h4>⚠️ 风险提示</h4>
                    <div class="${risks.overall_level === '高' ? 'risk-high' : risks.overall_level === '中' ? 'risk-medium' : ''}">
                        <p>整体风险等级: <strong>${risks.overall_level || '低'}</strong></p>
                        ${(risks.suggestions || []).slice(0, 2).map(s => `
                            <p>• ${s.content}</p>
                        `).join('')}
                    </div>
                </div>
                
                <div class="analysis-section">
                    <h4>🏛️ 关键主体</h4>
                    <p>${(analysis.entities || {}).departments?.join('、') || '暂无'}</p>
                </div>
                
                <div style="margin-top: 20px; padding-top: 20px; border-top: 1px solid var(--border-color);">
                    <button class="btn btn-secondary" onclick="exportSingle('${result.file_id}', 'html')">
                        📑 导出HTML
                    </button>
                    <button class="btn btn-secondary" onclick="exportSingle('${result.file_id}', 'word')">
                        📝 导出Word
                    </button>
                    <button class="btn btn-secondary" onclick="exportSingle('${result.file_id}', 'pdf')">
                        📄 导出PDF
                    </button>
                    <button class="btn btn-secondary" onclick="exportSingle('${result.file_id}', 'excel')">
                        📊 导出Excel
                    </button>
                </div>
            </div>
        </div>
        `;
    }).join('');
}

async function startCompare() {
    const fileIds = getSelectedFiles('compare');
    
    if (fileIds.length < 2) {
        showToast('warning', '请至少选择2个文件进行比对');
        return;
    }
    
    showLoading('正在比对文件...');
    
    try {
        const res = await fetch(API_BASE + '/compare', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ file_ids: fileIds })
        });
        const data = await res.json();
        
        if (data.success) {
            renderComparisonResults(data.comparison);
            showToast('success', '比对完成');
        } else {
            showToast('error', data.error);
        }
    } catch (err) {
        showToast('error', '比对失败');
    }
    
    hideLoading();
}

function renderComparisonResults(comparison) {
    const container = document.getElementById('comparisonResults');
    
    if (!comparison) {
        container.innerHTML = '<div class="empty-state"><p>暂无比对结果</p></div>';
        return;
    }
    
    container.innerHTML = `
        <div class="comparison-overview">
            <h3>比对摘要</h3>
            <p>${comparison.summary || ''}</p>
        </div>
        
        <h3 style="margin-bottom: 16px;">📄 文件概览</h3>
        ${(comparison.documents || []).map(doc => `
            <div class="comparison-doc">
                <div class="comparison-doc-header">
                    ${doc.filename} ${doc.date ? '(' + doc.date + ')' : ''}
                </div>
                <div class="comparison-doc-body">
                    <p><strong>标题:</strong> ${doc.title || 'N/A'}</p>
                    <p><strong>领域:</strong> ${doc.domains?.join('、') || 'N/A'}</p>
                    <p><strong>关键词:</strong> ${doc.keywords?.slice(0, 8).join('、') || 'N/A'}</p>
                </div>
            </div>
        `).join('')}
        
        <h3 style="margin: 24px 0 16px;">🔗 相似内容</h3>
        ${(comparison.similar_passages || []).map(s => `
            <div class="similar-passage">
                <p><strong>${s.file1}</strong> ↔ <strong>${s.file2}</strong> (相似度: ${s.similarity}%)</p>
                <p style="margin-top: 8px;">${s.passage1}</p>
                <p style="margin-top: 4px; color: var(--text-muted);">${s.passage2}</p>
            </div>
        `).join('') || '<p style="color: var(--text-muted);">未发现相似内容</p>'}
        
        <h3 style="margin: 24px 0 16px;">❌ 差异分析</h3>
        ${(comparison.differences || []).map(d => `
            <div class="diff-item">
                <p><strong>${d.type}</strong></p>
                <p>${d.description}</p>
                <p style="color: var(--text-muted); font-size: 12px;">${d.impact || ''}</p>
            </div>
        `).join('') || '<p style="color: var(--text-muted);">未发现明显差异</p>'}
    `;
}

async function startTrendAnalysis() {
    const fileIds = getSelectedFiles('trend');
    
    if (fileIds.length < 2) {
        showToast('warning', '建议选择3个以上文件进行趋势分析');
        if (fileIds.length < 1) return;
    }
    
    showLoading('正在分析趋势...');
    
    try {
        const res = await fetch(API_BASE + '/analyze/trend', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ file_ids: fileIds })
        });
        const data = await res.json();
        
        if (data.success) {
            renderTrendResults(data.trend);
            showToast('success', '趋势分析完成');
        } else {
            showToast('error', data.error);
        }
    } catch (err) {
        showToast('error', '趋势分析失败');
    }
    
    hideLoading();
}

function renderTrendResults(trend) {
    const container = document.getElementById('trendResults');
    const overview = trend.overview || {};
    
    container.innerHTML = `
        <div class="trend-overview">
            <div class="trend-stat">
                <div class="number">${overview.total_count || 0}</div>
                <div class="label">文件总数</div>
            </div>
            <div class="trend-stat">
                <div class="number">${overview.date_range?.start || '-'} ~ ${overview.date_range?.end || '-'}</div>
                <div class="label">时间跨度</div>
            </div>
            <div class="trend-stat">
                <div class="number">${Math.round(overview.avg_text_length / 1000) || 0}K</div>
                <div class="label">平均字数</div>
            </div>
        </div>
        
        <h3 style="margin-bottom: 16px;">💡 洞察</h3>
        <div style="margin-bottom: 24px;">
            ${(trend.insights || []).map(insight => `
                <div class="insight-item">
                    <strong>${insight.type}:</strong> ${insight.content}
                </div>
            `).join('') || '<p style="color: var(--text-muted);">暂无洞察</p>'}
        </div>
        
        <h3 style="margin-bottom: 16px;">📊 领域趋势</h3>
        <div class="trend-chart">
            ${(trend.timeline || []).map(item => `
                <div style="background: white; padding: 16px; margin: 8px 0; border-radius: 8px; display: inline-block; width: 30%; margin-right: 2%;">
                    <strong>${item.date || '未知日期'}</strong>
                    <p>${item.title || item.filename}</p>
                    <div class="tags" style="margin-top: 8px;">
                        ${(item.domains || []).map(d => `<span class="tag">${d}</span>`).join('')}
                    </div>
                </div>
            `).join('') || '<p>暂无数据</p>'}
        </div>
        
        <h3 style="margin-bottom: 16px;">⏰ 时间线</h3>
        <table class="data-table">
            <thead>
                <tr>
                    <th>日期</th>
                    <th>文件名</th>
                    <th>涉及领域</th>
                    <th>政策类型</th>
                </tr>
            </thead>
            <tbody>
                ${(trend.timeline || []).map(item => `
                    <tr>
                        <td>${item.date || '-'}</td>
                        <td>${item.filename}</td>
                        <td>${(item.domains || []).join('、')}</td>
                        <td>${item.policy_type || '-'}</td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}

async function doSearch() {
    const query = document.getElementById('searchInput').value.trim();
    
    if (!query) {
        showToast('warning', '请输入搜索关键词');
        return;
    }
    
    showLoading('正在搜索...');
    
    try {
        const res = await fetch(API_BASE + '/search?q=' + encodeURIComponent(query));
        const data = await res.json();
        
        if (data.success) {
            renderSearchResults(data.results, query);
        } else {
            showToast('error', data.error);
        }
    } catch (err) {
        showToast('error', '搜索失败');
    }
    
    hideLoading();
}

function renderSearchResults(results, query) {
    const container = document.getElementById('searchResults');
    
    if (results.length === 0) {
        container.innerHTML = '<div class="empty-state"><p>未找到匹配结果</p></div>';
        return;
    }
    
    container.innerHTML = `
        <p style="margin-bottom: 16px; color: var(--text-muted);">找到 ${results.length} 个结果</p>
        ${results.map(r => `
            <div class="search-item">
                <h4>${r.filename}</h4>
                <p>...${highlightQuery(r.snippet, query)}...</p>
            </div>
        `).join('')}
    `;
}

function highlightQuery(text, query) {
    const regex = new RegExp('(' + query + ')', 'gi');
    return text.replace(regex, '<strong style="color: var(--primary-color);">$1</strong>');
}

async function exportSingle(fileId, format) {
    showLoading('正在生成报告...');
    
    try {
        pendingExport = { file_ids: [fileId], format: format };
        
        const res = await fetch(API_BASE + '/export/preview', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(pendingExport)
        });
        const data = await res.json();
        
        if (data.success) {
            showExportPreview(data.preview);
        } else {
            showToast('error', data.error);
        }
    } catch (err) {
        showToast('error', '预览失败');
    }
    
    hideLoading();
}

async function exportSelected(format) {
    const fileIds = analysisResults.map(r => r.file_id);
    
    if (fileIds.length === 0) {
        showToast('warning', '请先分析文件');
        return;
    }
    
    showLoading('正在生成报告...');
    
    try {
        pendingExport = { file_ids: fileIds, format: format };
        
        const res = await fetch(API_BASE + '/export/preview', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(pendingExport)
        });
        const data = await res.json();
        
        if (data.success) {
            showExportPreview(data.preview);
        } else {
            showToast('error', data.error);
        }
    } catch (err) {
        showToast('error', '预览失败');
    }
    
    hideLoading();
}

function showExportPreview(html) {
    document.getElementById('exportPreviewContent').innerHTML = '<div class="export-preview">' + html + '</div>';
    document.getElementById('exportModal').classList.add('show');
}

function closeExportModal() {
    document.getElementById('exportModal').classList.remove('show');
    pendingExport = null;
}

async function downloadExport() {
    if (!pendingExport) return;
    
    closeExportModal();
    showLoading('正在下载...');
    
    try {
        const res = await fetch(API_BASE + '/export', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(pendingExport)
        });
        
        if (res.ok) {
            const blob = await res.blob();
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = res.headers.get('Content-Disposition')?.match(/filename=(.+)/)?.[1] || 'report.' + pendingExport.format;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            
            showToast('success', '下载成功');
        } else {
            showToast('error', '下载失败');
        }
    } catch (err) {
        showToast('error', '下载失败');
    }
    
    hideLoading();
    pendingExport = null;
}

function showLoading(text) {
    document.getElementById('loadingText').textContent = text;
    document.getElementById('loadingOverlay').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loadingOverlay').style.display = 'none';
}

function showToast(type, message) {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = 'toast ' + type;
    toast.innerHTML = `<span>${type === 'success' ? '✓' : type === 'error' ? '✕' : '⚠'}</span> ${message}`;
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 3000);
}

document.getElementById('searchInput')?.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        doSearch();
    }
});

// 设置页面功能
async function checkForUpdate() {
    const statusDiv = document.getElementById('updateStatus');
    const statusText = document.getElementById('updateStatusText');
    
    statusDiv.style.display = 'flex';
    statusText.textContent = '正在检查更新...';
    
    try {
        const response = await fetch('/api/version');
        const data = await response.json();
        
        if (data.has_update) {
            statusText.innerHTML = `<span style="color: var(--success-color);">发现新版本 v${data.latest}</span>`;
            document.getElementById('downloadLink').href = data.download_url;
            document.getElementById('downloadLink').style.display = 'inline-flex';
            
            showToast('success', `发现新版本 v${data.latest}！请下载更新`);
        } else {
            statusText.innerHTML = '<span style="color: var(--text-muted);">当前已是最新版本</span>';
            showToast('success', '当前已是最新版本');
        }
    } catch (error) {
        statusText.textContent = '检查更新失败';
        showToast('error', '检查更新失败，请稍后重试');
    }
}

// 初始化设置页面
async function initSettingsPage() {
    try {
        const response = await fetch('/api/version');
        const data = await response.json();
        
        document.getElementById('currentVersion').textContent = 'v' + data.current;
        document.getElementById('footerVersion').textContent = 'v' + data.current;
        
        if (data.has_update) {
            document.getElementById('downloadLink').href = data.download_url;
            document.getElementById('downloadLink').style.display = 'inline-flex';
        } else {
            document.getElementById('downloadLink').style.display = 'none';
        }
    } catch (error) {
        console.log('无法获取版本信息');
    }
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    initSettingsPage();
});

// 版本更新API
async function getVersionInfo() {
    return {
        current: '1.0.0',
        latest: '1.0.0',
        has_update: false,
        download_url: 'https://github.com/YOUR_USERNAME/policy-analyzer/releases/latest'
    };
}
