// Misinformation Detector Frontend Application
class MisinformationDetectorApp {
    constructor() {
        this.apiBaseUrl = '/api/v1';
        this.currentDetectionId = null;
        this.currentActiveTab = 'text';
        
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadStats();
        this.checkSystemStatus();
    }

    bindEvents() {
        // Navigation
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                this.switchSection(link.dataset.section);
                this.setActiveNavLink(link);
            });
        });

        // Tab switching
        document.querySelectorAll('.tab-button').forEach(button => {
            button.addEventListener('click', () => {
                this.switchTab(button.dataset.tab);
            });
        });

        // Analyze button
        document.getElementById('analyze-btn').addEventListener('click', () => {
            this.analyzeContent();
        });

        // Clear button
        document.getElementById('clear-btn').addEventListener('click', () => {
            this.clearContent();
        });

        // Feedback buttons
        document.querySelectorAll('.feedback-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                this.submitFeedback(btn.dataset.feedback, btn);
            });
        });

        // Education buttons
        document.querySelectorAll('.learn-more-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                this.showEducationalContent(btn.dataset.topic);
            });
        });

        // Back to topics button
        document.getElementById('back-to-topics').addEventListener('click', () => {
            this.showEducationGrid();
        });

        // Enter key support for inputs
        document.getElementById('text-content').addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key === 'Enter') {
                this.analyzeContent();
            }
        });

        document.getElementById('url-content').addEventListener('keydown', (e) => {
            if (e.key === 'Enter') {
                this.analyzeContent();
            }
        });
    }

    // Navigation and UI Management
    switchSection(sectionName) {
        // Hide all sections
        document.querySelectorAll('.section').forEach(section => {
            section.classList.remove('active');
        });

        // Show selected section
        document.getElementById(`${sectionName}-section`).classList.add('active');

        // Load section-specific data
        if (sectionName === 'stats') {
            this.loadStats();
        } else if (sectionName === 'education') {
            this.showEducationGrid();
        }
    }

    setActiveNavLink(activeLink) {
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
        });
        activeLink.classList.add('active');
    }

    switchTab(tabName) {
        // Update tab buttons
        document.querySelectorAll('.tab-button').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');

        // Update tab content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(`${tabName}-tab`).classList.add('active');

        this.currentActiveTab = tabName;
    }

    // Content Analysis
    async analyzeContent() {
        const content = this.getInputContent();
        if (!content.trim()) {
            this.showToast('Please enter content to analyze', 'warning');
            return;
        }

        try {
            this.showLoading(true);
            this.disableAnalyzeButton(true);

            const requestData = {
                content: content,
                content_type: 'text',
                source_url: this.currentActiveTab === 'url' ? content : null,
                metadata: {
                    input_type: this.currentActiveTab,
                    timestamp: new Date().toISOString(),
                    user_agent: navigator.userAgent
                }
            };

            const response = await fetch(`${this.apiBaseUrl}/detect`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(requestData)
            });

            if (!response.ok) {
                throw new Error(`Analysis failed: ${response.status} ${response.statusText}`);
            }

            const result = await response.json();
            this.displayResults(result);
            this.showToast('Analysis completed successfully', 'success');

        } catch (error) {
            console.error('Analysis error:', error);
            this.showToast(`Analysis failed: ${error.message}`, 'error');
        } finally {
            this.showLoading(false);
            this.disableAnalyzeButton(false);
        }
    }

    getInputContent() {
        if (this.currentActiveTab === 'text') {
            return document.getElementById('text-content').value;
        } else {
            return document.getElementById('url-content').value;
        }
    }

    clearContent() {
        if (this.currentActiveTab === 'text') {
            document.getElementById('text-content').value = '';
        } else {
            document.getElementById('url-content').value = '';
        }

        // Hide results
        document.getElementById('results-section').style.display = 'none';
        this.currentDetectionId = null;
    }

    displayResults(result) {
        this.currentDetectionId = result.detection_id;

        // Show results section
        const resultsSection = document.getElementById('results-section');
        resultsSection.style.display = 'block';

        // Update detection ID
        document.getElementById('detection-id').textContent = `ID: ${result.detection_id}`;

        // Update risk score and level
        this.updateRiskMeter(result.confidence_score || 0.5, result.risk_level || 'medium');

        // Update detection details
        this.updateDetectionDetails(result);

        // Update educational insights
        this.updateEducationalInsights(result);

        // Update recommendations
        this.updateRecommendations(result);

        // Reset feedback buttons
        this.resetFeedbackButtons();

        // Scroll to results
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    updateRiskMeter(confidence, riskLevel) {
        const riskLevelElement = document.getElementById('risk-level');
        const confidenceElement = document.getElementById('confidence-score');
        const meterFill = document.querySelector('.meter-fill');

        // Update risk level
        riskLevelElement.textContent = riskLevel.charAt(0).toUpperCase() + riskLevel.slice(1) + ' Risk';
        riskLevelElement.className = `risk-level ${riskLevel.toLowerCase()}`;

        // Update confidence score
        confidenceElement.textContent = `Confidence: ${Math.round(confidence * 100)}%`;

        // Update meter fill
        meterFill.textContent = `${Math.round(confidence * 100)}%`;
    }

    updateDetectionDetails(result) {
        const detectionContent = document.getElementById('detection-content');
        
        let html = '<div class="detection-list">';
        
        if (result.flags && result.flags.length > 0) {
            html += '<h5>Detected Issues:</h5><ul>';
            result.flags.forEach(flag => {
                html += `<li><strong>${flag.type}:</strong> ${flag.description}</li>`;
            });
            html += '</ul>';
        } else {
            html += '<p>No specific issues detected in the content.</p>';
        }

        if (result.analysis && result.analysis.summary) {
            html += `<h5>Analysis Summary:</h5><p>${result.analysis.summary}</p>`;
        }

        html += '</div>';
        detectionContent.innerHTML = html;
    }

    updateEducationalInsights(result) {
        const insightsContent = document.getElementById('insights-content');
        
        let html = '<div class="insights-list">';
        
        if (result.educational_content && result.educational_content.insights) {
            result.educational_content.insights.forEach(insight => {
                html += `<div class="insight-item">
                    <h5>${insight.title}</h5>
                    <p>${insight.description}</p>
                </div>`;
            });
        } else {
            html += `<div class="insight-item">
                <h5>Media Literacy Tip</h5>
                <p>Always verify information from multiple credible sources before sharing. Look for author credentials, publication date, and potential bias in the content.</p>
            </div>`;
        }
        
        html += '</div>';
        insightsContent.innerHTML = html;
    }

    updateRecommendations(result) {
        const recommendationsContent = document.getElementById('recommendations-content');
        
        let html = '<div class="recommendations-list">';
        
        if (result.recommendations && result.recommendations.length > 0) {
            html += '<ul>';
            result.recommendations.forEach(rec => {
                html += `<li>${rec}</li>`;
            });
            html += '</ul>';
        } else {
            // Default recommendations based on risk level
            const defaultRecs = this.getDefaultRecommendations(result.risk_level || 'medium');
            html += '<ul>';
            defaultRecs.forEach(rec => {
                html += `<li>${rec}</li>`;
            });
            html += '</ul>';
        }
        
        html += '</div>';
        recommendationsContent.innerHTML = html;
    }

    getDefaultRecommendations(riskLevel) {
        const recommendations = {
            low: [
                "This content appears credible, but always cross-check with other sources",
                "Consider the source's reputation and potential bias",
                "Check the publication date for relevance"
            ],
            medium: [
                "Verify this information with multiple reliable sources",
                "Look for corroborating evidence from established news outlets",
                "Be cautious about sharing until further verification",
                "Check fact-checking websites for related claims"
            ],
            high: [
                "Exercise extreme caution with this content",
                "Do not share without thorough verification",
                "Consult multiple authoritative sources",
                "Report if this appears to be deliberately misleading",
                "Consider the motivation behind this information"
            ]
        };
        
        return recommendations[riskLevel] || recommendations.medium;
    }

    // Feedback System
    async submitFeedback(feedbackType, buttonElement) {
        if (!this.currentDetectionId) {
            this.showToast('No detection to provide feedback on', 'warning');
            return;
        }

        try {
            const feedbackData = {
                type: feedbackType,
                timestamp: new Date().toISOString(),
                user_context: {
                    input_type: this.currentActiveTab
                }
            };

            const response = await fetch(`${this.apiBaseUrl}/feedback`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    detection_id: this.currentDetectionId,
                    feedback: feedbackData
                })
            });

            if (response.ok) {
                this.markFeedbackSelected(buttonElement);
                this.showToast('Thank you for your feedback!', 'success');
            } else {
                throw new Error('Failed to submit feedback');
            }
        } catch (error) {
            console.error('Feedback error:', error);
            this.showToast('Failed to submit feedback', 'error');
        }
    }

    markFeedbackSelected(selectedButton) {
        // Reset all feedback buttons
        document.querySelectorAll('.feedback-btn').forEach(btn => {
            btn.classList.remove('selected');
        });
        
        // Mark selected button
        selectedButton.classList.add('selected');
    }

    resetFeedbackButtons() {
        document.querySelectorAll('.feedback-btn').forEach(btn => {
            btn.classList.remove('selected');
        });
    }

    // Educational Content
    async showEducationalContent(topic) {
        try {
            const response = await fetch(`${this.apiBaseUrl}/educational-content?topic=${topic}&level=beginner`);
            
            if (!response.ok) {
                throw new Error('Failed to load educational content');
            }

            const content = await response.json();
            this.displayEducationalContent(content);

        } catch (error) {
            console.error('Educational content error:', error);
            // Show default content
            this.displayDefaultEducationalContent(topic);
        }
    }

    displayEducationalContent(content) {
        const educationGrid = document.querySelector('.education-grid');
        const educationContent = document.getElementById('education-content');
        const educationDetail = document.getElementById('education-detail');

        // Hide grid, show detail
        educationGrid.style.display = 'none';
        educationContent.style.display = 'block';

        let html = `
            <div class="education-detail-content">
                <h2>${content.content.title}</h2>
                <p class="description">${content.content.description}</p>
                
                <div class="key-points">
                    <h3>Key Points</h3>
                    <ul>
        `;

        content.content.key_points.forEach(point => {
            html += `<li>${point}</li>`;
        });

        html += `
                    </ul>
                </div>
                
                <div class="resources">
                    <h3>Additional Resources</h3>
        `;

        content.content.resources.forEach(resource => {
            html += `
                <div class="resource-group">
                    <h4>${resource.title}</h4>
                    <ul>
            `;
            resource.links.forEach(link => {
                html += `<li><a href="${link}" target="_blank" rel="noopener noreferrer">${link}</a></li>`;
            });
            html += `
                    </ul>
                </div>
            `;
        });

        html += `
                </div>
            </div>
        `;

        educationDetail.innerHTML = html;
    }

    displayDefaultEducationalContent(topic) {
        const defaultContent = this.getDefaultEducationalContent(topic);
        this.displayEducationalContent(defaultContent);
    }

    getDefaultEducationalContent(topic) {
        const content = {
            sources: {
                content: {
                    title: "Source Verification",
                    description: "Learn how to evaluate the credibility of information sources and authors.",
                    key_points: [
                        "Check the author's credentials and expertise",
                        "Look for publication information and contact details",
                        "Verify the website's domain and reputation",
                        "Check for editorial standards and fact-checking processes",
                        "Look for citations and references to original sources"
                    ],
                    resources: [
                        {
                            title: "Fact-checking websites",
                            links: [
                                "https://www.factcheck.org",
                                "https://www.snopes.com",
                                "https://www.politifact.com"
                            ]
                        }
                    ]
                }
            },
            thinking: {
                content: {
                    title: "Critical Thinking",
                    description: "Develop analytical skills to evaluate claims and identify logical fallacies.",
                    key_points: [
                        "Question extraordinary claims that lack evidence",
                        "Look for logical fallacies and emotional manipulation",
                        "Consider alternative explanations and perspectives",
                        "Distinguish between correlation and causation",
                        "Evaluate the quality and relevance of evidence"
                    ],
                    resources: [
                        {
                            title: "Critical thinking resources",
                            links: [
                                "https://www.criticalthinking.org",
                                "https://yourlogicalfallacyis.com"
                            ]
                        }
                    ]
                }
            },
            "fact-checking": {
                content: {
                    title: "Fact-Checking Techniques",
                    description: "Master the art of verifying information and claims.",
                    key_points: [
                        "Use reverse image search for suspicious photos",
                        "Cross-reference claims with multiple reliable sources",
                        "Check original sources and primary documents",
                        "Look for updates or corrections to initial reports",
                        "Be aware of satire and parody content"
                    ],
                    resources: [
                        {
                            title: "Fact-checking tools",
                            links: [
                                "https://tineye.com",
                                "https://images.google.com",
                                "https://www.factcheck.org"
                            ]
                        }
                    ]
                }
            },
            emotions: {
                content: {
                    title: "Emotional Manipulation",
                    description: "Recognize how emotions are used to bypass rational thinking.",
                    key_points: [
                        "Be aware of content designed to provoke strong emotions",
                        "Take time to think before reacting or sharing",
                        "Look for balanced reporting vs. inflammatory language",
                        "Consider who benefits from your emotional response",
                        "Fact-check information that makes you angry or afraid"
                    ],
                    resources: [
                        {
                            title: "Media literacy guides",
                            links: [
                                "https://mediabias.com",
                                "https://www.allsides.com"
                            ]
                        }
                    ]
                }
            }
        };

        return content[topic] || content.sources;
    }

    showEducationGrid() {
        const educationGrid = document.querySelector('.education-grid');
        const educationContent = document.getElementById('education-content');

        educationGrid.style.display = 'grid';
        educationContent.style.display = 'none';
    }

    // Statistics
    async loadStats() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/stats`);
            
            if (!response.ok) {
                throw new Error('Failed to load statistics');
            }

            const stats = await response.json();
            this.displayStats(stats);

        } catch (error) {
            console.error('Stats loading error:', error);
            this.displayDefaultStats();
        }
    }

    displayStats(stats) {
        document.getElementById('total-detections').textContent = stats.total_detections || '0';
        document.getElementById('suspicious-count').textContent = stats.suspicious_count || '0';
        document.getElementById('credible-count').textContent = stats.credible_count || '0';
        document.getElementById('avg-confidence').textContent = 
            Math.round((stats.avg_confidence_score || 0) * 100) + '%';
    }

    displayDefaultStats() {
        document.getElementById('total-detections').textContent = '--';
        document.getElementById('suspicious-count').textContent = '--';
        document.getElementById('credible-count').textContent = '--';
        document.getElementById('avg-confidence').textContent = '--%';
    }

    async checkSystemStatus() {
        try {
            const response = await fetch('/health');
            const statusDot = document.querySelector('.status-dot');
            const statusText = document.querySelector('.status-text');

            if (response.ok) {
                const health = await response.json();
                statusDot.className = 'status-dot';
                statusText.textContent = 'System Operational';
            } else {
                throw new Error('Health check failed');
            }
        } catch (error) {
            const statusDot = document.querySelector('.status-dot');
            const statusText = document.querySelector('.status-text');
            statusDot.className = 'status-dot error';
            statusText.textContent = 'System Issues Detected';
        }
    }

    // UI Utilities
    showLoading(show) {
        const overlay = document.getElementById('loading-overlay');
        overlay.style.display = show ? 'flex' : 'none';
    }

    disableAnalyzeButton(disable) {
        const button = document.getElementById('analyze-btn');
        button.disabled = disable;
        if (disable) {
            button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';
        } else {
            button.innerHTML = '<i class="fas fa-search"></i> Analyze Content';
        }
    }

    showToast(message, type = 'info') {
        const container = document.getElementById('toast-container');
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        const icon = type === 'success' ? 'check-circle' : 
                    type === 'warning' ? 'exclamation-triangle' : 
                    type === 'error' ? 'times-circle' : 'info-circle';
        
        toast.innerHTML = `
            <i class="fas fa-${icon}"></i>
            <span>${message}</span>
        `;
        
        container.appendChild(toast);
        
        // Remove toast after 5 seconds
        setTimeout(() => {
            if (toast.parentNode) {
                toast.parentNode.removeChild(toast);
            }
        }, 5000);
    }
}

// Mobile detection and optimization
function isMobile() {
    return /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent) || 
           window.innerWidth <= 768;
}

function addMobileOptimizations() {
    if (isMobile()) {
        // Prevent zoom on input focus for iOS
        const inputs = document.querySelectorAll('input, textarea, select');
        inputs.forEach(input => {
            input.addEventListener('focus', () => {
                // Temporarily set font-size to 16px to prevent zoom
                input.style.fontSize = '16px';
            });
            input.addEventListener('blur', () => {
                // Reset font-size
                input.style.fontSize = '';
            });
        });

        // Add touch-friendly classes
        document.body.classList.add('mobile-device');
        
        // Improve scroll behavior on mobile
        document.body.style.touchAction = 'manipulation';
        
        // Add viewport height fix for mobile browsers
        const setVH = () => {
            let vh = window.innerHeight * 0.01;
            document.documentElement.style.setProperty('--vh', `${vh}px`);
        };
        setVH();
        window.addEventListener('resize', setVH);
        window.addEventListener('orientationchange', setVH);
    }
}

// Add touch event support
function addTouchSupport() {
    // Convert click events to touch events for better mobile responsiveness
    const buttons = document.querySelectorAll('button, .btn-primary, .btn-secondary, .nav-link, .tab-button');
    buttons.forEach(button => {
        button.addEventListener('touchstart', function(e) {
            this.style.transform = 'scale(0.98)';
        }, { passive: true });
        
        button.addEventListener('touchend', function(e) {
            this.style.transform = '';
        }, { passive: true });
    });
}

// Fix viewport height on mobile
function addViewportFix() {
    // CSS custom property for real viewport height
    const updateVH = () => {
        const vh = window.innerHeight * 0.01;
        document.documentElement.style.setProperty('--vh', `${vh}px`);
    };
    
    updateVH();
    window.addEventListener('resize', updateVH);
    window.addEventListener('orientationchange', () => {
        setTimeout(updateVH, 500); // Delay for orientation change
    });
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    // Add mobile optimizations first
    addMobileOptimizations();
    addTouchSupport();
    addViewportFix();
    
    // Then initialize the main app
    new MisinformationDetectorApp();
    
    // Add mobile-specific event listeners
    if (isMobile()) {
        // Handle virtual keyboard issues
        window.addEventListener('resize', () => {
            // Scroll to active element when keyboard appears
            const activeElement = document.activeElement;
            if (activeElement && (activeElement.tagName === 'INPUT' || activeElement.tagName === 'TEXTAREA')) {
                setTimeout(() => {
                    activeElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }, 300);
            }
        });
        
        // Improve touch scrolling
        document.addEventListener('touchmove', function(e) {
            // Allow scrolling
        }, { passive: true });
    }
});
