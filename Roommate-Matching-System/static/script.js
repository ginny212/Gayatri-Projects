// Custom JavaScript for Mumbai Roommate Finder

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Form validation — skip profileForm, handled by profile.js
    const forms = document.querySelectorAll('form:not(#profileForm)');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Add loading state to buttons — skip profileForm, handled by profile.js
    const submitButtons = document.querySelectorAll('form:not(#profileForm) button[type="submit"]');
    submitButtons.forEach(button => {
        button.addEventListener('click', function() {
            const form = this.closest('form');
            if (form && form.checkValidity()) {
                this.innerHTML = '<span class="loading-spinner"></span> Processing...';
                this.disabled = true;
            }
        });
    });

    // Animate elements on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in-up');
            }
        });
    }, observerOptions);

    // Observe elements for animation
    const animateElements = document.querySelectorAll('.feature-card, .match-card, .card');
    animateElements.forEach(el => {
        observer.observe(el);
    });
});

// Utility functions
function showLoading(element) {
    const originalContent = element.innerHTML;
    element.innerHTML = '<span class="loading-spinner"></span> Loading...';
    element.disabled = true;
    return originalContent;
}

function hideLoading(element, originalContent) {
    element.innerHTML = originalContent;
    element.disabled = false;
}

// Match details functionality
function showMatchDetails(index) {
    const matches = window.matchesData || [];
    const match = matches[index];
    
    if (!match) {
        console.error('Match not found at index:', index);
        return;
    }
    
    const content = `
        <div class="row">
            <div class="col-12">
                <div class="text-center mb-4">
                    <div class="compatibility-score text-primary">
                        ${(match.similarity_score * 100).toFixed(1)}%
                    </div>
                    <p class="text-muted">Compatibility Score</p>
                </div>
                
                <div class="progress mb-4">
                    <div class="progress-bar bg-success" role="progressbar" 
                         style="width: ${match.similarity_score * 100}%">
                    </div>
                </div>
                
                <div class="row">
                    <div class="col-md-6">
                        <h6><i class="fas fa-map-marker-alt text-primary"></i> Location</h6>
                        <p class="mb-3">${match.location}</p>
                        
                        <h6><i class="fas fa-rupee-sign text-success"></i> Budget</h6>
                        <p class="mb-3">${match.rent_budget}</p>
                    </div>
                    <div class="col-md-6">
                        <h6><i class="fas fa-star text-warning"></i> Lifestyle Score</h6>
                        <p class="mb-3">${match.lifestyle_score ? match.lifestyle_score.toFixed(1) : 'N/A'}/10</p>
                        
                        <h6><i class="fas fa-chart-line text-info"></i> Match ID</h6>
                        <p class="mb-3">#${match.id}</p>
                    </div>
                </div>
                
                <div class="alert alert-info">
                    <i class="fas fa-info-circle"></i>
                    This match has been selected based on compatibility in lifestyle preferences, 
                    personality traits, and financial considerations. The higher the score, 
                    the better the compatibility.
                </div>
            </div>
        </div>
    `;
    
    const modalContent = document.getElementById('matchDetailsContent');
    if (modalContent) {
        modalContent.innerHTML = content;
        const modal = new bootstrap.Modal(document.getElementById('matchDetailsModal'));
        modal.show();
    }
}

// Form enhancement functions
function validateForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return false;
    
    const requiredFields = form.querySelectorAll('[required]');
    let isValid = true;
    
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.classList.add('is-invalid');
            isValid = false;
        } else {
            field.classList.remove('is-invalid');
            field.classList.add('is-valid');
        }
    });
    
    return isValid;
}

// API call functions
async function submitProfileData(formData) {
    try {
        const response = await fetch('/submit_profile', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        
        return await response.text();
    } catch (error) {
        console.error('Error submitting profile:', error);
        throw error;
    }
}

// Local storage functions for form data persistence
function saveFormData(formId) {
    const form = document.getElementById(formId);
    if (!form) return;
    
    const formData = new FormData(form);
    const data = {};
    
    for (let [key, value] of formData.entries()) {
        data[key] = value;
    }
    
    localStorage.setItem(`${formId}_data`, JSON.stringify(data));
}

function loadFormData(formId) {
    const savedData = localStorage.getItem(`${formId}_data`);
    if (!savedData) return;
    
    const data = JSON.parse(savedData);
    const form = document.getElementById(formId);
    if (!form) return;
    
    Object.keys(data).forEach(key => {
        const field = form.querySelector(`[name="${key}"]`);
        if (field) {
            field.value = data[key];
        }
    });
}

// Clear saved form data
function clearFormData(formId) {
    localStorage.removeItem(`${formId}_data`);
}