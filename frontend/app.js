// ============ Configuration ============
const API_URL = window.location.origin;

// State variables
let selectedTheme = "auto";
let currentMode = "auto";

// ============ DOM Elements ============
const form = document.getElementById('slideForm');
const textInput = document.getElementById('textInput');
const charCount = document.getElementById('charCount');
const themeGrid = document.getElementById('themeGrid');
const themeInput = document.getElementById('themeInput');
const selectedBadge = document.getElementById('selectedBadge');
const loadingOverlay = document.getElementById('loadingOverlay');
const successModal = document.getElementById('successModal');
const errorModal = document.getElementById('errorModal');

// ============ Initialize on Page Load ============
document.addEventListener('DOMContentLoaded', () => {
    initDarkMode();
    initEventListeners();
    loadThemes();
    updateCharCount();
});

// ============ Dark Mode Functions ============
function initDarkMode() {
    const themeToggle = document.getElementById('themeToggle');
    const savedTheme = localStorage.getItem('theme') || 'light';
    
    // Set initial theme
    document.documentElement.setAttribute('data-theme', savedTheme);
    
    // Toggle on click
    themeToggle.addEventListener('click', () => {
        const currentTheme = document.documentElement.getAttribute('data-theme');
        const newTheme = currentTheme === 'light' ? 'dark' : 'light';
        
        document.documentElement.setAttribute('data-theme', newTheme);
        localStorage.setItem('theme', newTheme);
    });
}

// ============ Event Listeners ============
function initEventListeners() {
    // Text input
    textInput.addEventListener('input', updateCharCount);
    
    // Buttons
    document.getElementById('clearBtn').addEventListener('click', clearText);
    document.getElementById('sampleBtn').addEventListener('click', loadSample);
    document.getElementById('toggleSettings').addEventListener('click', toggleSettings);
    
    // Mode toggle
    document.querySelectorAll('.mode-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const mode = e.target.dataset.mode;
            switchMode(mode);
        });
    });
    
    // Form submit
    form.addEventListener('submit', handleSubmit);
    
    // Modal closes
    document.getElementById('modalClose').addEventListener('click', closeSuccessModal);
    document.getElementById('errorClose').addEventListener('click', closeErrorModal);
    document.getElementById('newBtn').addEventListener('click', () => {
        closeSuccessModal();
        clearText();
    });
    document.getElementById('retryBtn').addEventListener('click', closeErrorModal);
}

// ============ Character Counter ============
function updateCharCount() {
    const length = textInput.value.length;
    charCount.textContent = `${length} chars`;
    
    if (length < 50) {
        charCount.style.color = 'var(--error-color)';
    } else {
        charCount.style.color = 'var(--success-color)';
    }
}

// ============ Clear Text ============
function clearText() {
    textInput.value = '';
    updateCharCount();
    textInput.focus();
}

// ============ Load Sample Text ============
function loadSample() {
    const sample = `Machine Learning: Transforming Technology

Machine learning is a subset of artificial intelligence that enables computers to learn from data without being explicitly programmed.

Key Concepts:
- Supervised Learning: Training models with labeled data to predict outcomes
- Unsupervised Learning: Finding patterns in unlabeled data
- Neural Networks: Computing systems inspired by biological neural networks
- Deep Learning: Multiple layers of neural networks for complex pattern recognition

Real-World Applications:
Machine learning powers recommendation systems on Netflix and Amazon, enables autonomous vehicles to navigate safely, assists doctors in diagnosing diseases from medical images, and helps detect fraudulent transactions in banking.

The Future:
As computing power increases and more data becomes available, machine learning will continue to revolutionize industries from healthcare to finance, making our world smarter and more efficient.`;
    
    textInput.value = sample;
    updateCharCount();
}

