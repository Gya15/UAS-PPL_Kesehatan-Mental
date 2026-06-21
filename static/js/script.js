// Settings UI Injector & Logic
function injectSettingsUI() {
    // 1. Add Settings Button to Navbar
    const navLinks = document.querySelector('.nav-links');
    if(navLinks) {
        const btn = document.createElement('a');
        btn.href = '#';
        btn.className = 'nav-link';
        btn.innerHTML = '⚙️ Pengaturan';
        btn.id = 'settings-btn';
        navLinks.prepend(btn);
    }
    
    // 2. Create Modal
    const modalHTML = `
    <div class="modal-overlay" id="settings-modal">
        <div class="modal-content">
            <div class="modal-header">
                <h3 style="color:var(--text-main);">Pengaturan Tampilan</h3>
                <button class="close-modal" id="close-settings">&times;</button>
            </div>
            <div class="settings-group">
                <h4>Tema Warna</h4>
                <div class="color-options">
                    <button class="color-btn" style="background: linear-gradient(135deg, #e0f2fe, #fdf4ff);" data-theme="default"></button>
                    <button class="color-btn" style="background: linear-gradient(135deg, #dcfce7, #ecfdf5);" data-theme="nature"></button>
                    <button class="color-btn" style="background: linear-gradient(135deg, #fef08a, #ffedd5);" data-theme="warm"></button>
                    <button class="color-btn" style="background: linear-gradient(135deg, #1e293b, #0f172a);" data-theme="dark"></button>
                </div>
            </div>
            <div class="settings-group">
                <h4>Jenis Font</h4>
                <select id="font-select" class="full-width" style="width:100%">
                    <option value="'Outfit', sans-serif">Outfit (Modern)</option>
                    <option value="'Roboto', sans-serif">Roboto (Klasik)</option>
                    <option value="'Lora', serif">Lora (Elegan)</option>
                </select>
            </div>
            <div class="settings-group">
                <h4>Ukuran Teks</h4>
                <input type="range" id="font-size" min="14" max="22" step="1" style="width:100%">
            </div>
        </div>
    </div>
    `;
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    
    // 3. Logic Event Listeners
    const modal = document.getElementById('settings-modal');
    document.getElementById('settings-btn')?.addEventListener('click', (e) => {
        e.preventDefault();
        modal.classList.add('active');
    });
    document.getElementById('close-settings')?.addEventListener('click', () => {
        modal.classList.remove('active');
    });
    
    // Theme logic
    const themes = {
        'default': { '--bg-gradient-1': '#e0f2fe', '--bg-gradient-2': '#fdf4ff', '--text-main': '#1e293b', '--glass-bg': 'rgba(255, 255, 255, 0.75)' },
        'nature': { '--bg-gradient-1': '#dcfce7', '--bg-gradient-2': '#ecfdf5', '--text-main': '#064e3b', '--glass-bg': 'rgba(255, 255, 255, 0.75)' },
        'warm': { '--bg-gradient-1': '#fef08a', '--bg-gradient-2': '#ffedd5', '--text-main': '#78350f', '--glass-bg': 'rgba(255, 255, 255, 0.75)' },
        'dark': { '--bg-gradient-1': '#1e293b', '--bg-gradient-2': '#0f172a', '--text-main': '#f8fafc', '--glass-bg': 'rgba(30, 41, 59, 0.75)' }
    };
    
    document.querySelectorAll('.color-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const theme = e.target.dataset.theme;
            applyTheme(theme);
            localStorage.setItem('app_theme', theme);
        });
    });
    
    function applyTheme(themeName) {
        if(themes[themeName]) {
            for(const [key, value] of Object.entries(themes[themeName])) {
                document.documentElement.style.setProperty(key, value);
            }
        }
    }
    
    // Font logic
    const fontSelect = document.getElementById('font-select');
    fontSelect.addEventListener('change', (e) => {
        document.documentElement.style.setProperty('--font-family', e.target.value);
        localStorage.setItem('app_font', e.target.value);
    });
    
    // Font Size logic
    const fontSize = document.getElementById('font-size');
    fontSize.addEventListener('input', (e) => {
        document.documentElement.style.setProperty('--base-font-size', e.target.value + 'px');
        localStorage.setItem('app_font_size', e.target.value);
    });
    
    // Load Settings on start
    const savedTheme = localStorage.getItem('app_theme');
    if(savedTheme) applyTheme(savedTheme);
    
    const savedFont = localStorage.getItem('app_font');
    if(savedFont) {
        document.documentElement.style.setProperty('--font-family', savedFont);
        fontSelect.value = savedFont;
    }
    
    const savedFontSize = localStorage.getItem('app_font_size');
    if(savedFontSize) {
        document.documentElement.style.setProperty('--base-font-size', savedFontSize + 'px');
        fontSize.value = savedFontSize;
    } else {
        fontSize.value = "16";
    }
}

