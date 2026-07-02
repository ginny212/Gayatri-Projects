/**
 * Mumbai Roommate Finder — Profile Form Controller
 * Handles local storage caching, simulated backend log pipelines, and AJAX form submissions.
 */
document.addEventListener('DOMContentLoaded', function () {
    const FORM_ID = 'profileForm';
    const form = document.getElementById(FORM_ID);

    // Defensive check for local storage persistence functions
    // (Prevents script from crashing if loadFormData/saveFormData are defined in another file)
    if (typeof loadFormData === 'function') {
        loadFormData(FORM_ID);
    }
    
    if (form) {
        form.addEventListener('change', function () { 
            if (typeof saveFormData === 'function') {
                saveFormData(FORM_ID); 
            }
        });
    }

    // Static timeline steps for the processing illusion
    const MOCK_STEPS = [
        { msg: '📋 Form data received — 15 fields collected',                        delay: 0    },
        { msg: '🔄 Building 44-dimension feature vector...',                              delay: 400  },
        { msg: '🔤 Encoding fields with LabelEncoders (39 encoders)...',                 delay: 800  },
        { msg: '🧮 Calculating Lifestyle Score → bedtime, cleaning, tidiness...',   delay: 1200 },
        { msg: '🧮 Calculating Personality Score → personality type, routine...',   delay: 1600 },
        { msg: '🧮 Calculating Financial Score → budget, utility split...',         delay: 2000 },
        { msg: '⚖️  Scaling feature vector with StandardScaler...',                   delay: 2400 },
        { msg: '🌲 Running Random Forest model — 100 decision trees...',            delay: 2800 },
        { msg: '🔍 Scanning 1000 candidate profiles from memory cache...',               delay: 3200 },
        { msg: '📊 Vectorised matching: scoring by location + budget...',                delay: 3600 },
    ];

    // Total duration of mock steps execution window (3600ms + buffer)
    const MOCK_PIPELINE_DURATION = 4000; 

    form.addEventListener('submit', function (e) {
        e.preventDefault();
        
        // HTML5 Validation check
        if (!form.checkValidity()) {
            form.classList.add('was-validated');
            return;
        }

        const panel  = document.getElementById('processingPanel');
        const logBox = document.getElementById('logBox');
        const btn    = document.getElementById('submitBtn');

        // Reset UI state
        logBox.innerHTML = '';
        panel.style.display = 'block';
        btn.disabled = true;
        btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Processing...';

        // Smooth scroll down to the processing console panel
        setTimeout(() => panel.scrollIntoView({ behavior: 'smooth', block: 'start' }), 50);

        // Safely extract values for initial diagnostic output
        const loc = document.getElementById('preferred_location').value || 'N/A';
        const rawBudget = document.getElementById('rent_budget').value || 'N/A';
        
        // Clean up any unescaped HTML entities if they leak from the DOM parsing
        const bud = rawBudget.replace(/&lt;/g, '<').replace(/&gt;/g, '>');
        
        appendLog(`📍 Location: ${loc}  |  💰 Budget: ${bud}`, 'info');

        // Trigger the mock terminal animations sequentially
        MOCK_STEPS.forEach(step => {
            setTimeout(() => appendLog(step.msg, 'info'), step.delay);
        });

        // Capture accurate form payloads
        const formData = new FormData(form);
        const startTime = performance.now();

        // Initiate backend communication immediately in parallel with animation
        fetch('/process_stream', { method: 'POST', body: formData })
            .then(res => {
                if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);
                return res.json();
            })
            .then(data => {
                const totalElapsedTime = performance.now() - startTime;
                
                // Calculate an adaptive delay so success metrics ALWAYS arrive strictly
                // after the mock terminal timeline completes.
                const remainingDelay = Math.max(0, MOCK_PIPELINE_DURATION - totalElapsedTime);

                const score   = (data.compatibility.compatibility_score * 100).toFixed(1);
                const label   = data.compatibility.is_compatible ? 'High Compatibility ✅' : 'Moderate Compatibility ⚠️';
                const predMs  = data.pred_ms.toFixed(1);
                const matchMs = data.match_ms.toFixed(1);

                // Print backend telemetry results sequentially after layout generation finishes
                setTimeout(() => appendLog(`✅ Prediction done in ${predMs}ms — Score: ${score}% (${label})`, 'success'), remainingDelay);
                setTimeout(() => appendLog(`✅ Matching done in ${matchMs}ms — ${data.matches.length} profiles found`, 'success'), remainingDelay + 600);
                setTimeout(() => appendLog('🏁 All done! Finalizing secure handshake and redirecting...', 'success'), remainingDelay + 1200);

                // Automatically construct and submit standard POST form to trigger server-side rendering redirect
                setTimeout(() => {
                    const hiddenForm = document.createElement('form');
                    hiddenForm.method = 'POST';
                    hiddenForm.action = '/submit_profile';
                    
                    formData.forEach((val, key) => {
                        const hiddenInput = document.createElement('input');
                        hiddenInput.type = 'hidden'; 
                        hiddenInput.name = key; 
                        hiddenInput.value = val;
                        hiddenForm.appendChild(hiddenInput);
                    });
                    
                    document.body.appendChild(hiddenForm);
                    hiddenForm.submit();
                }, remainingDelay + 2200); // 1-second reading frame allocation for the user
            })
            .catch(err => {
                // Instantly catch pipeline exceptions and expose them cleanly to the terminal logs
                console.error("Matchmaking Pipeline Exception:", err);
                appendLog(`❌ System Pipeline Error: ${err.message || err}`, 'error');
                
                // Restore button state for user correction
                btn.disabled = false;
                btn.innerHTML = '<i class="fas fa-search"></i> Find My Matches';
            });
    });

    /**
     * Appends stylized text elements directly inside the console container UI
     */
    function appendLog(msg, type) {
        const box  = document.getElementById('logBox');
        if (!box) return;

        const line = document.createElement('div');
        const colors = { 
            success: '#a6e3a1', // Mint Green
            error: '#f38ba8',   // Pastel Coral Rose
            info: '#cdd6f4'     // Soft Clean White
        };
        
        line.style.color   = colors[type] || colors.info;
        line.style.padding = '2px 0';
        line.textContent   = msg;
        
        box.appendChild(line);
        box.scrollTop = box.scrollHeight; // Lock auto-scroll downward behavior
    }
});