// ============ Mode Switching ============
function switchMode(mode) {
    currentMode = mode;
    
    // Update buttons
    document.querySelectorAll('.mode-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelector(`[data-mode="${mode}"]`).classList.add('active');
    
    // Show/hide theme grid
    if (mode === 'auto') {
        themeGrid.style.display = 'none';
        selectedTheme = 'auto';
        themeInput.value = 'auto';
        selectedBadge.textContent = '🤖 Auto-Select';
    } else {
        themeGrid.style.display = 'grid';
        if (selectedTheme === 'auto') {
            selectedTheme = 'professional';
            themeInput.value = 'professional';
            updateThemeSelection('professional');
        }
    }
}

// ============ Load Themes ============
function loadThemes() {
    themeGrid.innerHTML = '';
    
    Object.keys(THEMES).forEach(themeId => {
        const theme = THEMES[themeId];
        const card = createThemeCard(themeId, theme);
        themeGrid.appendChild(card);
    });
}

// ============ Create Theme Card ============
function createThemeCard(themeId, theme) {
    const card = document.createElement('div');
    card.className = 'theme-card';
    card.dataset.themeId = themeId;
    
    if (themeId === selectedTheme && currentMode === 'manual') {
        card.classList.add('selected');
    }
    
    card.innerHTML = `
        <div class="theme-preview" style="background: ${theme.bg}; border: 2px solid ${theme.accent};">
            <div style="height: 30%; background: ${theme.title}20; display: flex; align-items: center; justify-content: center; color: ${theme.title}; font-weight: bold; font-size: 12px;">
                Title
            </div>
            <div style="padding: 8px; font-size: 10px;">
                <div style="display: flex; align-items: center; gap: 4px; margin-bottom: 4px;">
                    <div style="width: 6px; height: 6px; background: ${theme.accent}; border-radius: 50%;"></div>
                    <div style="color: ${theme.bullet};">Point 1</div>
                </div>
                <div style="display: flex; align-items: center; gap: 4px;">
                    <div style="width: 6px; height: 6px; background: ${theme.accent}; border-radius: 50%;"></div>
                    <div style="color: ${theme.bullet};">Point 2</div>
                </div>
            </div>
        </div>
        <div class="theme-name">${theme.name}</div>
    `;
    
    card.addEventListener('click', () => selectTheme(themeId));
    
    return card;
}

// ============ Select Theme ============
function selectTheme(themeId) {
    if (currentMode === 'auto') return;
    
    selectedTheme = themeId;
    themeInput.value = themeId;
    updateThemeSelection(themeId);
}

function updateThemeSelection(themeId) {
    // Remove selected class from all
    document.querySelectorAll('.theme-card').forEach(card => {
        card.classList.remove('selected');
    });
    
    // Add to selected
    const selectedCard = document.querySelector(`[data-theme-id="${themeId}"]`);
    if (selectedCard) {
        selectedCard.classList.add('selected');
    }
    
    // Update badge
    const theme = THEMES[themeId];
    selectedBadge.textContent = `🎨 ${theme.name}`;
}

// ============ Toggle Settings ============
function toggleSettings() {
    const content = document.getElementById('settingsContent');
    const toggleText = document.getElementById('settingsToggleText');
    
    if (content.style.display === 'none') {
        content.style.display = 'block';
        toggleText.textContent = 'Hide Advanced';
    } else {
        content.style.display = 'none';
        toggleText.textContent = 'Show Advanced';
    }
}

// ============ Form Submit ============
async function handleSubmit(e) {
    e.preventDefault();
    
    const text = textInput.value.trim();
    
    // Validation
    if (text.length < 50) {
        showError('Please enter at least 50 characters');
        return;
    }
    
    // Get form data
    const formData = new FormData(form);
    
    // Show loading
    showLoading();
    
    try {
        const response = await fetch(`${API_URL}/generate`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok && data.status === 'success') {
            showSuccess(data);
        } else {
            showError(data.detail || 'Something went wrong');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Failed to connect to server. Please try again.');
    } finally {
        hideLoading();
    }
}

// ============ Loading Functions ============
function showLoading() {
    loadingOverlay.style.display = 'flex';
    
    const messages = [
        'Processing text with AI 🤖',
        'Generating slides 📊',
        'Applying theme 🎨',
        'Creating presentation 📄'
    ];
    
    let index = 0;
    const messageEl = document.getElementById('loadingMessage');
    
    const interval = setInterval(() => {
        messageEl.textContent = messages[index];
        index = (index + 1) % messages.length;
    }, 2000);
    
    loadingOverlay.dataset.interval = interval;
}

function hideLoading() {
    const interval = loadingOverlay.dataset.interval;
    if (interval) {
        clearInterval(interval);
    }
    loadingOverlay.style.display = 'none';
}

// ============ Success Modal ============
function showSuccess(data) {
    document.getElementById('modalTitle').textContent = data.presentation_title;
    document.getElementById('modalSubtitle').textContent = data.presentation_subtitle || '';
    document.getElementById('modalSlides').textContent = data.slides_count;
    document.getElementById('modalTheme').textContent = THEMES[data.theme_used]?.name || data.theme_used;
    
    // Download button
    const downloadBtn = document.getElementById('downloadBtn');
    downloadBtn.onclick = () => {
        window.open(data.download_url, '_blank');
    };
    
    successModal.style.display = 'flex';
}

function closeSuccessModal() {
    successModal.style.display = 'none';
}

// ============ Error Modal ============
function showError(message) {
    document.getElementById('errorMessage').textContent = message;
    errorModal.style.display = 'flex';
}

function closeErrorModal() {
    errorModal.style.display = 'none';
}