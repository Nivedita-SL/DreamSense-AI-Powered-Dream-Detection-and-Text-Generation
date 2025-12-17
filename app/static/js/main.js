// app/static/js/main.js
document.addEventListener('DOMContentLoaded', function() {
    const fileInput = document.getElementById('file-upload');
    const fileNameDisplay = document.getElementById('file-name');
    const uploadContainer = document.getElementById('upload-container');
    const analyzeBtn = document.getElementById('analyze-btn');
    const progressContainer = document.getElementById('progress-container');
    const progressBar = document.getElementById('progress-bar');
    const progressPercent = document.getElementById('progress-percent');
    const resultsContainer = document.getElementById('results');
    const analysisResults = document.getElementById('analysis-results');
    let selectedFile = null;

    // Update progress bar
    function updateProgress(percent) {
        progressBar.style.width = `${percent}%`;
        progressPercent.textContent = `${percent}%`;
    }

    // Show error message with better formatting
    function showError(message) {
        analysisResults.innerHTML = `
            <div class="p-6 bg-red-50 text-red-800 border-l-4 border-red-500 rounded">
                <div class="flex">
                    <div class="flex-shrink-0">
                        <svg class="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
                            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd"/>
                        </svg>
                    </div>
                    <div class="ml-3">
                        <h3 class="text-sm font-medium">Error Processing File</h3>
                        <div class="mt-2 text-sm">
                            <p>${message}</p>
                        </div>
                    </div>
                </div>
            </div>
        `;
        resultsContainer.classList.remove('hidden');
    }

    // Handle file selection
    fileInput.addEventListener('change', function() {
        if (this.files.length > 0) {
            selectedFile = this.files[0];
            fileNameDisplay.textContent = `Selected: ${selectedFile.name}`;
            analyzeBtn.disabled = false;
        }
    });

    // Handle drag and drop
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadContainer.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        uploadContainer.addEventListener(eventName, () => {
            uploadContainer.classList.add('border-indigo-500', 'bg-indigo-50');
        });
    });

    ['dragleave', 'drop'].forEach(eventName => {
        uploadContainer.addEventListener(eventName, () => {
            uploadContainer.classList.remove('border-indigo-500', 'bg-indigo-50');
        });
    });

    uploadContainer.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length) {
            fileInput.files = files;
            selectedFile = files[0];
            fileNameDisplay.textContent = `Selected: ${selectedFile.name}`;
            analyzeBtn.disabled = false;
        }
    });

    // Handle analyze button click
    analyzeBtn.addEventListener('click', async () => {
        if (!selectedFile) return;

        const formData = new FormData();
        formData.append('file', selectedFile);

        try {
            // Reset and show progress
            progressContainer.classList.remove('hidden');
            resultsContainer.classList.add('hidden');
            updateProgress(10);
            analyzeBtn.disabled = true;

            updateProgress(30);

            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            updateProgress(70);

            const data = await response.json();
            
            console.log('Received data:', data); // Debug
            
            if (!response.ok || data.status === 'error') {
                throw new Error(data.error || data.message || 'Upload failed');
            }

            updateProgress(100);
            
            // Small delay to show 100% before showing results
            setTimeout(() => {
                showResults(data);
            }, 300);
            
        } catch (error) {
            console.error('Error:', error);
            showError(error.message || 'An error occurred while analyzing the file');
            progressContainer.classList.add('hidden');
            analyzeBtn.disabled = false;
        }
    });

    // Show analysis results
    function showResults(data) {
        progressContainer.classList.add('hidden');
        resultsContainer.classList.remove('hidden');
        analyzeBtn.disabled = false;
        
        console.log('Analysis object:', data.analysis); // Debug
        
        if (data.analysis && data.analysis.status === 'success') {
            const analysis = data.analysis.analysis;
            const interpretation = data.analysis.dream_interpretation;
            
            console.log('Dream interpretation:', interpretation); // Debug
            
            if (!interpretation) {
                showError('Dream interpretation data is missing from the response');
                return;
            }
            
            analysisResults.innerHTML = `
                <div class="space-y-6">
                    <!-- Dream Narrative -->
                    <div class="bg-gradient-to-br from-purple-600 via-indigo-600 to-blue-600 p-8 rounded-xl shadow-2xl text-white">
                        <h3 class="text-2xl font-bold mb-4 flex items-center">
                            <svg class="w-8 h-8 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"></path>
                            </svg>
                            Your Dream Story
                        </h3>
                        <div class="prose prose-invert max-w-none">
                            <div class="text-lg leading-relaxed space-y-4" style="white-space: pre-line; line-height: 1.8;">
                                ${interpretation.narrative.split('\n\n').map(paragraph => 
                                    paragraph.includes('**') 
                                        ? `<div class="font-bold text-xl mb-2 mt-4">${paragraph.replace(/\*\*/g, '')}</div>`
                                        : `<p class="mb-3">${paragraph.replace(/\*\*/g, '<strong>').replace(/\n-/g, '<br>•')}</p>`
                                ).join('')}
                            </div>
                        </div>
                    </div>

                    <!-- Quick Summary Card -->
                    <div class="bg-white p-6 rounded-xl shadow-lg border-2 border-indigo-200">
                        <h3 class="text-xl font-bold text-gray-900 mb-4 flex items-center">
                            <svg class="w-6 h-6 mr-2 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01"></path>
                            </svg>
                            Dream Summary
                        </h3>
                        <div class="grid md:grid-cols-3 gap-4">
                            <div class="text-center p-4 bg-purple-50 rounded-lg">
                                <div class="text-3xl mb-2">😴</div>
                                <div class="text-sm text-gray-600">Sleep Stage</div>
                                <div class="font-semibold text-gray-900 mt-1">${interpretation.sleep_stage.name}</div>
                            </div>
                            <div class="text-center p-4 bg-indigo-50 rounded-lg">
                                <div class="text-3xl mb-2">✨</div>
                                <div class="text-sm text-gray-600">Dream Intensity</div>
                                <div class="font-semibold text-gray-900 mt-1">${interpretation.dream_intensity.score}/10 (${interpretation.dream_intensity.level})</div>
                            </div>
                            <div class="text-center p-4 bg-blue-50 rounded-lg">
                                <div class="text-3xl mb-2">🧠</div>
                                <div class="text-sm text-gray-600">Dominant Wave</div>
                                <div class="font-semibold text-gray-900 mt-1 capitalize">${analysis.dominant_band}</div>
                            </div>
                        </div>
                    </div>

                    <!-- Sleep Stage & Intensity Details -->
                    <div class="grid md:grid-cols-2 gap-6">
                        <div class="bg-white p-6 rounded-lg shadow-md border border-gray-200">
                            <h3 class="text-lg font-semibold text-gray-900 mb-3">Sleep Stage Details</h3>
                            <div class="space-y-3">
                                <p class="text-sm text-gray-700">${interpretation.sleep_stage.description}</p>
                                <div class="pt-2 border-t border-gray-200">
                                    <p class="text-xs text-gray-600 font-medium">Dream Likelihood:</p>
                                    <p class="text-sm text-gray-800">${interpretation.sleep_stage.dream_likelihood}</p>
                                </div>
                            </div>
                        </div>

                        <div class="bg-white p-6 rounded-lg shadow-md border border-gray-200">
                            <h3 class="text-lg font-semibold text-gray-900 mb-3">Dream Intensity</h3>
                            <div class="space-y-3">
                                <div class="w-full bg-gray-200 rounded-full h-3">
                                    <div class="bg-gradient-to-r from-indigo-500 to-purple-600 h-3 rounded-full transition-all duration-500" 
                                         style="width: ${interpretation.dream_intensity.score * 10}%"></div>
                                </div>
                                <p class="text-sm text-gray-600">${interpretation.dream_intensity.description}</p>
                            </div>
                        </div>
                    </div>

                    <!-- Dream Characteristics -->
                    <div class="bg-white p-6 rounded-lg shadow-md border border-gray-200">
                        <h3 class="text-lg font-semibold text-gray-900 mb-4">Dream Characteristics</h3>
                        <div class="space-y-3">
                            ${interpretation.characteristics.map(char => `
                                <div class="p-4 bg-gray-50 rounded-lg border border-gray-200">
                                    <div class="flex justify-between items-start mb-2">
                                        <h4 class="font-semibold text-gray-900">${char.type}</h4>
                                        <span class="px-2 py-1 text-xs rounded ${
                                            char.confidence === 'High' ? 'bg-green-100 text-green-800' : 
                                            char.confidence === 'Moderate' ? 'bg-yellow-100 text-yellow-800' : 
                                            'bg-gray-100 text-gray-800'
                                        }">${char.confidence} Confidence</span>
                                    </div>
                                    <p class="text-sm text-gray-700">${char.description}</p>
                                </div>
                            `).join('')}
                        </div>
                    </div>

                    <!-- Emotional & Cognitive Analysis -->
                    <div class="grid md:grid-cols-2 gap-6">
                        <div class="bg-white p-6 rounded-lg shadow-md border border-gray-200">
                            <h3 class="text-lg font-semibold text-gray-900 mb-3">Emotional Content</h3>
                            <p class="text-sm text-gray-700 mb-3">${interpretation.emotional_state.description}</p>
                            <div class="space-y-2">
                                ${interpretation.emotional_state.primary_emotions.map(emotion => `
                                    <div class="flex items-center text-sm text-gray-600">
                                        <svg class="w-4 h-4 mr-2 text-indigo-500" fill="currentColor" viewBox="0 0 20 20">
                                            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"></path>
                                        </svg>
                                        ${emotion}
                                    </div>
                                `).join('')}
                            </div>
                        </div>

                        <div class="bg-white p-6 rounded-lg shadow-md border border-gray-200">
                            <h3 class="text-lg font-semibold text-gray-900 mb-3">Cognitive Activity</h3>
                            <div class="mb-3">
                                <span class="px-3 py-1 bg-purple-100 text-purple-800 rounded-full text-sm font-medium">
                                    ${interpretation.cognitive_activity.level}
                                </span>
                            </div>
                            <p class="text-sm text-gray-700">${interpretation.cognitive_activity.description}</p>
                        </div>
                    </div>

                    <!-- Brain Wave Analysis -->
                    <div class="bg-white p-6 rounded-lg shadow-md border border-gray-200">
                        <h3 class="text-lg font-semibold text-gray-900 mb-4">Brain Wave Analysis</h3>
                        <div class="space-y-4">
                            ${Object.entries(analysis.band_percentages).map(([band, percentage]) => `
                                <div>
                                    <div class="flex justify-between items-center mb-1">
                                        <span class="capitalize font-medium text-gray-700 text-sm">${band} Wave</span>
                                        <span class="text-sm text-gray-600">${percentage}%</span>
                                    </div>
                                    <div class="w-full bg-gray-200 rounded-full h-2">
                                        <div class="bg-indigo-500 h-2 rounded-full transition-all duration-500" 
                                             style="width: ${percentage}%"></div>
                                    </div>
                                </div>
                            `).join('')}
                        </div>
                    </div>

                    <!-- Recording Information -->
                    <div class="bg-white p-6 rounded-lg shadow-md border border-gray-200">
                        <h3 class="text-lg font-semibold text-gray-900 mb-4">Recording Details</h3>
                        <div class="grid grid-cols-2 gap-4">
                            <div class="text-sm">
                                <span class="text-gray-600">Duration:</span>
                                <span class="font-medium text-gray-900 ml-2">${analysis.duration_seconds.toFixed(2)}s</span>
                            </div>
                            <div class="text-sm">
                                <span class="text-gray-600">Sampling Rate:</span>
                                <span class="font-medium text-gray-900 ml-2">${analysis.sampling_frequency} Hz</span>
                            </div>
                            <div class="text-sm">
                                <span class="text-gray-600">Channels:</span>
                                <span class="font-medium text-gray-900 ml-2">${analysis.channel_count}</span>
                            </div>
                            <div class="text-sm">
                                <span class="text-gray-600">Dominant Wave:</span>
                                <span class="font-semibold text-indigo-600 ml-2 capitalize">${analysis.dominant_band}</span>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        } else {
            showError(data.analysis?.message || 'Analysis failed');
        }
    }
});