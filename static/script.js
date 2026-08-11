let videoStream = null;

document.getElementById('fileInput').addEventListener('change', function(e) {
    const file = e.target.files[0];
    if (file) {
        processImage(file);
        showLocalPreview(file);
    }
});

function showLocalPreview(file) {
    const preview = document.getElementById('preview');
    const previewImage = document.getElementById('previewImage');
    const url = URL.createObjectURL(file);
    previewImage.src = url;
    preview.style.display = 'block';
}

function processImage(file) {
    const formData = new FormData();
    formData.append('file', file);

    showLoading();

    fetch('/predict', {
        method: 'POST',
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        if (data.error) {
            alert('Error: ' + data.error);
            hideLoading();
            return;
        }
        showResult(data);
    })
    .catch(err => {
        alert("Error: " + err);
        hideLoading();
    });
}

function showLoading() {
    const resultDiv = document.getElementById('result');
    resultDiv.style.display = 'block';
    document.getElementById('resultContent').innerHTML = '<p>Analyzing...</p>';
}

function hideLoading() {
    // no-op for now
}

function showResult(data) {
    const resultDiv = document.getElementById('result');
    const content = document.getElementById('resultContent');
    resultDiv.style.display = 'block';

    const html = `
        <p><strong>Denomination:</strong> ₹${data.denomination}</p>
        <p><strong>Status:</strong> <span class="${data.is_real ? 'real' : 'fake'}">${data.is_real ? 'REAL' : 'FAKE'}</span></p>
        <p><strong>Confidence:</strong> ${data.confidence}%</p>
        <p><strong>In Circulation:</strong> ${data.in_circulation ? 'Yes' : 'No (Withdrawn)'}</p>
        ${data.image_url ? `<p><img src="${data.image_url}" style="max-width:240px;border-radius:8px;margin-top:8px;"/></p>` : ''}
    `;
    content.innerHTML = html;
    // refresh history after a new prediction
    fetchHistory();
}

function startCamera() {
    const cameraContainer = document.getElementById('cameraContainer');
    cameraContainer.style.display = 'block';
    navigator.mediaDevices.getUserMedia({ video: true })
        .then(stream => {
            videoStream = stream;
            document.getElementById('video').srcObject = stream;
        })
        .catch(err => alert("Camera error: " + err));
}

function capturePhoto() {
    const video = document.getElementById('video');
    const canvas = document.createElement('canvas');
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    canvas.toBlob(blob => {
        const file = new File([blob], "camera.jpg", { type: "image/jpeg" });
        processImage(file);
        showLocalPreview(file);
        stopCamera();
    });
}

function stopCamera() {
    if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop());
    }
    const cameraContainer = document.getElementById('cameraContainer');
    if (cameraContainer) cameraContainer.style.display = 'none';
}

// History functions
async function fetchHistory(){
    try{
        const res = await fetch('/history');
        const data = await res.json();
        renderHistory(data.history || []);
    }catch(err){
        console.warn('Failed to load history', err);
    }
}

function renderHistory(items){
    const list = document.getElementById('historyList');
    list.innerHTML = '';
    if(!items || items.length === 0){
        list.innerHTML = '<div class="empty-history">No history yet.</div>';
        return;
    }
    items.forEach(it => {
        const el = document.createElement('div');
        el.className = 'history-item';

        const img = document.createElement('img');
        img.className = 'history-thumb';
        img.src = it.image_url;
        img.alt = `History note ${it.denomination}`;

        const meta = document.createElement('div');
        meta.className = 'history-meta';
        meta.innerHTML = `<div><strong>₹${it.denomination}</strong></div>
                          <div>Status: <span class="${it.is_real ? 'real' : 'fake'}">${it.is_real ? 'REAL' : 'FAKE'}</span></div>
                          <div>Confidence: ${it.confidence}%</div>`;

        const actions = document.createElement('div');
        actions.className = 'history-actions';
        const del = document.createElement('button');
        del.className = 'history-delete';
        del.textContent = 'Delete';
        del.onclick = async () => {
            if(!confirm('Delete this history entry?')) return;
            await deleteHistoryItem(it.id);
        };
        actions.appendChild(del);

        el.appendChild(img);
        el.appendChild(meta);
        el.appendChild(actions);
        list.appendChild(el);
    });
}

async function deleteHistoryItem(id){
    try{
        const res = await fetch('/history/delete', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ id })
        });
        const data = await res.json();
        if(data.ok){
            fetchHistory();
        } else {
            alert('Delete failed: ' + (data.error || 'unknown'));
        }
    } catch(err){
        alert('Delete error: ' + err);
    }
}

function initRevealObserver(){
    const revealElements = document.querySelectorAll('.reveal');
    if (!('IntersectionObserver' in window)){
        revealElements.forEach(el => el.classList.add('visible'));
        return;
    }
    const observer = new IntersectionObserver((entries, obs) => {
        entries.forEach(entry => {
            if(entry.isIntersecting){
                entry.target.classList.add('visible');
                obs.unobserve(entry.target);
            }
        });
    }, {threshold: 0.15});
    revealElements.forEach(el => observer.observe(el));
}

function initPage(){
    fetchHistory();
    initRevealObserver();
}

document.addEventListener('DOMContentLoaded', initPage);
if (document.readyState === 'complete' || document.readyState === 'interactive') {
    initPage();
}
