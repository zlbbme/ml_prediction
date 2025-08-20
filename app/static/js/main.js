document.addEventListener('DOMContentLoaded', () => {
    const taskSelect = document.getElementById('task-select');
    const predictionForm = document.getElementById('prediction-form');
    const resultContainer = document.getElementById('result-container');
    const resultContent = document.getElementById('result-content');
    const errorContainer = document.getElementById('error-container');
    const submitBtn = document.getElementById('submit-btn');
    const resetBtn = document.getElementById('reset-btn');

    const currentLang = new URLSearchParams(window.location.search).get('lang') || 'zh';

    async function loadForm(taskName) {
        try {
            const response = await fetch(`/api/metadata/${taskName}`);
            if (!response.ok) {
                throw new Error(`Failed to load metadata for task ${taskName}`);
            }
            const metadata = await response.json();
            
            predictionForm.innerHTML = ''; // Clear previous form
            metadata.features.forEach(feature => {
                const formGroup = document.createElement('div');
                formGroup.className = 'form-group';
                
                const label = document.createElement('label');
                label.htmlFor = feature;
                label.textContent = feature; // Using feature name as label, can be enhanced with mappings
                
                const input = document.createElement('input');
                input.type = 'text'; // Use text to allow any input, validation happens on backend
                input.id = feature;
                input.name = feature;
                input.required = true;
                
                formGroup.appendChild(label);
                formGroup.appendChild(input);
                predictionForm.appendChild(formGroup);
            });
        } catch (error) {
            showError(`Error loading form: ${error.message}`);
        }
    }

    function showResult(message) {
        resultContent.textContent = message;
        resultContainer.style.display = 'block';
        errorContainer.style.display = 'none';
    }

    function showError(message) {
        errorContainer.textContent = message;
        errorContainer.style.display = 'block';
        resultContainer.style.display = 'none';
    }

    function hideMessages() {
        resultContainer.style.display = 'none';
        errorContainer.style.display = 'none';
    }

    predictionForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        hideMessages();
        submitBtn.disabled = true;
        submitBtn.textContent = 'Predicting...';

        const formData = new FormData(predictionForm);
        const features = Object.fromEntries(formData.entries());
        const taskName = taskSelect.value;

        try {
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    task: taskName,
                    lang: currentLang,
                    features: features,
                }),
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || 'Prediction failed');
            }
            
            showResult(data.message);

        } catch (error) {
            showError(`Prediction Error: ${error.message}`);
        } finally {
            submitBtn.disabled = false;
            submitBtn.textContent = document.querySelector('#submit-btn').textContent; // Reset text from template
        }
    });

    resetBtn.addEventListener('click', () => {
        hideMessages();
    });

    taskSelect.addEventListener('change', () => {
        loadForm(taskSelect.value);
        hideMessages();
    });

    // Initial form load
    loadForm(taskSelect.value);
});