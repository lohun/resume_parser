document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('analyze-form');
    const uploadInput = document.getElementById('resume-upload');
    const dropZone = document.getElementById('drop-zone');
    const fileNameDisplay = document.getElementById('file-name-display');
    const submitBtn = document.getElementById('submit-btn');
    const loadingState = document.getElementById('loading-state');
    const resultsSection = document.getElementById('results-section');
    const errorContainer = document.getElementById('error-message');
    const errorText = document.getElementById('error-text');
    const resetBtn = document.getElementById('reset-btn');

    // Handle file selection display
    uploadInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            fileNameDisplay.textContent = `Selected: ${e.target.files[0].name}`;
            fileNameDisplay.classList.add('text-blue-600', 'font-medium');
        } else {
            fileNameDisplay.textContent = 'PDF format only';
            fileNameDisplay.classList.remove('text-blue-600', 'font-medium');
        }
    });

    // Drag and drop functionality
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.add('border-blue-500', 'bg-blue-50');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.remove('border-blue-500', 'bg-blue-50');
        }, false);
    });

    dropZone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length > 0) {
            uploadInput.files = files;
            // trigger change event
            const event = new Event('change');
            uploadInput.dispatchEvent(event);
        }
    });

    // Handle form submission
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // Hide errors, show loading
        errorContainer.classList.add('hidden');
        form.classList.add('hidden');
        loadingState.classList.remove('hidden');
        resultsSection.classList.add('hidden');

        const formData = new FormData(form);

        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'An unexpected error occurred during analysis.');
            }

            displayResults(data.analysis);
            
        } catch (error) {
            showError(error.message);
        }
    });

    function displayResults(analysis) {
        loadingState.classList.add('hidden');
        resultsSection.classList.remove('hidden');

        // Update Score
        const scoreCircle = document.getElementById('score-circle');
        const scoreText = document.getElementById('score-text');
        const scoreEvaluation = document.getElementById('score-evaluation');
        
        const score = analysis.ats_score || 0;
        
        // Color coding based on score
        if (score >= 80) {
            scoreCircle.setAttribute('class', 'circle text-green-500');
            scoreEvaluation.textContent = "Excellent Match!";
            scoreEvaluation.className = "mt-4 font-bold text-green-600";
        } else if (score >= 60) {
            scoreCircle.setAttribute('class', 'circle text-amber-500');
            scoreEvaluation.textContent = "Good Match";
            scoreEvaluation.className = "mt-4 font-bold text-amber-600";
        } else {
            scoreCircle.setAttribute('class', 'circle text-red-500');
            scoreEvaluation.textContent = "Needs Improvement";
            scoreEvaluation.className = "mt-4 font-bold text-red-600";
        }

        // Animate stroke dasharray
        setTimeout(() => {
            scoreCircle.setAttribute('stroke-dasharray', `${score}, 100`);
            scoreText.textContent = `${score}%`;
        }, 100);

        // Populate lists
        populateList('key-strengths', analysis.key_strengths);
        populateList('missing-keywords', analysis.missing_keywords);
        populateList('recommendations', analysis.recommendations);
    }

    function populateList(elementId, items) {
        const ul = document.getElementById(elementId);
        ul.innerHTML = '';
        if (items && items.length > 0) {
            items.forEach(item => {
                const li = document.createElement('li');
                li.textContent = item;
                ul.appendChild(li);
            });
        } else {
            const li = document.createElement('li');
            li.textContent = 'None identified.';
            li.className = "text-gray-500 italic";
            ul.appendChild(li);
        }
    }

    function showError(message) {
        loadingState.classList.add('hidden');
        form.classList.remove('hidden');
        errorContainer.classList.remove('hidden');
        errorText.textContent = message;
    }

    resetBtn.addEventListener('click', () => {
        form.reset();
        fileNameDisplay.textContent = 'PDF format only';
        fileNameDisplay.classList.remove('text-blue-600', 'font-medium');
        resultsSection.classList.add('hidden');
        errorContainer.classList.add('hidden');
        form.classList.remove('hidden');
    });
});