document.addEventListener('DOMContentLoaded', () => {
    injectSettingsUI();
    
    const form = document.getElementById('prediction-form');
    if (!form) return;
    
    const submitBtn = document.getElementById('submit-btn');
    const resultSection = document.getElementById('result-section');
    const resetBtn = document.getElementById('reset-btn');
    const stressCard = document.getElementById('stress-card');
    const stressLabel = document.getElementById('stress-label');
    const stressDesc = document.getElementById('stress-desc');
    const probContainer = document.getElementById('prob-bars-container');
    const analysisBox = document.getElementById('analysis-box');
    const penjelasanList = document.getElementById('penjelasan-list');
    const saranList = document.getElementById('saran-list');

    const descMap = {
        'Rendah': 'Tingkat stres Anda terkendali dengan baik.',
        'Sedang': 'Anda memiliki tingkat stres yang moderat.',
        'Tinggi': 'Tingkat stres Anda cukup tinggi.'
    };

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        submitBtn.classList.add('loading');
        submitBtn.disabled = true;

        const data = {
            jam_tidur: document.getElementById('jam_tidur').value,
            screen_time: document.getElementById('screen_time').value,
            aktivitas: document.getElementById('aktivitas').value,
            kualitas_tidur: document.getElementById('kualitas_tidur').value,
            komunikasi: document.getElementById('komunikasi').value,
            cerita: document.getElementById('cerita') ? document.getElementById('cerita').value : ""
        };

        try {
            const response = await fetch('/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (result.success) {
                // Hide form, show result
                form.classList.add('hidden');
                resultSection.classList.remove('hidden');

                // Update Prediction Label
                const label = result.prediction;
                stressLabel.textContent = label;
                
                // Add tipe_stres if available
                if (result.tipe_stres && result.tipe_stres !== "Stres Umum" && result.tipe_stres !== "") {
                    stressLabel.textContent = `${label} - ${result.tipe_stres}`;
                }

                // Colorize based on prediction
                stressCard.className = 'stress-level-card'; // reset
                if (label.includes('Tinggi')) {
                    stressCard.classList.add('danger');
                } else if (label.includes('Sedang')) {
                    stressCard.classList.add('warning');
                } else {
                    stressCard.classList.add('success');
                }

                // Update Description
                stressDesc.textContent = `Tingkat stres Anda terpantau di level ${label.toLowerCase()}.`;

                showResults(result);
            } else {
                alert('Terjadi kesalahan saat memproses data: ' + result.error);
            }
        } catch (error) {
            console.error('Error:', error);
            alert('Gagal terhubung ke server. Pastikan backend Flask sedang berjalan.');
        } finally {
            submitBtn.classList.remove('loading');
            submitBtn.disabled = false;
        }
    });

    resetBtn.addEventListener('click', () => {
        resultSection.classList.add('hidden');
        form.classList.remove('hidden');
        form.reset();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    function showResults(data) {
        const prediction = data.prediction;
        const probabilities = data.probabilities;


        // Generate probability bars
        probContainer.innerHTML = '';
        const classes = ['Rendah', 'Sedang', 'Tinggi'];
        classes.forEach(cls => {
            if (probabilities[cls] !== undefined) {
                const percent = (probabilities[cls] * 100).toFixed(1);
                const probItem = document.createElement('div');
                probItem.className = 'prob-item prob-' + cls.toLowerCase();
                probItem.innerHTML = `
                    <div class="prob-label-row">
                        <span>${cls}</span>
                        <span>${percent}%</span>
                    </div>
                    <div class="prob-bar-bg">
                        <div class="prob-bar-fill" style="width: 0%"></div>
                    </div>
                `;
                probContainer.appendChild(probItem);
                
                setTimeout(() => {
                    probItem.querySelector('.prob-bar-fill').style.width = `${percent}%`;
                }, 100);
            }
        });

        // Show Explanation Box if logged in
        if (data.is_logged_in && data.penjelasan.length > 0) {
            penjelasanList.innerHTML = '';
            data.penjelasan.forEach(p => {
                let li = document.createElement('li');
                li.textContent = p;
                penjelasanList.appendChild(li);
            });

            saranList.innerHTML = '';
            data.saran.forEach(s => {
                let li = document.createElement('li');
                li.textContent = s;
                saranList.appendChild(li);
            });
            analysisBox.classList.remove('hidden');
        } else {
            analysisBox.classList.add('hidden');
        }

        resultSection.classList.remove('hidden');
        setTimeout(() => {
            resultSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);
        
        // Save check date for notification
        if(localStorage.getItem('cookie_consent') === 'accepted') {
            localStorage.setItem('last_checked_date', new Date().toDateString());
        }
    }

    // --- Cookie Consent & Notification Logic ---
    const cookieBanner = document.getElementById('cookie-banner');
    const acceptBtn = document.getElementById('accept-cookies');
    const declineBtn = document.getElementById('decline-cookies');

    if (cookieBanner && acceptBtn && declineBtn) {
        const consent = localStorage.getItem('cookie_consent');
        
        if (!consent) {
            cookieBanner.classList.remove('hidden');
        } else if (consent === 'accepted') {
            checkAndNotify();
        }

        acceptBtn.addEventListener('click', async () => {
            localStorage.setItem('cookie_consent', 'accepted');
            cookieBanner.classList.add('hidden');
            if ('Notification' in window) {
                const perm = await Notification.requestPermission();
                if (perm === 'granted') {
                    checkAndNotify();
                }
            }
        });

        declineBtn.addEventListener('click', () => {
            localStorage.setItem('cookie_consent', 'declined');
            cookieBanner.classList.add('hidden');
        });
    }

    function checkAndNotify() {
        const lastChecked = localStorage.getItem('last_checked_date');
        const today = new Date().toDateString();
        
        if (lastChecked !== today && 'Notification' in window && Notification.permission === 'granted') {
            new Notification('Pengingat Kesehatan Mental', {
                body: 'Anda belum mengecek tingkat stres hari ini. Yuk cek sekarang!',
                icon: 'https://cdn-icons-png.flaticon.com/512/2913/2913520.png'
            });
        }
    }
});
