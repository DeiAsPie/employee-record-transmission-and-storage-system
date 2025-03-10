document.addEventListener('DOMContentLoaded', function() {
    const uploadForm = document.getElementById('upload-form');
    const fileInput = document.getElementById('csv-file');
    const uploadButton = document.getElementById('upload-button');
    const statusMessage = document.getElementById('status-message');
    const progressContainer = document.getElementById('progress-container');
    const resultContainer = document.getElementById('result-container');
    const resultStats = document.getElementById('result-stats');
    const resultDetails = document.getElementById('result-details');

    // Update file input label with filename
    fileInput.addEventListener('change', function() {
        const fileName = this.files[0]?.name;
        const fileInputLabel = this.nextElementSibling;
        
        if (fileName) {
            fileInputLabel.textContent = fileName;
        } else {
            fileInputLabel.textContent = 'Choose CSV file';
        }
    });

    uploadForm.addEventListener('submit', async function(e) {
        e.preventDefault();

        if (!fileInput.files.length) {
            showStatus('Please select a CSV file to upload.', 'error');
            return;
        }

        const file = fileInput.files[0];
        if (file.type !== 'text/csv' && !file.name.endsWith('.csv')) {
            showStatus('Please select a valid CSV file.', 'error');
            return;
        }

        // Prepare form data
        const formData = new FormData();
        formData.append('file', file);

        // Disable button and show progress
        uploadButton.disabled = true;
        showProgress();

        try {
            // Updated API endpoint path
            const response = await fetch('/api/upload-csv', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const errorText = await response.text();
                throw new Error(errorText || 'Upload failed');
            }

            const data = await response.json();
            showStatus('Upload successful!', 'success');
            
            hideProgress();
            showResults(data);

        } catch (error) {
            showStatus(`Error: ${error.message}`, 'error');
            uploadButton.disabled = false;
            hideProgress();
        }
    });

    function showStatus(message, type) {
        statusMessage.textContent = message;
        statusMessage.className = type; // 'success' or 'error'
        statusMessage.classList.remove('hidden');
    }

    function showProgress() {
        progressContainer.classList.remove('hidden');
        resultContainer.classList.add('hidden');
    }

    function hideProgress() {
        progressContainer.classList.add('hidden');
    }

    function showResults(data) {
        resultContainer.classList.remove('hidden');
        
        resultStats.innerHTML = `
            <p><strong>Total records:</strong> ${data.total}</p>
            <p><strong>Successfully processed:</strong> ${data.successful}</p>
            <p><strong>Failed records:</strong> ${data.failed}</p>
        `;

        if (data.failed > 0 && data.details) {
            let detailsHtml = '<h4>Error Details:</h4><ul>';
            data.details.forEach(item => {
                detailsHtml += `<li>${item}</li>`;
            });
            detailsHtml += '</ul>';
            resultDetails.innerHTML = detailsHtml;
        } else {
            resultDetails.innerHTML = '';
        }

        uploadButton.disabled = false;
    }
});
